# Roadmap

Where Furl is going, what's being worked on, and what has been decided. For what's new in each version, see the [changelog](../CHANGELOG.md). Ideas for smaller archives are on the [dream sheet](DREAM-SHEET.md), and results of past trials in [RESEARCH.md](RESEARCH.md).

| Level | Goal |
|---|---|
| **Balanced** `-2`, the default | Smaller archives than 7-Zip Ultra, and no slower than zstd at its default. This is the main goal, and every decision is measured against it. |
| **Fast** `-1` | Smaller archives than zstd at its default, and faster in both directions. |
| **Maximum** `-3` | Much smaller archives than 7-Zip Ultra, still many times as fast. |
| **Ultra** `-4` | The smallest archives, even when compressing and extracting take longer. Ultra stays opt-in. |

**How we work:** every kind of data counts, not the total. What we choose with some data, we confirm with other data. What doesn't help is left out, and its numbers are written down. Every archive made by a released version will open forever.

## Now

**1.6 is out** since 29 December 2026: version 5 of the format, Ultra, smaller archives at all levels.

**1.7 is being made.** Smaller archives for as many kinds of data as possible, on more old PCs, and safer on faulty disks and memory. The format stays version 5.

**Clear wording everywhere,** for 1.7 (the owner on 29 December, after a readability audit of 1.6.1):

- [x] Warnings say what will be overwritten or deleted, before it happens
- [x] The question about links names what would be added
- [x] After a problem, Furl says what was saved, what wasn't and what to do next
- [x] Clearer texts in the app, the engine's messages, the command line and the installer. What already read well stayed, and so did "furl" and "unfurl"
- [x] New README and user guide, in the order of what people want to do
- [x] Headings and terms that people search for in the other documents and graphs
- [ ] A full editing pass of [How Furl works](HOW-IT-WORKS.md), [the format](FORMAT.md) and [the development guide](DEVELOPMENT.md)
- [ ] Somebody who speaks Chinese checks the changed texts ([#13](https://github.com/rockenrooster/Furl/issues/13))

## Next

**Smaller archives, for all kinds of files.** First where 7-Zip or zstd is better today; the [dream sheet](DREAM-SHEET.md#what-comes-next) has the list.

For 1.7 wide goes before deep (the owner on 29 December): what helps many kinds of data a little comes before what helps one of them a lot, unless that is cheap. What counts is the mean over all kinds, and how many of them 7-Zip still makes smaller.

- [x] **A better search for a few megabytes of anything at Balanced** (the owner on 29 December). With up to 8 MB, 229 kinds of files are now 8.2% smaller than with 7-Zip Ultra on average, before it was 5.2%. 42 are still larger, before it was 75. A few kinds got larger than before: 9 of the 229 by up to 1.7%, and 16 of 217 others by up to 6%. What comes next is in the [research record](RESEARCH.md)
- [ ] **Maximum is never larger than Balanced.** 3 of 229 kinds still are by more than 0.5%, the worst by 1.8%. The 217 others haven't been counted. Programs that contain the head of a sound file are fixed
- [x] 56 more kinds of test data, with their own part of the [benchmarks page](BENCHMARKS-KINDS.md)
- [ ] WAV files at Maximum and Ultra take up to twice as long to compress as in 1.6, and archives are no smaller for it. Furl now checks more carefully whether something is really sound, and a proper WAV file doesn't need that
- [ ] Programs at Balanced: blocks that copy from each other, if that takes no longer than now
- [ ] Find contents that are already in the archive when files are added later, also inside a ZIP. Within one go that works well: a ZIP of 1.2 MB of XML files next to the files themselves costs 7 KB. Saved as the next version it costs 35 KB, and added to an archive without versions 81 KB
- [x] Large texts at Balanced (the owner on 29 December): enwik8 was 5% larger than with 7-Zip Ultra, now it's 1.5% smaller
- [ ] Source code in one TAR file, and large texts at Ultra: larger blocks to sort, and what bsc-m03 does better behind the sort (the owner on 29 December)

**After that, version 6 of the format**

- [ ] **Recipes** (the owner on 29 December). An archive says itself, for each block, with which simple steps its data has been taken apart: records into columns, numbers into bytes, differences to the neighbour, to the row above or to the picture before, some fifteen in all. Furl looks for the best recipe by itself. One mechanism for many kinds, and later versions can learn new ones without a new format. First a trial with some twenty kinds, [what it has to show](DREAM-SHEET.md#recipes)
- [ ] Photographs at Balanced, textures of games, tables with prices

**The app**

- [x] Quicker still: an archive with a million files opens in 0.4 instead of 1.6 to 2 seconds, and a very large folder shows its first rows at once. What the window costs a running job is nearly all Windows' own work, so there is nothing to gain
- [x] Go back to an earlier version of a folder by writing only the files that are different
- [x] See what has changed between two versions
- [x] Test a new archive right after packing, for those who want to be sure
- [ ] From the audit of 30 December:
  - "Changes": click a count (new, changed, moved, deleted) to filter the list, return to the same versions afterwards, cancel a long comparison, show full paths
  - "Recent": shorten long names in the middle, so that names ending in a date stay different
  - Say "Unfurl all" or "Unfurl 3" on the button, depending on the selection
  - Extract over identical files while reading them only once, not twice
  - Start tests and "Unfurl here" of very large archives without preparing a list that nobody sees

**Everywhere**

- [ ] [#18](https://github.com/rockenrooster/Furl/issues/18): processors without AVX2, with the same download, for the release after 1.7.0. That goes back to 2009, and many cheap laptops of today have none either. Furl looks at the processor and loads a second build of itself; archives are the same, and most things take 10 to 20% longer there. Most of it is built. Before it is released, somebody has to try it on such a PC
- [x] 7z archives that were made with additional codecs for 7-Zip (the owner on 29 December): with Zstandard they open since 1.6, and a method that Furl does not know is no longer called damage. Brotli, LZ4, LZ5, Lizard, Density and ZPAQ are not known yet
- [x] Tell faulty memory from a damaged archive: a file that comes out wrong is unpacked once more, and if it is right then, Furl says that the memory of the PC may be faulty
- [x] Archives on a failing disk: everything that can still be read comes out
- [ ] Incomplete archives, such as interrupted downloads. Cut-off `.tar.gz` files give all their complete files since 1.7. Still open:
  - Say that the end is missing, and to download or copy the archive again
  - Half a `log.txt.gz`: keep the part that can still be read, under a name that says so. Furl leaves nothing today, 7-Zip keeps it
  - Say when more files follow after the end of a TAR archive. Today Furl stops there without a word
  - In version 6 of the format: get files out of a `.furl` archive without its end. Today the list of files is only there
- [ ] Check whether damaged CAB, LZH and other archives that only Windows' library can read also lose intact files behind the damage. For ZIP and 7z archives with a password that's fixed in 1.7
- [ ] An archive with versions has a list of fingerprints that helps Furl find what it has already saved. If that list is wrong, for example because of faulty memory, Furl refuses to add another version. It could save one without the list
- [ ] Repair damaged archives: some percent more in an archive, from which Furl makes damaged places good again
- [ ] **Full support for ZPAQ archives** (the owner on 29 December), including those made with [zpaqfranz](https://github.com/fcorbelli/zpaqfranz):
  1. Open, list, extract and test `.zpaq` files, with every version in them, multi-part and encrypted archives.
  2. Create them and add new versions, so that zpaq and zpaqfranz can read the result.
  3. Convert a `.zpaq` archive with all its versions to `.furl`.

  ZPAQ archives contain the code that unpacks them. Furl has to run that safely, with limits on memory and time, so this gets its own decoder in Rust and its own fuzzer tests. zpaqfranz is under the MIT License, so its code can serve as the reference.
- [x] An own decoder for `.lz4`, so that no other library is needed for it
- [ ] [#13](https://github.com/rockenrooster/Furl/issues/13): somebody who speaks Chinese reads the translation

**Numbers that people believe.** Done: data that Furl was not made with, 14 public collections, 13 programs, memory, processor time, few cores.

- [x] Graphs in the same design for all tables of the three benchmark pages (the owner on 29 December)
- [ ] What each part of Furl brings, switched off one at a time
- [ ] From 1 KB to 100 GB, and a million files (`bench/scale.py`)
- [ ] Repeat the public benchmark on a PC that has nothing of ours
- [ ] Results of others, good and bad ones

## Known limitations

**Backups with several folders of the same name**

- If one of them is away while files of the same name change again and again in the other one, at most twice as many old copies stay in the newest version as there are folders. The others are in earlier versions, which `--keep` leaves alone as long as that lasts.
- Furl can still take one file for another with the same name, size and date in a few cases: you give a different folder with the same name, or rename another folder to that name, and something in it was added or removed since the last version; you give several folders with the same name and exchange one that isn't the first, or any of them while another one is away; or you give single files instead of folders. With `--keep`, the right copy can then be deleted along with the older versions. This only concerns files that are older than the last version. `--read-all` reads every file again. Version 6 of the format could note which folder each file came from.
- On FAT, exFAT and network drives, Furl can miss a change if size and date stay the same. `--read-all` finds it.

**Other programs that change something at just the wrong moment**

- On Linux, a folder that becomes a link while Furl extracts into it. On Windows, a link that is changed between the question about links and the reading.
- Between the last look at a file that is to be replaced and the replacement.
- On disks that cannot replace an open file, and on Linux disks without `RENAME_NOREPLACE` and hard links. Copies of Furl on the same PC wait for their turn, but not those in Linux containers with a network of their own.

**Not there yet**

- Linux: the app, owners and access lists, extended attributes, hard links, the graphics card, packages for distributions.
- Drive images: writing one back to a drive, FAT, exFAT and ReFS without their free space, and a single file out of the image of a whole disk. Nobody has tried them on a real drive of many hundred gigabytes.
- Self-extracting archives cannot keep versions.

**Not tried, or not known**

- Failing disks have only been tested with simulated read errors, not with a real one.
- How long it takes to ask many files for size and date on a cold disk or a network drive.
- The entry in the Windows 11 menu on many different PCs.
- Two tests with a graphics card fail on a virtual Windows 10 without a real card.

## Decisions

**The format**

- New archives have the newest version that they need: 5 now, and 6 only if something is in them that needs it. Older versions of Furl say that they are too old.
- Changing an archive keeps what is packed already as it is.

**The levels**

- Ultra is an option that is off: a switch in the settings, `-4` on the command line. It takes up to eight times as long to extract as Maximum, and people are told so.
- Text is foretold letter by letter at Ultra alone, because whoever unpacks has to do that work again.
- Balanced opens packed files only as far as it is quick; Maximum opens everything.

**The programs**

- The menu of Windows 11 comes with a package that nobody has signed. If a later Windows refuses it, the entry is still in the old menu.
- The library of Windows opens rare kinds of archives, `7z.dll` the rest. No further library: somebody would have to follow its security fixes.
- Linux has the command line tool. The app is made of parts of Windows.
- Drive images are an experiment and stay as they are for now.

**Working together**

- `main` is what has been released, `dev` the next release, `experimental` what is not ready.
- A pull request that we solve in our own way stays open until its issue is fixed.
- No code from projects without a licence that allows it, such as [CompressionAlgo](https://github.com/Dizzident/CompressionAlgo), whose ideas have led to Ultra.

## Open decisions

- For how many cores is the goal meant? Balanced packs as quickly as zstd with 16 cores, but takes longer for most data with 12 or fewer ([numbers](BENCHMARKS.md)). More speed would cost size.
- `furl.exe` alone, without the `7z.dll` that comes with it, takes the one of an installed 7-Zip. Version 22.01 crashes with some damaged ZIP files, and Furl with it. Is Furl to refuse old ones?
- A signature for the programs, so that Windows does not warn: SignPath signs open source for nothing if they accept the project, Certum takes from 69 euros a year.
