//! The volumes of this PC, and where they lie. Nothing that is on them is read for that, and nobody needs special rights to ask.
use std::path::PathBuf;
use std::sync::OnceLock;

use windows_sys::Win32::Foundation::{ERROR_MORE_DATA, GetLastError, INVALID_HANDLE_VALUE};
use windows_sys::Win32::Storage::FileSystem::{
    FindFirstVolumeW, FindNextVolumeW, FindVolumeClose, GetVolumePathNamesForVolumeNameW, OPEN_EXISTING,
};

use super::File;
use crate::base::heap::Roomy;

/// A stretch of a disk, in bytes. The disks have numbers, as in "\\.\PhysicalDrive3".
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Place {
    pub disk: u32,
    pub at: u64,
    pub size: u64,
}

fn text(name: &[u16]) -> String {
    String::from_utf16_lossy(&name[..name.iter().position(|c| *c == 0).unwrap_or(name.len())])
}

/// The names of all volumes, as Windows gives them: "\\?\Volume{...}\".
pub fn volumes() -> Vec<String> {
    let (mut all, mut name) = (Vec::new(), [0; 64]);
    unsafe {
        let search = FindFirstVolumeW(name.as_mut_ptr(), name.len() as u32);
        if search == INVALID_HANDLE_VALUE {
            return all;
        }
        loop {
            all.add(text(&name));
            if FindNextVolumeW(search, name.as_mut_ptr(), name.len() as u32) == 0 {
                break;
            }
        }
        FindVolumeClose(search);
    }
    all
}
/// Where a volume lies: one place, unless it is spread over several. `volume`: "\\?\Volume{...}\" or "C:\". None if Windows does not say.
pub fn places_of(volume: &str) -> Option<Vec<Place>> {
    const GET_VOLUME_DISK_EXTENTS: u32 = 0x0056_0000;
    const MOST: usize = 32;
    let bare = volume.trim_end_matches('\\');
    let device = if bare.len() == 2 { format!(r"\\.\{bare}") } else { bare.to_string() };
    let name: Vec<u16> = device.encode_utf16().chain([0]).collect();
    // to ask, but not to read
    let handle = File::open_handle(&name, 0, File::ALL, OPEN_EXISTING, 0)?;
    let volume = File { handle: Ok(handle), path: PathBuf::from(device), together: OnceLock::new() };
    // how many there are, and then for each the disk, the first byte and the size, all of them in eight bytes
    let mut answer = [0u64; 1 + 3 * MOST];
    let there = volume.control(GET_VOLUME_DISK_EXTENTS, &0u8, &mut answer)?;
    let count = answer[0] as u32 as usize;
    let places = answer.get(1..1 + 3 * count).filter(|_| there > 3 * count)?;
    Some(places.chunks_exact(3).map(|p| Place { disk: p[0] as u32, at: p[1], size: p[2] }).collect())
}
/// Where people see this volume: as a drive ("C:\\") or in a folder. Nothing if they do not.
pub fn paths_of(volume: &str) -> Vec<String> {
    let name: Vec<u16> = volume.encode_utf16().chain([0]).collect();
    let (mut paths, mut size) = (vec![0; 512], 0);
    for _ in 0..3 {
        // names with a zero behind each, and another one behind all of them
        let (to, room) = (paths.as_mut_ptr(), paths.len() as u32);
        if unsafe { GetVolumePathNamesForVolumeNameW(name.as_ptr(), to, room, &mut size) } != 0 {
            return paths.split(|c| *c == 0).take_while(|p| !p.is_empty()).map(String::from_utf16_lossy).collect();
        }
        if unsafe { GetLastError() } != ERROR_MORE_DATA {
            break;
        }
        paths.resize(size as usize, 0);
    }
    Vec::new()
}
