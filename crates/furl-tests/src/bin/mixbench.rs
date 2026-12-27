//! Scratch: how long the mixer takes for recorded blocks. mixbench THREADS SECONDS FILE...
use furl_engine::base::Buffer;
use furl_engine::codec::mix;
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering::Relaxed};
use std::time::Instant;
fn load(path: &str) -> Vec<Vec<u8>> {
    let all = std::fs::read(path).unwrap();
    let number = |at: usize| u32::from_le_bytes(all[at..at + 4].try_into().unwrap()) as usize;
    let (mut out, mut at) = (Vec::new(), 0);
    while at < all.len() {
        let (n, size) = (number(at), number(at + 4));
        at += 8 + 4 * n;
        out.push(all[at..at + size].to_vec());
        at += size;
    }
    out
}
fn main() {
    let mut args = std::env::args().skip(1);
    let threads: usize = args.next().unwrap().parse().unwrap();
    let rounds: usize = args.next().unwrap().parse().unwrap();
    for path in args {
        let blocks = load(&path);
        let mut coded = Vec::new();
        let (mut sum, mut bytes) = (0, 0);
        let sizes: Vec<Buffer<u8>> = std::thread::scope(|s| {
            let all: Vec<_> = blocks
                .iter()
                .map(|b| {
                    s.spawn(move || {
                        let mut from = Buffer::copy_of(b);
                        from.clear_slack();
                        let mut to = Buffer::<u8>::with_size(b.len() + 64);
                        let n = unsafe { mix::encode(from.ptr(), b.len(), to.mut_ptr(), &mut Default::default()) };
                        let mut x = Buffer::copy_of(&to[..n]);
                        x.clear_slack();
                        x
                    })
                })
                .collect();
            all.into_iter().map(|x| x.join().unwrap()).collect()
        });
        for (b, c) in blocks.iter().zip(sizes) {
            sum += c.len();
            bytes += b.len();
            coded.push(c);
        }
        let (enc, dec) = (AtomicU64::new(0), AtomicU64::new(0));
        let (next, done) = (AtomicUsize::new(0), AtomicUsize::new(0));
        let start = Instant::now();
        std::thread::scope(|s| {
            for _ in 0..threads {
                s.spawn(|| {
                    let mut ws = mix::Workspace::default();
                    loop {
                        let i = next.fetch_add(1, Relaxed);
                        if i >= rounds {
                            break;
                        }
                        let (b, c) = (&blocks[i % blocks.len()], &coded[i % blocks.len()]);
                        let mut from = Buffer::copy_of(b);
                        from.clear_slack();
                        let mut to = Buffer::<u8>::with_size(b.len() + 64);
                        let t = Instant::now();
                        let n = unsafe { mix::encode(from.ptr(), b.len(), to.mut_ptr(), &mut ws) };
                        enc.fetch_add(t.elapsed().as_nanos() as u64, Relaxed);
                        assert_eq!(n, c.len());
                        let t = Instant::now();
                        assert!(unsafe {
                            mix::decode(c.ptr(), c.len(), to.mut_ptr(), b.len(), b.len(), &mut ws, &mut |_| ())
                        });
                        dec.fetch_add(t.elapsed().as_nanos() as u64, Relaxed);
                        assert!(to[..b.len()] == b[..]);
                        done.fetch_add(b.len(), Relaxed);
                    }
                });
            }
        });
        let n = done.load(Relaxed) as f64;
        println!(
            "{:28} {} blocks, {bytes} -> {sum}; {threads} threads: pack {:.1} ns, unpack {:.1} ns per byte, all {:.0} MB/s",
            path.rsplit('/').nth(1).unwrap(),
            blocks.len(),
            enc.load(Relaxed) as f64 / n,
            dec.load(Relaxed) as f64 / n,
            2.0 * n / start.elapsed().as_secs_f64() / 1e6
        );
    }
}
