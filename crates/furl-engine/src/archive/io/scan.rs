//! Lists what is on the disk.
use core::ops::Bound;
use core::sync::atomic::{AtomicBool, Ordering};
use std::collections::BTreeSet;
use std::ffi::OsStr;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, OnceLock};

use super::names::{order_in_folder, wildcard_match};
use super::{File, MadeUp, archive_name, error_of, facts_of, list_folder};
use crate::archive::attributes::{HIDDEN, SYSTEM, is_link};
use crate::base::agenda::Agenda;
use crate::base::heap::Roomy;
use crate::base::pool::{Pool, lock};
use crate::base::{Fault, Res};
use crate::{Errc, Error, Input, Result, Skipped};

/// What the system says about a file or folder.
#[derive(Clone, Copy, Default, Debug)]
pub struct Facts {
    pub size: u64,
    pub modified: u64,
    pub attributes: u32,
    pub folder: bool,
    /// What is in the folder goes into the archive as well.
    pub go_inside: bool,
    /// A link to a folder, on Windows: `Links` says whether to go there. Links to files count as the files.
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
        match &self.made {
            Some(made) if made.is_still() => self.open(),
            // what it is made of is another matter
            Some(_) => Err(Errc::AccessDenied.into()),
            None => File::open_still(&self.source),
        }
    }
}

/// What was left out, or a folder that nobody could look into, and its name in the archive.
pub type Missed = (Skipped, String);

/// The link is there, what it leads to may not be.
pub fn of_a_link(e: Error) -> Error {
    match e.code {
        Errc::NotFound => Error { detail: "What this link leads to was not found.".into(), ..e },
        _ => e,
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

/// Which links to folders are followed.
///
/// Those that lie in what is packed all are, so that a folder comes out as people see it. Of others, which are only found behind a link, each place is
/// entered once, and only if it is not packed anyway: projects can have hundreds of links to each other, and more ways through them than anybody
/// can go. Whoever walks through folders looks at these when all else is done, in an order that does not depend on chance.
pub struct Links {
    /// What is packed, as it is really called.
    roots: BTreeSet<PathBuf>,
}
impl Links {
    pub fn of(inputs: impl Iterator<Item = PathBuf>) -> Self {
        let mut roots = BTreeSet::new();
        inputs.for_each(|path| roots.extend(std::fs::canonicalize(path)));
        Self { roots }
    }
    /// An error if people have to be told that something is missing.
    pub fn look(&self, link: &Path, attributes: u32, folder: &Path) -> Result<Lead> {
        // There are some in every profile that lead old programs to the new places, and Windows lets nobody look through them.
        if attributes & (HIDDEN | SYSTEM) == HIDDEN | SYSTEM {
            return Ok(Lead::Nowhere);
        }
        let real = |path: &Path| {
            let problem = |e: std::io::Error| of_a_link(error_of(e.raw_os_error().unwrap_or_default() as u32, link));
            std::fs::canonicalize(path).map_err(problem)
        };
        let to = self.judge(real(link)?, &real(folder)?, link.file_name());
        to.ok_or_else(|| Error::new(Errc::Unsupported, "This leads to a whole drive, which was left out.", link))
    }
    /// `to`, `here`: where the link leads, and where it lies, as these are really called. None if that is a drive.
    fn judge(&self, to: PathBuf, here: &Path, leaf: Option<&OsStr>) -> Option<Lead> {
        // one that has no letter is called like the folder that it is seen in
        if to.parent().is_none() || leaf.is_some_and(|leaf| to == here.join(leaf)) {
            return None;
        }
        // in the order of paths, what lies in a folder comes right behind it
        let next = self.roots.range::<Path, _>((Bound::Excluded(&*to), Bound::Unbounded)).next();
        let is_above = next.is_some_and(|root| root.starts_with(&to));
        Some(if is_above || here.starts_with(&to) { Lead::Back(to) } else { Lead::To(to) })
    }
}
#[derive(PartialEq, Eq, Debug)]
pub enum Lead {
    To(PathBuf),
    /// To a folder that it lies in, or that holds what is packed. Nobody goes there.
    Back(PathBuf),
    /// Nobody would miss anything.
    Nowhere,
}
/// The places that links have led to.
#[derive(Default)]
pub struct Entered(BTreeSet<PathBuf>);
impl Entered {
    pub fn add(&mut self, to: PathBuf) {
        self.0.insert(to);
    }
    /// Whether what is there is packed already.
    fn knows(&self, to: &Path, links: &Links) -> bool {
        to.ancestors().any(|x| self.0.contains(x) || links.roots.contains(x))
    }
    /// For a link that was found behind another one: whether nobody has been there so far.
    pub fn enter(&mut self, to: PathBuf, links: &Links) -> bool {
        !self.knows(&to, links) && self.0.insert(to)
    }
}
/// A link that nobody can judge before all others have been followed.
struct Later {
    path: PathBuf,
    name: String,
    to: PathBuf,
}

/// Folders are listed side by side, but everything ends up in the order one thread would have found it.
struct Folder {
    path: PathBuf,
    /// In the archive.
    name: String,
    /// It has been reached through a link.
    behind: bool,
    listing: OnceLock<Listing>,
}
#[derive(Default)]
struct Listing {
    entries: Vec<Found>,
    folders: Vec<Arc<Folder>>,
    problems: Vec<Missed>,
}
struct Scan<'a> {
    exclude: &'a [String],
    inputs: &'a [Input],
    /// As soon as there is one.
    links: OnceLock<Links>,
    entered: Mutex<Entered>,
    /// Those that lie behind another one.
    later: Mutex<Vec<Later>>,
    back: Mutex<Vec<Later>>,
    on_found: Mutex<&'a (dyn Fn(&Found) -> bool + Sync)>,
    cancelled: AtomicBool,
}
impl Scan<'_> {
    fn links(&self) -> &Links {
        self.links.get_or_init(|| Links::of(self.inputs.iter().map(source_of)))
    }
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
            let name = if folder.name.is_empty() { shown } else { format!("{}/{shown}", folder.name) };
            let facts = match facts {
                Ok(facts) => facts,
                Err(reason) => {
                    l.problems.add((Skipped { path: folder.path.join(&leaf), reason }, name));
                    return true;
                }
            };
            let mut x = Found::new(folder.path.join(&leaf), name, &facts);
            let mut inside = facts.go_inside.then_some(folder.behind);
            if facts.link {
                match self.links().look(&x.source, facts.attributes, &folder.path) {
                    Ok(Lead::Nowhere) => {}
                    Ok(Lead::Back(to)) => {
                        lock(&self.back).add(Later { path: x.source.clone(), name: x.name.clone(), to });
                    }
                    Ok(Lead::To(to)) => {
                        x.modified = facts_of(&x.source).map_or(x.modified, |real| real.modified);
                        if folder.behind {
                            lock(&self.later).add(Later { path: x.source.clone(), name: x.name.clone(), to });
                        } else {
                            lock(&self.entered).add(to);
                            inside = Some(true);
                        }
                    }
                    Err(reason) => l.problems.add((Skipped { path: x.source.clone(), reason }, x.name.clone())),
                }
            }
            let go_on = self.note(&x);
            all.add((order, x, inside));
            go_on
        });
        if let Err(reason) = done {
            l.problems.add((Skipped { path: folder.path.clone(), reason }, folder.name.clone()));
        }
        // Not every disk lists its files in an order. An archive should not depend on that.
        all.sort_unstable_by(|a, b| a.0.cmp(&b.0));
        for (_, x, inside) in all {
            if let Some(behind) = inside
                && !self.cancelled.load(Ordering::Relaxed)
            {
                let (path, name) = (x.source.clone(), x.name.clone());
                l.folders.add(Arc::new(Folder { path, name, behind, listing: OnceLock::new() }));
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
fn collect(folder: Arc<Folder>, found: &mut Vec<Found>, missed: &mut Vec<Missed>) {
    // nobody else has it any more, and paths can have thousands of levels
    let mut open = vec![folder];
    while let Some(folder) = open.pop() {
        let Some(listing) = Arc::into_inner(folder).and_then(|f| f.listing.into_inner()) else { continue };
        missed.add_each(listing.problems);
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
) -> Res<(Vec<Found>, Vec<Missed>)> {
    let (mut found, mut missed) = (Vec::new(), Vec::new());
    let scan = Scan {
        exclude,
        inputs,
        links: OnceLock::new(),
        entered: Mutex::default(),
        later: Mutex::default(),
        back: Mutex::default(),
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
                missed.add((Skipped { reason, path: source }, name_of(input)));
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
            let root = Folder { path: source, name, behind: false, listing: OnceLock::new() };
            walk(&scan, vec![Arc::new(root)], pool, &mut found, &mut missed)?;
        }
        if scan.cancelled.load(Ordering::Relaxed) {
            return Err(Fault::Cancelled);
        }
    }
    loop {
        let mut later = core::mem::take(&mut *lock(&scan.later));
        if later.is_empty() {
            break;
        }
        later.sort_unstable_by(|a, b| (&a.name, &a.path).cmp(&(&b.name, &b.path)));
        let mut folders = Vec::new();
        for Later { path, name, to } in later {
            if lock(&scan.entered).enter(to, scan.links()) {
                folders.add(Arc::new(Folder { path, name, behind: true, listing: OnceLock::new() }));
            }
        }
        walk(&scan, folders, pool, &mut found, &mut missed)?;
        if scan.cancelled.load(Ordering::Relaxed) {
            return Err(Fault::Cancelled);
        }
    }
    let mut back = core::mem::take(&mut *lock(&scan.back));
    back.sort_unstable_by(|a, b| (&a.name, &a.path).cmp(&(&b.name, &b.path)));
    let mut told = BTreeSet::new();
    for Later { path, name, to } in back {
        // any number of links can lead there, and each can have been found in several ways: to tell it once for every place is enough
        if !lock(&scan.entered).knows(&to, scan.links()) && told.insert(to) {
            let why = "This link leads back to a folder that it lies in, and was not followed.";
            missed.add((Skipped { reason: Error::new(Errc::Unsupported, why, &path), path }, name));
        }
    }
    Ok((found, missed))
}
fn walk(
    scan: &Scan<'_>, folders: Vec<Arc<Folder>>, pool: &Pool, found: &mut Vec<Found>, missed: &mut Vec<Missed>,
) -> Res {
    if !folders.is_empty() {
        let agenda = Agenda::new(pool);
        agenda.run(folders.len(), usize::MAX, |i| list(scan, folders[i].clone(), &agenda))?;
    }
    folders.into_iter().for_each(|folder| collect(folder, found, missed));
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// By their names alone: a test that has a link to a real drive could one day clear it away with everything on the drive.
    #[test]
    fn where_links_lead() {
        let (drive, share) = if cfg!(windows) { (r"\\?\X:\", r"\\?\UNC\pc\share\") } else { ("/", "/") };
        let at = |path: &str| Path::new(drive).join(path);
        let links = Links { roots: BTreeSet::from([at("p/a"), at("p/b/c/file"), at("p-/x")]) };
        let judge = |to: &Path, here: &str| links.judge(to.into(), &at(here), Some("link".as_ref()));
        // a whole drive or share, and one without a letter
        for to in [Path::new(drive), Path::new(share), &at("p/a/link")] {
            assert_eq!(judge(to, "p/a"), None, "{}", to.display());
        }
        // to where it lies, or to what holds something that is packed
        for (to, here) in
            [("p/a", "p/a"), ("p/a", "p/a/deep/er"), ("p", "p/a"), ("p", "far"), ("p/b", "p/a"), ("p-", "far")]
        {
            assert_eq!(judge(&at(to), here), Some(Lead::Back(at(to))), "{to} from {here}");
        }
        for (to, here) in [("p/a/deep", "p/a"), ("p/a", "far"), ("p/a", "p/a-"), ("p/b/c/d", "p/a"), ("far", "p/a")] {
            assert_eq!(judge(&at(to), here), Some(Lead::To(at(to))), "{to} from {here}");
        }
        // what lies in a place that is packed, or where somebody has been, is known
        let mut entered = Entered::default();
        entered.add(at("far"));
        for (to, new) in
            [("p/a/deep", false), ("far/away", false), ("p/c", true), ("p/c/d", false), ("p/cd", true), ("p", true)]
        {
            assert_eq!(entered.enter(at(to), &links), new, "{to}");
        }
    }
}
