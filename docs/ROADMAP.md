# Roadmap

This roadmap tracks work in progress, plans and decisions. The [compression dream sheet](DREAM-SHEET.md) lists experiments to try for smaller archives
and less memory at the same speed. [Research notes](RESEARCH.md) give the results of past trials, including the [measurements behind these tasks](RESEARCH-2026-12-24.md).

**The goal.** One level, `-2` (the default), that makes smaller archives than 7-Zip -mx9 and packs and unpacks faster than zstd at its default. It is not
reached everywhere and may not be for a long time: it is the direction for every decision, not a condition for being done. Where `-2` is far ahead on one side, that lead is spent on the other.

**The other levels** (the owner on 25 December 2026). `-3` may be slower than zstd, but has to be much smaller than 7-Zip and still much faster than it. `-1` has to beat zstd at its default always: smaller, and faster in both directions.

**Rules for this work.** Changes are judged by every data set, not by the total, and confirmed on data that was not used for tuning. What does not deliver is
written down with its numbers and left out. New versions open every archive that a released version has made; older versions of Furl do not have to open
new ones. Pushing and releasing is left to the owner.

## Where things are (29 December 2026)

- **Published:** 1.5.7, on 29 December. What each version has brought stands in [CHANGELOG.md](../CHANGELOG.md).
- **Three branches** (the owner on 26 December): `main` is what has been released, `dev` is the next release and could go out at any time, `experimental` is what is not good enough for that yet. Work on `dev`; whatever needs more than a few days or another version
  of the format begins on `experimental`, which takes over what `dev` has.
- **Next: 1.6 with version 5 of the format and Ultra,** from `experimental`. The owner on 29 December: today, if it is stable enough. What it takes stands [below](#version-5-of-the-format). Version 5 is final from then on; new methods come with a version 6.
- **On GitHub:** #13 is out and waits for somebody who reads Chinese. #18 is open together with the pull request #16, which it comes from. A pull request stays open until its issue is fixed.
- **Research goes on all the time, for all kinds of files** (the owner on 29 December). First where 7-Zip or zstd is better than Furl: the [dream sheet](DREAM-SHEET.md) begins with that list, made out of the measured numbers, and has Ultra as a level of its own. What is tried next follows from it.

## Wishes

Done in 1.5.7, from the owner on 28 December:

- [x] **The app reacts more quickly.** What people do all the time took about 1 ms already; the start was slow and is a quarter quicker ([numbers](RESEARCH.md#the-pace-of-the-app)).
- [x] **A better animation for furling and unfurling.** Even, tied to the real speed, without a jump at the end.
- [x] **Text in the compact look is easy to read.** It has its normal size there; the layout alone saves the space.
- [x] **Charts in the README that anybody can read.** Plain bars from zero with a number on each. No points and lines: "this type of graph isn't good".

Open:

- [ ] **The app is to get quicker still** (the owner on 29 December). Done: from a double click to the contents of an archive it takes 47 ms instead of 129 ([how](RESEARCH.md#the-pace-of-the-app)), and "Furl here" begins at once. Still to be looked at: archives with a million files, what the window costs a running job, and what the app needs while it does nothing. From the audit of 29 December: sorting with as many threads as the process may use
  (four instead of sixteen on four processors: a search in 30,000 files took 1.0 ms instead of 2.2), the first rows of a very large folder in the very first picture, and less to copy when an archive changes.
- [ ] **README and benchmark pages that people like to read** (the owner on 29 December): short, in plain words, with graphs that are easy to read. The tables on the `BENCHMARKS` pages are fine, but the graphs come first. [How it works](HOW-IT-WORKS.md) has the right tone. For 1.6, whose numbers are new anyway.
- [ ] **What nobody has tried yet on the [dream sheet](DREAM-SHEET.md)** (the owner on 29 December), on `experimental`, whose sheet is further along. First what changes the format, as version 5 is not out yet: textures of games, fields that tell each other, letters inside of something packed. Each one is either taken over or left out with its numbers.
- [x] [#13 — Simplified Chinese interface](https://github.com/rockenrooster/Furl/issues/13). In 1.5.7: a globe in the settings changes the language at once, otherwise it is that of Windows. All texts of the app and the messages of the engine are translated.
  Still open: somebody whose language it is has to read it, on a Chinese Windows. The entries in Explorer, the installer and `Furl.sfx` are English.
- [x] [#14 — Windows 11 context menu](https://github.com/rockenrooster/Furl/issues/14). In 1.5.7: installed copies have "Furl" in the menu that opens first, with the same commands as behind "Show more options", for any number of files and folders and for everybody who uses the PC.
  It takes no certificate, but a way that Microsoft calls one for trying things out, see [below](#decisions). Tried in virtual machines ([what and where](RESEARCH.md#the-right-click-menu-of-windows-11-29-december)); nobody has used it on a real PC yet.
- [ ] [#18 — Processors that have AVX but no AVX2](https://github.com/rockenrooster/Furl/issues/18): Intel's Sandy Bridge and Ivy Bridge, AMD's Bulldozer. The owner decided on 29 December: Furl runs there as well, **with the same download,
  and falls back by itself.** It comes with 1.6, on the layer `base/simd` of `experimental`: the program looks at the processor first, as it does now, and instead of giving up loads a second build of itself as a library, in the same process. It comes from the pull requests #15 and #16, whose author has such a processor and offers to run the tests there before the release. #16 stays open until then.
- [x] [#19 — Windows 10 cannot make 7z and TAR.XZ, and TAR archives only with Latin names](https://github.com/rockenrooster/Furl/issues/19). The library of Windows 10 packs nothing but GZIP and refuses names beyond Latin-1, which nobody here had noticed. Now `7z.dll` packs 7z, TAR.XZ and TAR.BZ2 there, and Furl writes the headers of
  TAR archives itself, everywhere and byte for byte as before. TAR.ZST still takes Windows 11. Pull request #17 wanted to bring a newer libarchive along: 1.8 MB, and six projects whose security fixes somebody would have to follow.

Proposed by Claude on 29 December, after the owner had asked for ideas that fit. Whatever the owner does not want is struck out:

- [x] **"Furl here" begins at once.** It waited 0.4 seconds for more files, and a second if there were several, because Explorer starts Furl once for each of them. But Explorer says how many are selected if it is asked.
- [x] **The PC stays awake while Furl works.** A long backup stopped when nobody touched the PC, and went on when somebody woke it up.
- [ ] **Damage can be repaired.** Whoever wants it adds some percent to an archive, from which Furl makes damaged places good again. If the format has to know of it, it comes with version 5. A design is being made on `experimental`.
- [ ] **To go back to an earlier version** of a folder only writes the files that are different now, instead of all of them.
- [ ] **What has changed between two versions:** which files are new, others or gone, in the app and with `furl v`.

## Version 5 of the format

Done on `experimental`, with what `dev` has. [Against 1.5.6](RESEARCH.md#the-branch-against-156-29-december) archives are up to 8 % smaller, it is about as quick, and takes up to a half less memory. What it brings:

- better models for LZ, and tables of numbers column by column, at all levels;
- programs for ARM64 5 to 6 % smaller, at all levels;
- pictures in GIF files and what stands as letters (base64) are opened, from `-2` on; pictures in PNG files lose the filters of their lines at `-3`;
- a level of its own, [Ultra](RESEARCH.md#a-level-of-its-own-27-december) (`-4`), as an experiment: text foretold by many contexts, programs bit by bit, another coder behind the sort;
- encryption (#9): blocks say what they are and where they belong in three numbers, and the header is authenticated along with the index and the pages. Neither was a hole;
- copies of the header in archives that keep versions;
- `furl m ... --disk`: an image of a whole disk, from which a PC starts ([how](RESEARCH.md#a-disk-that-a-pc-starts-from-27-december));
- a program for Linux on ARM64, from the same source.

**Open before a release:**

- [x] **Ultra is released with it,** as an opt-in, see [Decisions](#decisions).
- [ ] **Compiled programs take longer than with 1.5.6,** for hardly any gain: `bigfolder` +15, +10 and +35 % to pack at `-1`, `-2` and `-3`, see [the numbers](RESEARCH.md#the-branch-against-156-29-december). The new methods have to be given up earlier there.
- [ ] **Published numbers** for all levels, `bigfolder` included, in the README, `BENCHMARKS.md` and `HOW-IT-WORKS.md`. Those there are of 1.5.6.
- [ ] **The package for ARM64** is not part of `release.ps1`; whether it is to be is up to the owner. Nothing has ever run on several cores of such a processor, and the tests have not run on one.
- [ ] **New pictures of the app** for the README.
- [ ] **After the release:** examples of version 5 for `tests/released`, made with the released program.

What could still make archives smaller stands in the [dream sheet](DREAM-SHEET.md) under "Still open".

## Evidence for people who doubt

Many people who read about Furl do not believe the numbers: they suspect that it was made to fit the data of its benchmarks. The owner passed on a review of these comments on 28 December 2026. What it asks for, in its order, and how far that is:

- [x] **Data that Furl was not made with.** 339 folders with one kind of files each, collected after the methods had been released; [the README](../README.md#how-it-compares) and [BENCHMARKS.md](BENCHMARKS.md) show all of them, also where Furl loses.
- [x] **Data that others have chosen,** picked after a release: 14 public sets with sources and checksums, [all results](BENCHMARKS-PUBLIC.md) with 1.5.6. Balanced is 6 % smaller than 7-Zip at its strongest on average, but larger for 6 of the 14; Maximum is smaller for 13.
  What that shows for the next methods: programs with many libraries (VLC) and source code in one file.
- [x] **Not only size:** size, time to pack and time to unpack stand side by side, and the memory that it takes in the tables.
- [x] **More programs to compare with:** xz, Brotli, LZ4, BZip2, PPMd and ZPAQ, all in the same run.
- [ ] **Everybody can repeat it:** `python bench/public.py measure FOLDER` fetches, checks, measures and compares. It has to run once on a PC that has nothing of this.
- [x] **Processor time,** not only time and memory: on that page now, and [one thread and four](BENCHMARKS.md#one-thread-and-four). With little memory: [what Furl needs at least](HOW-IT-WORKS.md#where-is-the-catch), found on 29 December by giving it less and less. Energy is still open, processor time comes closest to it.
- [ ] **What each part of Furl brings:** the same data with one part switched off at a time (repeats, methods for text, programs, sound and photographs, packed files).
- [ ] **From 1 KB to 100 GB, and up to a million files.** `bench/scale.py` is there and comes after that run.
- [x] **A page about safety:** [SAFETY.md](SAFETY.md) says what a hostile archive can try, what stops it, what has been tested, and what Furl does not do.
- [ ] **Results of others,** with their names and conditions, good and bad ones.

## Known gaps

What tests and reviews have shown, and what is not closed yet:

- **On Linux, a folder that becomes a link** while Furl extracts into it. That takes somebody who may write to these folders at just that time. Closing it takes `openat2`, `renameat2` and `fchmod` with open folders for every file (Linux 5.6 and later), a task of its own. On Windows the same goes for a
  link that is changed after the last question and before its files are read.
- **Disks that cannot replace a file while it is open:** another PC or another program could come in between at that moment. Copies of Furl on the same PC wait for their turn. `tools/disks.py` tries such disks. It has been run on NTFS, FAT32, exFAT, a pool of DrivePool and the folders of WSL, but not on the drive of another PC.
- **On Linux disks that know neither `RENAME_NOREPLACE` nor hard links,** another program can come in between the last look and the renaming, and its file is replaced. Copies of Furl on the same PC wait for their turn.
- **On Linux, containers with a network of their own** do not see the claims of others (`io/linux/claim.rs`). Between them only the lock counts, which takes the right to write to the archive.
- **Extracting:** a moment is left between the last look at a file that may be replaced and the replacement.
- **Two inputs of the same name,** one out of reach while files of that name in the other one change again and again: so that there is not one more every time, no more than twice as many old copies stay in the newest version as there are inputs. If the other input goes away later, its last copy may only be in an
  earlier version (`many_changes_beside_one_that_is_away`). None of these is deleted by `--keep` as long as that lasts, so a file that is always locked can keep all of them.
- **Two inputs of the same name, and only one of them has a certain file.** If that one goes, or is out of reach, and at the same time the other input gets a file with the same name, size and date but other contents, the new version takes it for the one that it knows. The same goes for any file that somebody replaces by such a one; `--read-all` reads them all.
- **Backups that 1.5.6 or an older version has mixed up do not heal by themselves.** Up to 1.5.6 a file could get the contents of another one with the same name, size and date from another input (see 1.5.7 in the changelog). Name, size and date still fit, so later versions keep that until somebody uses `--read-all`. Nothing in version 4 of the format says which program has made a
  version. But the first snapshot that takes an archive to version 5 is a moment that comes once: there Furl can read all files whose names several inputs have, whatever their size and date say. That takes no new field, costs reading them once, and only for such backups. To compare with what earlier versions have under these names would find less: once `--keep` has
  deleted those versions, nothing tells any more.
- **A second version whose page is lost** looks like an archive that never had one: if that page is full of zeros, Furl says that everything is in order, and gives the number 2 once more. When the power goes off before the page of the second version is written, the file looks the same, so nobody can tell from it which of the two has happened. What can be told is that the file goes on behind what
  the first page knows of, and then Furl has to say what it says in all other cases: that a newer state cannot be read, for one of these two reasons. With version 5 it can be certain: a new archive gets a second page with the count 0 and a right checksum, instead of zeros. Then zeros are damage, and a page with the count 0 is a second version that never came to its end.
- **What it costs to ask every file for its size and date** when another version is made is only known for a RAM disk: about 20 ms more for 20,000 unchanged files, which took 70 before, and 100 if each of them has a folder of its own, because every folder is opened for that. Not measured on a cold disk, a network drive or a pool.
- **Sectors that a disk cannot read.** From an archive with damaged bytes Furl gets all that is left. If the disk refuses to read a place, Furl ends there, for all kinds of archives: it cannot tell a bad sector from a drive that has gone.

- **The menu of Windows 11** has been tried in virtual machines only. Furl knows its package by the name; that it comes from Furl's own folder is all that is checked.
- **Two tests with a graphics card** fail on the test machine with Windows 10, with 1.5.6 as well (`with_a_graphics_card`, `a_card_with_work_left`). Why is not known; that machine has no real card.

## Research list

- **[CompressionAlgo](https://github.com/Dizzident/CompressionAlgo)** (found by the owner on 25 December 2026) led to Furl's own [text mixer](RESEARCH.md#mixing-contexts-for-text), [programs bit by bit](RESEARCH.md#programs-and-records-bit-by-bit) and [columns](RESEARCH.md#tables-of-numbers). Over 162 kinds of files Ultra is
  4.9 % larger on average and 0.6 % smaller in total ([numbers](RESEARCH.md#what-others-do-better-27-december)). Ideas may be taken from there, but no code and no tables: the project has no licence.
- **Parquet and genomes** are the kinds of the last collection for which `-2` is still larger than 7-Zip ([numbers](RESEARCH.md#eleven-more-kinds-of-files-28-december)).

## Decisions

- **The menu of Windows 11 comes with a package that nobody has signed** (the owner on 29 December). Windows takes that from an administrator, although Microsoft [means it](https://learn.microsoft.com/windows/msix/package/unsigned-package) for trying things out. If a later Windows refuses it, the entry is only in the old menu, as in 1.5.6, and nothing
  else is lost. Without it fewer and fewer people would find Furl there at all: since October 2026 updates of Windows take "Show more options" away, step by step. With a signature only its publisher would change: SignPath Foundation signs open source for nothing, if they take so young a project and builds come from GitHub; Certum takes from 69 euros a year.
- **New archives are always of the latest version** of the format, up to version 5. From version 6 on only those that have something new in them get it, and all others 5, so that Furl 1.6 opens them (29 December). Every group says of which *vintage* the codecs were that made it (`Vintage` in `index.rs`): an update keeps old groups as they are, so both kinds stand next to each other in one archive.
- **Self-extracting archives of older versions** get the program of this version when they are changed. The old one in front could not read what they become.
- **Linux: the command line tool and the engine first.** The app is made of Direct2D, DirectComposition and Explorer, none of which is there.
- **Where the time of `-2` goes into files that are packed already.** Finding out what a packer did and doing it again takes 80 ns for every byte of content, on
  one thread, and saves about a fifth of the packed bytes. So `-2` opens the streams with the least content for a packed byte first, up to 16 MB and an eighth of the files'
  size, and none with more than 64 times as much. `-3` opens everything as before.
- **Large folders at `-2`** were packed twice as fast as with zstd and got 36 % larger than with 7-Zip. That lead is spent now: they go the thorough way with settings that
  save time, 17 % smaller than with 7-Zip and still quicker than zstd in both directions.
- **`py.tar` stays as it is.** Everything that makes it smaller costs two to three times the processor time, and there is none left: zstd needs 0.15 s for it. `RESEARCH.md` says what it would take.
- **Text is mixed at Ultra alone** (`-4`), and at `-3` it goes through LZ or the block sort: whoever unpacks has to do all that the packer has done, which takes a small PC several times as long as with 7-Zip. At `-4` text goes there if that saves 3 to 5 %, the more text there is the more.
- **Ultra comes with 1.6, as an opt-in the way it is now** (the owner on 29 December): a switch in the settings brings it into the app, on the command line it is `-4`, and it is never the default. People are told that it takes longer to extract as well. `OFFERS_ULTRA` in `api.rs` can still leave it out.
- **`photos2` may be 0.053 % larger at `-2`** than with 1.5.6, although 0.05 % was the limit (29 December): the setting that is to blame is right for all sets for choosing.
- **Forgetting versions stops at a damaged list of files** (29 December). Before, versions were deleted and the group that the list is wrong about silently stayed as it was.
- **No speed limit** (the owner on 26 December): it is not in scope for this project. The pause and the background mode are what came of [issue 11](https://github.com/rockenrooster/Furl/issues/11).
- **Images of drives** stay experimental: no more work or tests go into them before somebody uses them (the owner on 25 December).

## What is not taken from outside, and why

Pull requests #1 to #8, #10 and #12 and issue #9 were checked point by point, by reading and by trying. What was right has been corrected; nothing of their code was taken or run. What was not:

- **#10 as a whole:** it leaves out every file with a reparse point. Links are only one kind of those: on a volume with deduplication nearly all files would be missing. Links as links, as on Linux, would be another thing.
- **#4:** links in the folder that things go to are the owner's own, and cloud folders have the same mark. Equal names in the index may come from Furl 1.1, which could not write some names as they were. Payloads that overlap are refused already, a drive can be packed from its root, and the search among the entries goes by the order that they have.
- **#5:** `7z.dll` beside the program comes first, because that is the one it was tested with.
- **#6:** no more than 1,024 sections or 4,096 empty blocks: object files and valid GZIP files have more. Checks in the innermost loops cost time and change nothing. Searching the same code again and again does not happen, and a picture that is too wide is packed in another way. Prices that overflow: no difference on 36 sets.
  Functions by binary search and relocations in portions save memory for odd files only.
- **#2:** 200 lines for what takes 60. Checking the installer's path would stop updates for profiles that lie on a network path.
- **#7:** `--below` stays in the released program, `installer/test.ps1` needs it.
- **#8:** settings that cannot be read would never be saved again. The loop that is said never to end does end.
- **#3:** what is said about a disk that fails is right, but costs nothing except memory.

## For the owner

- **For how many cores does the goal of `-2` count?** "No slower than zstd at its default" was measured with 16 cores, and holds there on eight of the nine sets. The published numbers come from a PC with 12 cores since 28 December 2026. There `-2` unpacks quicker than zstd nearly everywhere, but takes 5 to 40 %
  longer to pack on six of the nine, and with 8 cores longer on eight of them ([numbers](BENCHMARKS.md#the-number-of-cores)). zstd uses four threads by default, Furl all of them, so this is no loss of version 1.5.6. To reach it with 8 cores would cost size, or need quicker code for the same size.
- **Is Furl to refuse old versions of 7-Zip's library?** `furl.exe` by itself, without the `7z.dll` that comes with it, takes the one of an installed 7-Zip. That of 22.01 crashes with some damaged ZIP files (PPMd), and Furl with it. The one that comes with Furl says that the file is damaged.
- **A signature for the programs** would make Furl quicker for many small files. The virus scanner of Windows looks longer at files from programs that nobody has signed: 0.6 ms for each file from Furl and 0.63 from 7-Zip, 0.38 from Python and
  0.41 from Windows' own `tar.exe`, which are signed (4,498 files, one after the other). After the first thousand files it gets worse: 11,476 files take 9.2 s with the scanner and 2.7 without. That takes a certificate, which costs money every year.

## Left out so far

- **Images of drives:** never tried on a physical drive or on one of many hundred gigabytes; nothing writes an image back to a drive, which would be the owner's decision, as it can destroy one; partitions with FAT, exFAT or ReFS are taken as a whole, with their free space; the drive is read as a whole every time; shadow copies that are on it already come along; the image of an unlocked BitLocker drive is only
  protected with `-p`; they are not in the app, and a single file only comes out after the whole disk has been extracted. On Linux only files with the contents of a disk work.
- **Versions:** `-2` does not look whether the contents of packed files are known already before it decides what to open. Self-extracting archives cannot keep versions.
- **Linux:** the app; making self-extracting archives without `Furl.sfx` from the package for Windows; owners, access lists, extended attributes and hard links; the graphics card (WSL has none to try it with); Alpine, and packages for
  distributions. In WSL packing takes 1.5 to 1.9 times as long as on Windows, zstd as well; nobody has looked closer.
