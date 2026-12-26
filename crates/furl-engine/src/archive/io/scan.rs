//! Lists what is on the disk.
use core::sync::atomic::{AtomicBool, Ordering};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, OnceLock};

use super::names::{order_in_folder, wildcard_match};
use super::{File, MadeUp, archive_name, error_of, facts_of, list_folder};
use crate::archive::attributes::{HIDDEN, SYSTEM, is_link};
use crate::base::agenda::Agenda;
use crate::base::heap::Roomy;
use crate::base::pool::{Pool, lock};
use crate::base::{Fault, Res};
use crate::{Input, Result, Skipped};

/// What the system says about a file or folder.
#[derive(Clone, Copy, Default, Debug)]
pub struct Facts {
    pub size: u64,
    pub modified: u64,
    pub attributes: u32,
    pub folder: bool,
    /// What is in the folder goes into the archive as well.
    pub go_inside: bool,
    /// A link to a folder, on Windows: `Followed` says whether to go there. Links to files count as the files.
    pub link: bool,
}

#[derive(Clone, Default, Debug)]
pub struct Found {
    pub source: PathBuf,
    /// Archive path, '/' separated. What is no Unicode on disk has a replacement character here.
    pub name: String,
    pub size: u64,
    pub modified: u64,
    pub attributes: u32,
    pub folder: bool,
    /// What an earlier version of the archive has of it: where that begins in the stream, and its size.
    pub older: Option<(u64, u64)>,
    /// There is no such file: this is what is read instead.
    pub made: Option<Arc<dyn MadeUp>>,
}

impl Found {
    fn new(source: PathBuf, name: String, facts: &Facts) -> Self {
        let Facts { size, modified, attributes, folder, .. } = *facts;
        Self { source, name, size, modified, attributes, folder, older: None, made: None }
    }
    /// The file, or where the link leads.
    pub fn open(&self) -> Result<File> {
        match &self.made {
            Some(made) => Ok(File::made_up(made.clone(), &self.source)),
            None if is_link(self.attributes) => File::open_link(&self.source),
            None => File::open(&self.source),
        }
    }
    /// Nobody else can change it while it is open. Fails if that is not certain.
    pub fn open_still(&self) -> Result<File> {
        if self.made.as_ref().is_some_and(|m| m.is_still()) { self.open() } else { File::open_still(&self.source) }
    }
}

/// Asks for the size of the file itself instead of what its folder says about it.
pub fn refresh_size(file: &mut Found) {
    if !is_link(file.attributes)
        && file.made.is_none()
        && let Ok(facts) = facts_of(&file.source)
    {
        file.size = facts.size;
    }
}

/// The links to folders that lead to where somebody is, as the places where they really lead.
///
/// They are followed, with three exceptions that stay empty folders. One that leads back to a folder in which it lies would never come to an
/// end. Behind a link, others to what is packed anyway are left alone: in projects that have hundreds of links to each other there are
/// more ways than anybody can go. And a whole drive is more than anybody expects of a folder.
#[derive(Clone, Default, Debug)]
pub struct Followed {
    /// Where they lead.
    to: Vec<PathBuf>,
    /// Where they lie, and what is named by itself, which may be a link as well.
    from: Vec<PathBuf>,
}
impl Followed {
    /// None so far, for a folder that is named.
    pub fn begin(folder: &Path) -> Self {
        let full = std::path::absolute(folder).unwrap_or_default();
        let from = full.parent().and_then(|p| std::fs::canonicalize(p).ok());
        Self { to: Vec::new(), from: from.into_iter().collect() }
    }
    /// `folder`: where the link lies. `roots`: what is packed, as it is really called. None if it is not to be followed. An error if it leads
    /// nowhere.
    pub fn by(&self, link: &Path, attributes: u32, folder: &Path, roots: &[PathBuf]) -> std::io::Result<Option<Self>> {
        // Windows has some in every profile that lead old programs to the new places, and lets nobody look through them
        if attributes & (HIDDEN | SYSTEM) == HIDDEN | SYSTEM {
            return Ok(None);
        }
        let (to, here) = (std::fs::canonicalize(link)?, std::fs::canonicalize(folder)?);
        let is_drive = to.parent().is_none() || link.file_name().is_some_and(|leaf| to == here.join(leaf));
        let is_back = self.to.iter().chain(&self.from).chain([&here]).any(|x| x.starts_with(&to));
        let is_known = !self.to.is_empty() && roots.iter().chain(&self.to).any(|x| to.starts_with(x));
        if is_drive || is_back || is_known {
            return Ok(None);
        }
        let mut all = self.clone();
        all.to.push(to);
        all.from.push(here);
        Ok(Some(all))
    }
}

/// Folders are listed side by side, but everything ends up in the order one thread would have found it.
struct Folder {
    path: PathBuf,
    /// In the archive.
    name: String,
    followed: Followed,
    listing: OnceLock<Listing>,
}
#[derive(Default)]
struct Listing {
    entries: Vec<Found>,
    folders: Vec<Arc<Folder>>,
    problems: Vec<Skipped>,
}
struct Scan<'a> {
    exclude: &'a [String],
    inputs: &'a [Input],
    /// What these are really called, as soon as there is a link.
    roots: OnceLock<Vec<PathBuf>>,
    on_found: Mutex<&'a (dyn Fn(&Found) -> bool + Sync)>,
    cancelled: AtomicBool,
}
impl Scan<'_> {
    fn note(&self, f: &Found) -> bool {
        let on_found = lock(&self.on_found);
        if !on_found(f) {
            self.cancelled.store(true, Ordering::Relaxed);
        }
        !self.cancelled.load(Ordering::Relaxed)
    }
    fn read(&self, folder: &Folder) -> Listing {
        let mut l = Listing::default();
        let mut all = Vec::new();
        let done = list_folder(&folder.path, |leaf, facts| {
            let shown = archive_name(&leaf);
            let order = order_in_folder(&shown);
            if self.exclude.iter().any(|p| wildcard_match(p, &shown)) {
                return true;
            }
            let facts = match facts {
                Ok(facts) => facts,
                Err(reason) => {
                    l.problems.add(Skipped { path: folder.path.join(&leaf), reason });
                    return true;
                }
            };
            let name = if folder.name.is_empty() { shown } else { format!("{}/{shown}", folder.name) };
            let mut x = Found::new(folder.path.join(&leaf), name, &facts);
            let mut inside = facts.go_inside.then(|| folder.followed.clone());
            if facts.link {
                let real = |input: &Input| std::fs::canonicalize(source_of(input)).ok();
                let roots = self.roots.get_or_init(|| self.inputs.iter().filter_map(real).collect());
                match folder.followed.by(&x.source, facts.attributes, &folder.path, roots) {
                    Ok(followed) => inside = followed,
                    Err(e) => {
                        let reason = error_of(e.raw_os_error().unwrap_or_default() as u32, &x.source);
                        l.problems.add(Skipped { path: x.source.clone(), reason });
                    }
                }
                if inside.is_some()
                    && let Ok(real) = facts_of(&x.source)
                {
                    x.modified = real.modified;
                }
            }
            let go_on = self.note(&x);
            all.add((order, x, inside));
            go_on
        });
        if let Err(reason) = done {
            l.problems.add(Skipped { path: folder.path.clone(), reason });
        }
        // Not every disk lists its files in an order. An archive should not depend on that.
        all.sort_unstable_by(|a, b| a.0.cmp(&b.0));
        for (_, x, inside) in all {
            if let Some(followed) = inside
                && !self.cancelled.load(Ordering::Relaxed)
            {
                let (path, name) = (x.source.clone(), x.name.clone());
                l.folders.add(Arc::new(Folder { path, name, followed, listing: OnceLock::new() }));
            }
            l.entries.add(x);
        }
        l
    }
}
fn list<'a>(scan: &'a Scan<'_>, folder: Arc<Folder>, agenda: &Agenda<'a>) -> Res {
    if scan.cancelled.load(Ordering::Relaxed) {
        return Ok(());
    }
    let listing = scan.read(&folder);
    for sub in &listing.folders {
        let sub = sub.clone();
        agenda.add(move |agenda| list(scan, sub, agenda));
    }
    let _ = folder.listing.set(listing);
    Ok(())
}
fn collect(folder: Arc<Folder>, found: &mut Vec<Found>, skipped: &mut Vec<Skipped>) {
    // nobody else has it any more, and paths can have thousands of levels
    let mut open = vec![folder];
    while let Some(folder) = open.pop() {
        let Some(listing) = Arc::into_inner(folder).and_then(|f| f.listing.into_inner()) else { continue };
        skipped.add_each(listing.problems);
        found.add_each(listing.entries);
        open.add_each(listing.folders.into_iter().rev());
    }
}

/// What an input is on the disk; "folder\\" and "folder" mean the same.
pub fn source_of(input: &Input) -> PathBuf {
    input.source.components().collect()
}
/// What it is called in the archive: empty if only what is in there matters, as for a whole drive.
pub fn name_of(input: &Input) -> String {
    let mut name = input.archive_path.clone();
    if name.is_empty() {
        let full = std::path::absolute(source_of(input)).unwrap_or_default();
        name = archive_name(full.file_name().unwrap_or_default());
    }
    name = name.replace('\\', "/");
    name.truncate(name.trim_end_matches('/').len());
    name
}

/// Lists files and folders below the inputs. `on_found` is told everything at once; the scan is cancelled when it returns
/// false.
pub fn scan(
    inputs: &[Input], exclude: &[String], pool: &Pool, on_found: &(dyn Fn(&Found) -> bool + Sync),
) -> Res<(Vec<Found>, Vec<Skipped>)> {
    let (mut found, mut skipped) = (Vec::new(), Vec::new());
    let scan = Scan {
        exclude,
        inputs,
        roots: OnceLock::new(),
        on_found: Mutex::new(on_found),
        cancelled: AtomicBool::new(false),
    };
    for input in inputs {
        let source = source_of(input);
        // What is named goes by the same rules as what lies in a folder: on Linux it is the shell that names everything there.
        if let Some(leaf) = source.file_name().map(archive_name)
            && exclude.iter().any(|p| wildcard_match(p, &leaf))
        {
            continue;
        }
        let facts = match facts_of(&source) {
            Ok(facts) => facts,
            Err(reason) => {
                skipped.push(Skipped { reason, path: source });
                continue;
            }
        };
        let name = name_of(input);
        let f = Found::new(source.clone(), name.clone(), &facts);
        if !name.is_empty() {
            scan.note(&f);
            found.push(f);
        }
        if facts.go_inside && !scan.cancelled.load(Ordering::Relaxed) {
            let followed = Followed::begin(&source);
            let root = Arc::new(Folder { path: source, name, followed, listing: OnceLock::new() });
            {
                let agenda = Agenda::new(pool);
                agenda.run(1, usize::MAX, |_| list(&scan, root.clone(), &agenda))?;
            }
            collect(root, &mut found, &mut skipped);
        }
        if scan.cancelled.load(Ordering::Relaxed) {
            return Err(Fault::Cancelled);
        }
    }
    Ok((found, skipped))
}
