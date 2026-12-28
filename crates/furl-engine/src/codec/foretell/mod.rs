//! Programs, tables and everything else that consists of records, foretold bit by bit.
//!
//! That makes them 5 to 30 % smaller than LZ does, but takes as long to unpack as to pack, two to three hundred nanoseconds for a byte, so it is for the best
//! level alone. Blocks know nothing of each other.
//!
//! **Periods.** In a table the byte above counts for as much as the one before. How long a record is may change every few kilobytes, so whoever packs looks for the
//! distance at which most bytes come again, and the stream begins with a list of these.
mod model;
mod tables;

use model::Memory;

use super::segments;
use crate::base::bytes::{ByteReader, ByteWriter};
use crate::base::heap;

/// Matches know their place by its lower bits.
pub const MAX_BLOCK: usize = 8 << 20;
/// How large the tables of a block are, from small to large.
pub const SIZES: usize = 3;
/// So many bytes have a period in common.
const STRETCH: usize = 4096;
/// Where nothing comes again at a certain distance, it counts as four: many processors have instructions of that size.
const USUAL: u8 = 4;
const LONGEST: usize = 64;

/// Scratch memory, reusable between calls.
#[derive(Default)]
pub struct Workspace {
    memory: Memory,
    space: segments::Space,
}

/// The distance at which most bytes of a stretch come again.
fn period(text: &[u8]) -> u8 {
    // too little to tell
    if text.len() < 256 {
        return USUAL;
    }
    let (mut most, mut best) = (0, 0);
    for distance in 2..=LONGEST {
        let alike = text[distance..].iter().zip(text).map(|(a, b)| u32::from(a == b)).sum::<u32>() as usize;
        let alike = alike * text.len() / (text.len() - distance);
        // a multiple of the right one is no better
        if alike > most + most / 16 {
            (most, best) = (alike, distance);
        }
    }
    if most * 20 < text.len() { USUAL } else { best as u8 }
}
/// How many stretches in a row have the same period, and which it is.
fn write_periods(all: &[u8], w: &mut ByteWriter) {
    for run in all.chunk_by(|a, b| a == b) {
        w.number(run.len() as u64);
        w.byte(run[0].into());
    }
}
fn read_periods(r: &mut ByteReader, n: usize) -> Option<Vec<u8>> {
    let count = n.div_ceil(STRETCH);
    let mut all = heap::list(count);
    while all.len() < count {
        let (more, period) = (r.number_up_to((count - all.len()) as u64), r.byte());
        if !r.ok() || more == 0 || !(2..=LONGEST).contains(&usize::from(period)) {
            return None;
        }
        all.extend(core::iter::repeat_n(period, more as usize));
    }
    Some(all)
}

/// Which size the tables of a block of n bytes should have if there are so many blocks. All of them together find room in the caches of a large processor. It
/// takes time to clear large ones, and a small block gains less than 0.5 % by them.
pub fn size_for(n: usize, blocks: usize) -> usize {
    let most = match n >> 10 {
        0..128 => 0,
        128..512 => 1,
        _ => 2,
    };
    most.min(match blocks {
        0..8 => 2,
        8..20 => 1,
        _ => 0,
    })
}

/// Codes n bytes and returns how many that takes, or 0 if it is not less.
///
/// # Safety
/// `text` can be read SLACK bytes past its end, and `out` has n bytes.
pub unsafe fn encode(text: *const u8, n: usize, tables: usize, out: *mut u8, ws: &mut Workspace) -> usize {
    assert!(n <= MAX_BLOCK && tables < SIZES);
    if n == 0 {
        return 0;
    }
    let periods = heap::gather(core::slice::from_raw_parts(text, n).chunks(STRETCH).map(period));
    let mut head = ByteWriter::new();
    head.byte(tables as u32);
    write_periods(&periods, &mut head);
    if head.len() >= n {
        return 0;
    }
    out.copy_from_nonoverlapping(head.data().as_ptr(), head.len());
    let (memory, most) = (&mut ws.memory, n - 1 - head.len());
    // nobody writes to the text in this direction
    memory.forget(tables);
    let run = |io: &mut segments::Encoder| model::run(io, memory, tables, text.cast_mut(), n, &periods);
    let size = segments::encode(n, out.add(head.len()), most, &mut ws.space, run);
    if size == 0 { 0 } else { head.len() + size }
}

/// Restores n bytes and writes nothing past the end. False when the input is damaged.
///
/// # Safety
/// `input` can be read SLACK bytes past its end, and `out` has n bytes, with SLACK more that can be read.
pub unsafe fn decode(input: *const u8, size: usize, out: *mut u8, n: usize, ws: &mut Workspace) -> bool {
    if n == 0 || n > MAX_BLOCK {
        return n == 0 && size == 0;
    }
    let mut r = ByteReader::new(core::slice::from_raw_parts(input, size));
    let tables = usize::from(r.byte());
    let Some(periods) = read_periods(&mut r, n).filter(|_| tables < SIZES) else { return false };
    ws.memory.forget(tables);
    let run = |io: &mut segments::Decoder| model::run(io, &mut ws.memory, tables, out, n, &periods);
    segments::decode(input.add(size - r.left()), r.left(), true, &mut |_| (), run)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn periods_come_back() {
        let mut text = Vec::new();
        for (record, stretches) in [(12, 3), (4, 1), (57, 2)] {
            let noise = |i: usize| ((i as u32).wrapping_mul(0x9E37_79B1) ^ 0x5bd1).wrapping_mul(0xD6E8_FEB9) >> 24;
            let byte = |i: usize| if i % record < 2 { noise(i) as u8 } else { (i % record) as u8 };
            text.extend((0..stretches * STRETCH).map(byte));
        }
        text.extend([7; 100]);
        let all: Vec<u8> = text.chunks(STRETCH).map(period).collect();
        assert_eq!(all, [12, 12, 12, 4, 57, 57, USUAL]);
        let mut w = ByteWriter::new();
        write_periods(&all, &mut w);
        let mut r = ByteReader::new(w.data());
        assert_eq!(read_periods(&mut r, text.len()).as_ref(), Some(&all));
        assert!(r.at_end());
        // too many, none at all, and distances that do not exist
        for bad in [&[8, 4][..], &[0, 4], &[7, 1], &[7, 65], &[6, 4], &[]] {
            assert!(read_periods(&mut ByteReader::new(bad), text.len()).is_none(), "{bad:?}");
        }
    }
}
