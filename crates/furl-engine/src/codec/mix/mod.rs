//! Text foretold byte by byte, by a dozen contexts at once.
//!
//! That makes source code and everything else with a structure 14 to 25 % smaller than LZ does, but takes as long to unpack as to pack, a
//! hundred nanoseconds for a byte, so it is for the best level alone. Blocks know nothing of each other.
mod model;
mod tables;

use core::arch::x86_64::*;

use model::Memory;

use super::cdf::{Coded, Collector, RansReader};
use crate::base::heap;
use crate::base::pool::cancel_point;
use crate::base::{Buffer, SLACK};

/// Matches know their place by its lower bits.
pub const MAX_BLOCK: usize = 4 << 20;

/// Scratch memory, reusable between calls.
#[derive(Default)]
pub struct Workspace {
    memory: Buffer<Memory>,
    coded: Buffer<Coded>,
    stream: Buffer<u8>,
}

// rANS states: one per kind of symbol, so that those of a byte overlap in the processor.
const ANSWER: usize = 0;
const HIGH: usize = 1;
const LOW: usize = 2;
const STATES: usize = 3;
/// So many symbols are coded before the coder starts anew.
const SEGMENT: usize = 1 << 17;
/// What a byte takes at most.
const MOST_SYMBOLS: usize = 4;

/// The two directions. The kernel is written once; an `Io` either codes what is known or decodes and returns it.
trait Io {
    const DECODES: bool;
    /// The answer to a question. `p`: how probable yes is, in 1/32768.
    unsafe fn is_so(&mut self, p: u32, known: bool) -> bool;
    unsafe fn half<const STATE: usize>(&mut self, sums: __m256i, known: usize) -> usize;
    /// Whether more input was used than there is.
    fn exhausted(&self) -> bool;
    /// The coder starts anew. `done`: how many bytes are complete.
    unsafe fn next_segment(&mut self, done: usize) -> bool;
}

struct Encoder {
    sink: Collector<STATES>,
    coded: *mut Coded,
    stream_end: *mut u8,
    out: *mut u8,
    out_end: *mut u8,
}
impl Encoder {
    /// Each part of the stream is preceded by its size.
    unsafe fn end_segment(&mut self) -> bool {
        let first = self.sink.flush(self.stream_end);
        let size = self.stream_end.offset_from(first) as usize;
        if (self.out_end.offset_from(self.out) as usize) < size + 3 {
            return false;
        }
        core::ptr::copy_nonoverlapping((size as u32).to_le_bytes().as_ptr(), self.out, 3);
        core::ptr::copy_nonoverlapping(first, self.out.add(3), size);
        self.out = self.out.add(size + 3);
        true
    }
}
impl Io for Encoder {
    const DECODES: bool = false;
    #[inline(always)]
    unsafe fn is_so(&mut self, p: u32, known: bool) -> bool {
        self.sink.flag_in(ANSWER, p, u32::from(!known));
        known
    }
    #[inline(always)]
    unsafe fn half<const STATE: usize>(&mut self, sums: __m256i, known: usize) -> usize {
        self.sink.put::<STATE>(sums, known as u32);
        known
    }
    #[inline(always)]
    fn exhausted(&self) -> bool {
        false
    }
    unsafe fn next_segment(&mut self, _: usize) -> bool {
        cancel_point();
        let good = self.end_segment();
        self.sink.start(self.coded);
        good
    }
}

struct Decoder<'a> {
    source: RansReader<STATES>,
    input: *const u8,
    input_end: *const u8,
    /// Told how much is complete now and then.
    ready: &'a mut dyn FnMut(usize),
}
impl Decoder<'_> {
    unsafe fn begin_segment(&mut self) -> bool {
        let left = self.input_end.offset_from(self.input) as usize;
        if left < 3 {
            return false;
        }
        let p = self.input;
        let size = usize::from(*p) | usize::from(*p.add(1)) << 8 | usize::from(*p.add(2)) << 16;
        let p = p.add(3);
        if left - 3 < size || !self.source.init(p, p.add(size)) {
            return false;
        }
        self.input = p.add(size);
        true
    }
}
impl Io for Decoder<'_> {
    const DECODES: bool = true;
    #[inline(always)]
    unsafe fn is_so(&mut self, p: u32, _: bool) -> bool {
        self.source.flag_in(ANSWER, p) == 0
    }
    #[inline(always)]
    unsafe fn half<const STATE: usize>(&mut self, sums: __m256i, _: usize) -> usize {
        self.source.decode::<STATE>(sums) as usize
    }
    #[inline(always)]
    fn exhausted(&self) -> bool {
        self.source.overrun()
    }
    unsafe fn next_segment(&mut self, done: usize) -> bool {
        cancel_point();
        let good = self.source.finished_cleanly() && self.begin_segment();
        if good {
            (self.ready)(done);
        }
        good
    }
}

/// Codes n bytes and returns how many that takes, or 0 if it is not less.
///
/// # Safety
/// `text` can be read SLACK bytes past its end, and `out` has n bytes.
pub unsafe fn encode(text: *const u8, n: usize, out: *mut u8, ws: &mut Workspace) -> usize {
    assert!(n <= MAX_BLOCK);
    if n == 0 {
        return 0;
    }
    ws.coded.resize((n * MOST_SYMBOLS).min(SEGMENT) + MOST_SYMBOLS);
    ws.stream.resize(Collector::<STATES>::worst_bytes(ws.coded.len()));
    let mut io = Encoder {
        sink: Collector::default(),
        coded: ws.coded.mut_ptr(),
        stream_end: ws.stream.mut_ptr().add(ws.stream.len()),
        out,
        out_end: out.add(n - 1),
    };
    io.sink.start(io.coded);
    // nobody writes to the text in this direction
    let good = model::run(&mut io, Memory::new(&mut ws.memory), text.cast_mut(), n, n) && io.end_segment();
    if good { io.out.offset_from(out) as usize } else { 0 }
}

/// Restores the first `wanted` of n bytes and writes nothing past the end. False when the input is damaged. `ready(size)`: so much is complete, and
/// nobody writes there any more.
///
/// # Safety
/// `input` can be read SLACK bytes past its end, and `out` has n bytes, with SLACK more that can be read.
pub unsafe fn decode(
    input: *const u8, size: usize, out: *mut u8, n: usize, wanted: usize, ws: &mut Workspace,
    ready: &mut dyn FnMut(usize),
) -> bool {
    // what a byte takes at most, and reading a little ahead
    const { assert!(SLACK >= 2 * MOST_SYMBOLS + 4) };
    if n == 0 || n > MAX_BLOCK || wanted > n {
        return n == 0 && size == 0;
    }
    let mut io = Decoder { source: RansReader::default(), input, input_end: input.add(size), ready };
    io.begin_segment()
        && model::run(&mut io, Memory::new(&mut ws.memory), out, n, wanted)
        && (wanted < n || io.source.finished_cleanly() && io.input == io.input_end)
}

/// Stretches of text whose costs are counted together.
pub const STEP: usize = 16 << 10;
/// How long it is going to take to code or restore a text up to the end of each step. A byte that contexts do not foretell takes as long as 15 others.
/// Which ones these are shows a table that knows what has come after the last four bytes: usual text costs 6 to 7 for a byte.
pub fn costs(text: &[u8]) -> Vec<u64> {
    const BITS: u32 = 16;
    let mut after = Buffer::<u8>::with_size(1 << BITS);
    after.fill_with_zeros();
    let after = after.as_chunks_mut::<{ 1 << BITS }>().0;
    let after = &mut after[0];
    let (mut last, mut sum) = (0u32, 0);
    let steps = text.chunks(STEP).map(|step| {
        let mut missed = 0;
        for &c in step {
            let place = &mut after[(last.wrapping_mul(0x85EB_CA6D) >> (32 - BITS)) as usize];
            missed += u64::from(*place != c);
            *place = c;
            last = last << 8 | u32::from(c);
        }
        sum += step.len() as u64 + 15 * missed;
        sum
    });
    heap::gather(steps)
}
