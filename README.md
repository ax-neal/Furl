# Furl

An archiver for Windows: a file format (`.furl`), an engine in Rust, a command line tool and an app. The command line tool runs on Linux as well.
ZIP, 7z, TAR, RAR and many other archives can be opened, too, and the first three made.

**[Download Furl](https://github.com/rockenrooster/Furl/releases/latest)**: `Furl-Setup.exe` installs it for everybody who uses the
PC, which takes administrator rights, and it can update itself afterwards. The ZIP file has the same programs for use without installing. For Linux there is
`furl-<version>-linux-x64.tar.gz`: unpack it and start `./furl`.

![An archive in Furl](docs/images/archive.png)

## How it compares

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/overview-dark.svg">
  <img alt="What becomes of 1 GB, on average: Furl Balanced 221 MB in 3.36 s, zstd 326 MB in 2.36 s, 7-Zip Ultra 235 MB in 145 s" src="docs/images/overview-light.svg">
</picture>

14 public collections, 3.7 GB in 17,179 files: text, source code, documents, programs, pictures, sound, tables, logs and more. They were chosen by kind, after Furl's methods had been released and before anything was measured, and none was taken out afterwards.
With the published Furl 1.5.6, 7-Zip 26.06 and zstd 1.6.0 on a PC with 12 cores.

- **Balanced** (default) makes archives 6 % smaller than 7-Zip at its strongest, packs 43 times as quick and unpacks nearly 5 times as quick. zstd at its default packs in 70 % of the time, but its archives are 48 % larger.
- **Maximum** makes them 15 % smaller than 7-Zip at its strongest and packs 15 times as quick. For archives that are kept or sent.
- **Fast** packs in 60 % of the time that zstd takes and unpacks in half of it, for archives that are 21 % smaller.

**These are averages. What you get depends on your files.** Against 7-Zip at its strongest, Balanced was smaller for 8 of the 14 and larger for 6: by 18 % for the programs of VLC, 13 % for the source code of Linux, 5 % for text from Wikipedia. Maximum was smaller for 13.
[All results](docs/BENCHMARKS-PUBLIC.md), good and bad, stand beside those of LZ4, xz, Brotli, BZip2, PPMd and ZPAQ, and that page says how you can measure it yourself.

### Was Furl made to fit its benchmarks?

Whoever chooses methods with some data does well on that data. So this table keeps apart what Furl's methods were chosen with, and seven more sets of our own that they were not chosen with (4.6 GB in 24,516 files). Below zero Furl is smaller; below 1 it is quicker.

<!-- evidence: sets -->
| | Balanced: size against 7-Zip Ultra | Maximum: size against 7-Zip Ultra | Balanced: time to pack, zstd = 1 | Balanced: time to unpack, zstd = 1 |
|---|---:|---:|---:|---:|
| **Not chosen with these, mean** | **−4.8 %** | **−16.2 %** | **1.03** | **0.51** |
| Go's source code | +0.2 % | −0.5 % | 0.61 | 0.53 |
| Other packages | −0.6 % | −39.5 % | 1.00 | 0.48 |
| Other photographs | −0.3 % | −20.7 % | 0.68 | 0.55 |
| Sounds of games and programs (WAV) | −25.1 % | −25.5 % | 0.94 | 0.63 |
| Another compiled project | +2.1 % | −0.3 % | 1.49 | 0.57 |
| 173 kinds of files, in one folder | −2.4 % | −9.3 % | 1.26 | 0.41 |
| 166 kinds of files, in one folder | −4.1 % | −9.5 % | 1.67 | 0.43 |
| The 339 folders of the last two, one by one, mean | −2.1 % | −6.4 % | | |
| **Chosen with these, mean** | **−7.8 %** | **−25.3 %** | **1.09** | **0.60** |
| Python's source code | −9.5 % | −12.4 % | 1.19 | 0.46 |
| Silesia, one large file | −1.3 % | −13.0 % | 1.04 | 0.84 |
| Packages (.NET, Java, Rust) | −3.7 % | −51.8 % | 1.32 | 0.62 |
| Windows programs | −3.4 % | −14.7 % | 1.04 | 0.98 |
| Sounds and photographs | −10.7 % | −31.2 % | 0.76 | 0.60 |
| A Rust project, compiled | −17.2 % | −19.4 % | 1.34 | 0.33 |
<!-- end -->

**Furl does better with the data that its methods were chosen with than with other data of the same kind.** On that alone it would look clearly smaller than 7-Zip at its strongest. With source code and compiled projects that it was not chosen with both levels are only about as small, and Balanced is that for packages and
photographs, too. Maximum stays far ahead for packages, photographs and sound. What holds everywhere is the time: in every single set Balanced packs at least 19 times as quick as 7-Zip at its strongest.

The last two sets are 339 folders with 175 kinds of files. They were collected **after** the methods had been released, so nobody could have made Furl for them. This is how many of them come out how much smaller or larger, each folder by itself:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/unseen-dark.svg">
  <img alt="Against 7-Zip Ultra, Furl Balanced makes 78 of 339 folders more than 5 % smaller, 198 about as large, and 63 more than 5 % larger; Furl Maximum 96, 229 and 14" src="docs/images/unseen-light.svg">
</picture>

**So what can you expect?** Archives about as small as those of 7-Zip at its strongest, in a small part of the time. Much smaller ones with Maximum if there are photographs, sound, programs or files that are packed already in what you pack. And little gain in size from text alone.

### Where Furl does worse

- **Some kinds of files.** Balanced makes uncompressed video up to 70 % larger than 7-Zip does, programs for ARM and RISC-V up to 45 %, WebAssembly, LLVM bitcode and compiled translations 18 to 44 %, a player with all of its libraries (VLC) 18 %. With Maximum nearly all of these come close to 7-Zip or get smaller; the worst case is old Word documents, 24 % larger. [The whole list](docs/BENCHMARKS-KINDS.md) begins with the worst.
- **Source code in one `tar` file** comes out 10 to 13 % larger with Balanced than with 7-Zip at its strongest. The same files as a folder come out smaller.
- **Memory.** Balanced took 620 MB to pack and 430 MB to unpack on average, and up to 3 GB for a folder of 5.9 GB; Maximum up to 3.8 GB. zstd takes 100 MB, and 7-Zip at its strongest took up to 16 GB.
- **Few cores.** Furl is quick because it uses all there are. With 8 cores instead of 12 zstd packs quicker than Balanced nearly everywhere, and with a single one Balanced takes 4 to 10 times as long as zstd ([numbers](docs/BENCHMARKS.md#the-number-of-cores)). It still packs 8 to 37 times as quick as 7-Zip at its strongest then.
- **A damaged archive.** Files share what they have in common, and are packed together. So one bad place can cost several files, where a ZIP file loses only one. Furl extracts all others and names what is lost.
- **A young format.** Version 1.0 is from December 2026, and only Furl opens `.furl`. Keep the originals of what you cannot lose.

### What is built in

No dictionary, no list of words, and nothing out of the test files. One table was trained beforehand: 106 KB of typical statistics of compiled programs, with which Furl begins when it packs code for Intel and AMD processors. Which programs these were was not written down, so some may be in the benchmark of Windows programs.
On programs that were collected later it holds: those for 64 bits get 9 to 17 % smaller with Maximum than with 7-Zip at its strongest. `7z.dll` in the package is the library of 7-Zip for RAR and other archives; `.furl` files do not need it.

[BENCHMARKS.md](docs/BENCHMARKS.md) has every number, the conditions and how to measure it yourself. [HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md#is-anything-lost) says what makes sure that everything comes back as it was. What is still missing, such as results of
others, is [on the roadmap](docs/ROADMAP.md#evidence-for-people-who-doubt). Found a case where Furl does badly? [Tell us](https://github.com/rockenrooster/Furl/issues), such cases help most.

## How it works

Furl looks at the data before it packs it. What repeats anywhere in the archive is stored once. Text, programs, sound and photographs each have a method of their own. Files that are
packed already are opened, packed better, and later made again bit for bit. All cores of the processor work at the same time. Nothing is left out to save room; the price is memory, of
which Furl needs much more than zstd.

**[How Furl works](docs/HOW-IT-WORKS.md)** explains the engine step by step, in plain words first and in more detail for those who want it. It also says
[whether anything is lost](docs/HOW-IT-WORKS.md#is-anything-lost), [where the catch is](docs/HOW-IT-WORKS.md#where-is-the-catch), and
[how to check all of that yourself](docs/HOW-IT-WORKS.md#check-it-yourself).

## The app

| | | |
|---|---|---|
| ![Home](docs/images/home.png) | ![A new archive](docs/images/create.png) | ![Unfurling](docs/images/unfurling.png) |

`FurlApp.exe` opens, creates, updates, tests and extracts archives of all kinds. Drop files on it to furl them, or an archive
to unfurl it. Each archive is drawn as a roll whose stripes show what is inside. Light, dark and high contrast themes, a compact look
for those who want more on the screen, keyboard and screen reader support.

**While it works**, two meters show how much of the processor and of the memory Furl takes. `Pause` leaves the PC to you until you resume. `Background` goes on, but everything else on
the PC gets the processor and the disk first, so that nothing stutters. At the end you see what came of it: files, sizes, speed, and what it took.

**Right-click menu.** One entry, "Furl", opens to all commands. "Furl here" packs files and folders at once, and "Furl into an archive..." asks for
name and kind first. Archives of all kinds also have "Unfurl here" and "Unfurl to...". A job from there has a small window, which closes by itself a second after all
went well. On Windows 11 the entry is in the menu that opens first; only for a copy that nobody has installed it is under "Show more options". The newest updates of Windows put the entries of all apps under "App extensions": "Customize menu", the last line of the menu,
brings Furl up from there.

**Links.** A link in a folder can lead to something outside of it that you do not want to pass on. Before any of that gets into an archive, Furl shows you these links and what they lead
to, and asks.

| | |
|---|---|
| ![The small window of a job from the right-click menu](docs/images/small-window.png) | ![Furl asks whether to include what links lead to](docs/images/links.png) |

**Versions of a folder.** An archive can keep every state of a folder that you give it, like a backup does. Only what has changed since the last time is read and stored, so another version of
a folder with 4,500 files takes less than a second, and as much room as the changes. Any version can be looked at, tested and extracted, and forgotten again, which frees its space. If the PC goes
off in the middle of it, all earlier versions are still there.

<img alt="The versions that an archive keeps, with what each of them has added" src="docs/images/versions.png" width="640">

**Self-extracting archives.** Choose `.furl.exe` for a new one: it unpacks itself on any PC with Windows 10 or 11, for people who do not have Furl. They
choose where it goes in a small window, and you can suggest a file that is opened afterwards, a `setup.exe` for example. Windows usually hides `.exe`, so
they see "photos.furl" with Furl's icon. Furl opens and changes them like any other archive, and opens those of 7-Zip and WinRAR.

<img alt="A self-extracting archive asks where its files go" src="docs/images/self-extracting.png" width="460">

**Installing.** Furl goes into Program Files. The installer has a tick for the right-click menu, for opening `.furl` files with Furl, for offering
Furl under "Open with" for ZIP, 7z, RAR and other archives, and for the `furl` command in the command line (PATH). Untick what you do not want;
the first three are switches in Settings as well. Versions 1.0 and 1.1 were installed for one user, in AppData: such a copy moves over by
itself, and your settings stay in your profile.

**Updates.** At most once a day, when it starts, Furl asks GitHub for the number of the newest version. It sends nothing but its own, and Settings
can switch that off. If there is a newer one a small button appears. Nothing is downloaded before you press it, and nothing
is installed whose signature, size and checksum are not right. Then Windows asks for permission.

## The command line

```
furl a photos.furl D:\Photos          create an archive, or add to it
furl a photos.furl.exe D:\Photos      the same as a program that unpacks itself
furl x photos.furl -o D:\Restored     extract
furl l photos.furl                    list
furl t photos.furl                    test every checksum
furl d photos.furl "old/*"            delete from the archive
furl i photos.furl                    details

furl s work.furl D:\Work              keep another version of a folder: only what has changed is read and stored
furl v work.furl                      list the versions; -v 3 picks one for l, x, t and i
furl f work.furl 1-9                  forget versions and free their space
furl m backup.furl D:                 experimental: keep an image of a whole drive, as administrator; it is extracted as a virtual disk (.vhdx)
furl m system.furl C: --disk          the same with all of the disk that the drive lies on, and so with what a PC needs to start
```

With `furl s work.furl D:\Work --keep 5`, only the latest five versions are kept. If a folder that you name is missing, or something cannot be read that the archive already has, the new version
has it as it was the last time, and all earlier versions stay. The next complete snapshot with `--keep` trims the history again.

`-1`, `-2` (default) and `-3` choose between fast, balanced and maximum; `-4`, an experiment, makes texts smaller still but takes much longer, also to extract. `-p` sets a password, `furl` alone lists the rest.
A self-extracting archive can be told what to do as well: `photos.furl.exe -s -o D:\Restored` works without a window, `-y` without questions, `-?` lists all.
`--background` lets everything else on the PC go first, for a backup that runs on the side.
Before you pass on a folder: `furl a project.furl D:\Project --links-outside skip` leaves out links in there that lead to something outside of it, and names them.
The exit code is 0 if all went well, 1 if something failed or files had to be left out, 2 if the command makes no sense, and 130 after Ctrl+C.

## Other formats

The name of a new archive decides on its format; the app has a list to choose from.

| | open, extract, test | create, add, delete | passwords |
|---|---|---|---|
| Furl, also self-extracting (`.furl.exe`) | yes | yes | yes, the names are encrypted as well |
| self-extracting archives of 7-Zip and WinRAR | yes | | open |
| ZIP | yes | yes | yes (AES-256; older ones can be opened) |
| 7z | yes | yes | yes, the names are encrypted as well |
| TAR, TAR.GZ, TAR.BZ2, TAR.XZ, TAR.ZST | yes | yes; TAR.ZST not on Windows 10 | |
| RAR, ISO, CAB, LZH, WIM, XAR, CPIO, RPM, AR and DEB, ARJ, DMG, VHD, MSI, CHM, UDF, SquashFS, WARC | yes | | open |
| single files packed with gzip, bzip2, xz, zstd, compress; lzip and lzma, but not on Windows 10; lz4 on Linux | yes | | |

All of them are packed with all cores, which makes TAR.GZ, TAR.BZ2 and large ZIP files several times faster than with the usual
tools. ZIP and GZIP are read by Furl itself. For the rest it uses the library behind the `tar` command that is a part of Windows, and
[7-Zip's](https://www.7-zip.org) `7z.dll`, which comes with Furl. Without that file next to the program most archives still
open, but not encrypted 7z and RAR, archives in several RAR parts, and the rarer kinds. The library of Windows 10 can do less, so there `7z.dll` is
also needed for 7z, XZ, BZIP2 and ZSTD, and to make 7z, TAR.XZ and TAR.BZ2. Self-extracting archives need `Furl.sfx`, which has to lie
there as well.

RAR archives can only be made by WinRAR; its licence does not allow anyone else to do that. TAR, ISO, CPIO and AR archives have no
checksums for the contents of files, so nobody can tell if those are damaged. Furl says so when it tests them.

## What it does differently

This is the short version; [How Furl works](docs/HOW-IT-WORKS.md) explains all of it.

- **It opens what is packed already.** ZIP files, app packages, documents, PNG and GIF pictures, GZIP, and programs with such data in them hardly shrink with other archivers. The same goes for what is attached to e-mails, and for pictures within web pages.
  Furl takes the packed data apart, compresses the contents in its own way, and makes the very same bytes of them again when you unpack. Maximum does that wherever it can,
  Balanced where it is worth the time. If the contents lie beside such a file as well, it takes next to nothing. Maximum does the same with photographs (JPEG), which get a fifth
  smaller. Compressed sound, video, RAR and 7z stay as they are.
- **Many kinds of data, many methods.** In text, frequent words get short codes, and then the letters are put into an order that has
  equal ones side by side and can be undone. The same goes for tables, back to front. In programs, instructions and numbers are packed
  apart from each other. Pictures and sound without compression are foretold from their neighbours, and only the errors are stored.
  Everything else goes through a search for repeats. Samples decide, not file names.
- **Everything runs side by side.** Groups of 256 MB are read, searched for repeats and compressed by all cores at once, and
  written while the rest is still being compressed. Archives come out the same whatever the number of threads.
- **What repeats is stored once**, however far apart it is in the archive: whole files, other versions of them, or parts of a few hundred bytes.
- **Safe with hostile archives.** Every number from an archive is checked, every block has a checksum, names that Windows would
  misinterpret are refused or changed, nothing is ever written outside of the chosen folder, and the reader is fuzzed with
  archives whose checksums are valid.
- **Encryption** with AES-256-GCM, including the names; the key comes from PBKDF2-SHA-512.

## Requirements

Windows 10 or 11 on an x86-64 processor with AVX2 and BMI2 (Intel since 2013, AMD since 2015). A few [other formats](#other-formats) take Windows 11.

**Linux.** The command line tool runs on the same processors, and on ARM64 as well if you build it with `./build-linux.sh --arm64`, with glibc 2.17 or newer, which nearly every distribution has had since 2014, but not Alpine. `.furl` needs nothing else, and `.zip` can
be opened; to make `.zip`, and for other kinds, it uses `libarchive.so.13` and `7z.so` if the system has them. Archives are the same as on Windows. The rights of files, symbolic links and names that Windows does not take are kept; owners, access lists and
extended attributes are not, and hard links become files of their own. There is no app for Linux.

Memory for several gigabytes, with 32 threads: up to 2.4 GB to compress at `-1`, 2.8 GB at `-2` and 4.3 GB at `-3`, and up to 2.2 GB to extract. With
four threads (`-t 4`) compressing takes 1.3, 1.9 and 2.8 GB. Smaller inputs need less. If files far apart have much in common, extracting takes up to a
quarter of the free memory in addition, 4 GB at most; with less it only takes longer.

## Limits

- New archives need Furl 1.5 or later; older versions say so. Furl opens all archives that older versions have made.
- One archive is one file; Furl opens archives in several parts but does not make them.
- What makes an archive self-extracting takes 2.1 MB. It needs the same processor as Furl does. Windows warns about programs from the internet that nobody
  has signed; whoever has a certificate can sign them like any other program.
- Links in archives of other kinds are not extracted; the list of files that were left out says so. Changing a TAR or ZIP archive
  keeps them, and everything else that Windows does not know, like owners and modes, as it was. 7z archives with links in them
  can only be read.
- On Windows, links are followed: what they lead to goes into the archive. If that lies outside of what you have chosen, the app asks first, and on the command line `--links-outside skip` leaves such links out. Those that lead to nothing, to a whole drive or back to a folder that they lie in are left out, and Furl names them, unless
  what they lead to is packed anyway. Behind a link to a folder, each place that others lead to comes once. Other names of the same file (hard links) become files of their own, which take next to
  no space in the archive.
- If a part of an archive is damaged, every file that does not need that part still comes out, and Furl names the others. There is no recovery record, and if the list of the files itself
  is damaged, the archive cannot be opened.

## Building

Needs [Rust](https://rustup.rs) (rustup takes the version from `rust-toolchain.toml`), the C++ build tools of Visual Studio with a Windows SDK (for
the linker, the C runtime, the resource compiler and MakeAppx) and PowerShell 7. The installer also needs [Inno Setup 6](https://jrsoftware.org/isinfo.php).

```
.\build.ps1 -ProgramsOnly       target\release\FurlApp.exe, furl.exe, Furl.sfx and FurlMenu.dll
.\build.ps1                     also what people get, in dist\: a folder, the same as a ZIP file, and the installer
cargo test --profile sizes      the tests, a few minutes
```

[HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) explains the engine in plain words, [CLAUDE.md](CLAUDE.md) how the source is organised,
[DEVELOPMENT.md](docs/DEVELOPMENT.md) how to test and measure, [FORMAT.md](docs/FORMAT.md) the format and [DESIGN.md](docs/DESIGN.md) the app.
The history includes the C++ implementation used through version 1.1.1.

The [roadmap](docs/ROADMAP.md) tracks work in progress. The [research notes](docs/RESEARCH.md) cover past trials, and the
[compression dream sheet](docs/DREAM-SHEET.md) lists ideas for smaller archives and lower memory use at the same speed.

## Contributing

Reports of files that Furl gets wrong are welcome, and so are small corrections, from people and from AI agents. [CONTRIBUTING.md](CONTRIBUTING.md) says what helps, what a pull request has to show, and what looks like a mistake here and is none.

## Licence

Furl is under the [MIT License](LICENSE). `THIRD-PARTY-NOTICES.md` lists what others have contributed to the programs, with their licences.

It comes with `7z.dll` from 7-Zip by Igor Pavlov (https://www.7-zip.org, where its source code is, too). 7-Zip is licensed under the
GNU LGPL, some parts under BSD licenses, and its code for RAR may not be used to make a program that creates RAR archives. See
`third_party/7-Zip/License.txt`, which has to go along with the library.
