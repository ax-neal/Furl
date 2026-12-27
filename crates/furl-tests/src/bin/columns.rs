//! Scratch: what the codec for tables makes of files.
use furl_engine::base::Buffer;
use furl_engine::codec::{columns, lz};
use std::time::Instant;
fn main() {
    let mut show = false;
    for path in std::env::args().skip(1) {
        if path == "--show" {
            show = true;
            continue;
        }
        let all = std::fs::read(&path).unwrap();
        let (mut ws, mut sum, mut lz_sum, mut none) = (columns::Workspace::default(), 0, 0, 0);
        let (mut plan, mut pack, mut unpack, mut lz_time) = (0.0, 0.0, 0.0, 0.0);
        let mut last = String::new();
        for part in all.chunks(1 << 20) {
            let mut data = Buffer::copy_of(part);
            data.clear_slack();
            let ms = |t: Instant| t.elapsed().as_secs_f64() * 1e3;
            let mut out = Buffer::<u8>::with_size(lz::bound(part.len()) + 64);
            let t = Instant::now();
            let size = unsafe {
                lz::encode(
                    data.ptr(),
                    0,
                    part.len(),
                    lz::Contents::Other,
                    &[],
                    lz::Effort::Thorough,
                    out.mut_ptr(),
                    &mut Default::default(),
                )
            };
            lz_time += ms(t);
            let size = if size == 0 { part.len() } else { size };
            let t = Instant::now();
            let copy = |from: usize, to: &mut [u8]| to.copy_from_slice(&part[from..][..to.len()]);
            let found = unsafe { columns::find(&data, part.len(), &copy, &mut ws) };
            plan += ms(t);
            lz_sum += size;
            let Some((layout, left)) = found else {
                none += 1;
                sum += size;
                continue;
            };
            if show {
                let now = format!("{} bytes, skip {}: {:?}", layout.record(), layout.skip, layout.fields);
                if now != last {
                    println!("    {left} {now}");
                    last = now;
                }
            }
            let t = Instant::now();
            let packed = unsafe { columns::encode(&data, &layout, &mut ws) };
            pack += ms(t);
            let Some(packed) = packed else {
                sum += size;
                continue;
            };
            let mut input = Buffer::copy_of(&packed);
            input.clear_slack();
            let mut back = Buffer::<u8>::with_size(part.len());
            let t = Instant::now();
            assert!(
                unsafe { columns::decode(&input, &mut back, &mut ws) } && back[..] == *part,
                "it does not come back"
            );
            unpack += ms(t);
            sum += packed.len().min(size);
        }
        let name = std::path::Path::new(&path).file_name().unwrap().to_string_lossy().into_owned();
        println!(
            "{name:20}{:>11} -> {sum:>10} (LZ alone in pieces {lz_sum:>10}), {none} pieces of {} are no table; plan {plan:.1} ms, pack {pack:.1}, unpack {unpack:.1}, LZ {lz_time:.0}",
            all.len(),
            all.len().div_ceil(1 << 20)
        );
    }
}
