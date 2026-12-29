# Furl compression dream sheet

What would make Furl better: smaller archives, in the same time or less, with less memory, for all kinds of files that people keep. First comes where others are ahead today, because that is worked on first. Then what each level is to reach, what has come of earlier ideas,
and what is still open.

`bench/evidence.py` writes the tables with measured numbers after every [benchmark](BENCHMARKS.md), so they are never out of date. The plans and aims in them stand in [`bench/behind.py`](../bench/behind.py).

## Where 7-Zip or zstd is better

7-Zip Ultra is 7-Zip at its strongest (`-mx9`), zstd runs at its default.

<!-- evidence: measured -->
Measured with Furl 1.5.6 on a PC with 12 cores.
<!-- end -->

<!-- evidence: behind -->
| | Fast | Balanced | Maximum | Ultra |
|---|---:|---:|---:|---:|
| Larger than with 7-Zip Ultra: public sets |  | 6 of 14 | 1 of 14 | not measured |
| ... folders with a single kind of files |  | 145 of 339 | 99 of 339 | not measured |
| ... by more than 5 % |  | 63 of 339 | 14 of 339 | not measured |
| Larger than with zstd: folders with a single kind of files | 43 of 339 | 14 of 339 |  |  |
| Longer than zstd to pack: public sets | 1 of 14 | 11 of 14 |  |  |
| ... to unpack | 0 of 14 | 4 of 14 |  |  |
<!-- end -->

### Larger archives than 7-Zip's

In the order in which it is worked on. A *folder* has a megabyte or two of a single kind of files; "(2)" is another one with the same kind.

<!-- evidence: larger -->
| What | Balanced | Maximum | Ultra | Plan |
|---|---|---|---|---|
| **Many programs in one folder or file** | vlc-3.0.21 +18.0 %<br>ubuntu-24.04.3.tar +2.5 %<br>another compiled project +2.1 % |  | not measured | Libraries have code in common, but a block at Balanced only knows itself. Let blocks copy from each other: 4 to 10 % in a first trial |
| **A few megabytes of programs, databases, fonts and the like** | 51 folders, up to +28.5 % (sqlite-made (2)) | 30 folders, up to +7.0 % (coff-objects) | not measured | Balanced takes its quickest search here, although nobody would notice a better one in so little data. Maximum is level with 7-Zip for most of them |
| **Programs for ARM, RISC-V and WebAssembly** | 9 folders, up to +45.3 % (so-riscv) | 7 folders, up to +7.8 % (webassembly) | not measured | ARM64 gets 5 to 7 % smaller [with 1.6](RESEARCH.md#calls-in-programs-for-arm64-27-december). Then the calls of RISC-V and WebAssembly, and the row above goes for these as well |
| **Old Office files** | 3 folders, up to +10.4 % (word-old) | 3 folders, up to +23.8 % (word-old) | not measured | Maximum makes some of them larger than Balanced does. Find out why, then look at their parts of 512 bytes |
| **Source code in one TAR file** | linux-6.12.tar +12.9 %<br>Python as one TAR file +9.9 %<br>Go as a folder +0.2 % |  | not measured | What its files have in common lies megabytes apart. Something has to find that and spend less than 40 ns on a byte for everything ([tried so far](RESEARCH.md#what-was-still-missing-with-14)) |
| **Large single texts** | enwik8 +5.1 % |  | not measured | Balanced sorts 2 MB at a time, 7-Zip sees everything. Larger sorts where a file has enough of them for all threads |
| **Games** | freedoom-0.13.0 +3.9 %<br>14 folders, up to +14.3 % (dds (2)) | 7 folders, up to +6.6 % (unreal-maps (2)) | not measured | Textures: 13 to 25 % smaller at Maximum, 8 to 17 % at Ultra. That works and comes after 1.6. Then pictures and levels in formats of their own |
| **Packed already** | 18 folders, up to +7.2 % (msi (2)) | 11 folders, up to +3.5 % (gif) | not measured | GIF files get 23 to 38 % smaller [with 1.6](RESEARCH.md#pictures-in-gif-files-28-december), as they are opened, and so is base64. Installers and CAB files: open what is DEFLATE in there. The rest is a tie, as nobody gets anything out of it |
| **Video without compression** | 3 folders, up to +70.3 % (raw-video) | 1 folder, +14.5 % (raw-video) | not measured | Most of a picture stands in the one before it, which is often farther away than a block at Balanced sees. Then its three planes, brightness and two colours, each as a picture of its own |
| **Numbers written as text** | stanford-dragon +3.4 %<br>4 folders, up to +7.0 % (csv) | stanford-dragon +1.9 %<br>4 folders, up to +6.5 % (csv) | not measured | Points, prices and measurements in letters: column by column, as [tables of binary numbers](RESEARCH.md#tables-of-numbers) go already |
| **Compiled translations and dictionaries** | 5 folders, up to +41.1 % (translations-qm) | 6 folders, up to +5.4 % (translations-mo (2)) | not measured | `.qm` files are full of text in UTF-16 whose high byte comes first, which Furl does not take for text |
| **Small folders of text** | 31 folders, up to +8.7 % (logs (2)) | 27 folders, up to +7.0 % (logs (2)) | not measured | 1.6 packs little text in every way at the same time and takes the shortest, [up to 6 % smaller](RESEARCH.md#little-text-goes-all-ways-28-december). Measure again, then see what is left |
| **Bits that do not begin at a byte** | 2 folders, up to +43.9 % (llvm-bitcode (2)) |  | not measured | What compilers pass on to each other. Rare, but the libraries that come with Rust have it inside |
| **Science and maps** | 2 folders, up to +17.6 % (parquet) | 1 folder, +2.2 % (genomes) | not measured | [Parquet](RESEARCH.md#eleven-more-kinds-of-files-28-december): find out what Maximum does better. Genomes: contexts of twelve letters and more |
| **Sound and pictures** | 3 folders, up to +3.6 % (ppm) | 2 folders, up to +1.8 % (bmp) | not measured | Tiny differences in small files |
<!-- end -->

<details>
<summary>Every one of these folders by itself</summary>

Percent more (+) or less (−) than 7-Zip, at Balanced / Maximum / Ultra; "?" is not measured yet. [All folders](BENCHMARKS-KINDS.md), also those where Furl is ahead.

<!-- evidence: larger-each -->
- **A few megabytes of programs, databases, fonts and the like:** sqlite-made (2) +28.5 / −3.4 / ?, maps-shapes (2) +23.9 / +0.6 / ?, resources (2) +21.5 / +0.6 / ?, so-x86 (2) +20.0 / −2.8 / ?, signatures +16.8 / +0.1 / ?, locale-tables (2) +15.8 / −3.0 / ?, language-models (2) +15.6 / −1.9 / ?, coff-objects (2) +15.6 / +6.6 / ?, coff-objects +14.3 / +7.0 / ?, locale-tables +13.9 / −0.2 / ?, debug-symbols +12.6 / +0.5 / ?, ttf (2) +12.3 / +0.9 / ?, rust-libraries (2) +12.0 / +0.2 / ?, static-libraries +11.9 / +0.6 / ?, java-modules +11.5 / +2.2 / ?, sqlite +10.3 / −1.9 / ?, ttf +9.8 / +1.0 / ?, type-libraries (2) +9.8 / +0.6 / ?, type-libraries +9.6 / −0.1 / ?, static-libraries (2) +9.1 / −1.6 / ?, roms +8.8 / +3.7 / ?, sqlite-made +8.5 / −0.9 / ?, otf +8.5 / +0.4 / ?, android-dex +8.4 / +3.8 / ?, signatures (2) +8.4 / +0.5 / ?, dll-dotnet (2) +7.8 / +0.1 / ?, dll-dotnet +6.8 / −0.1 / ?, node-extensions +6.3 / −17.1 / ?, elf-objects (2) +6.2 / +6.1 / ?, debug-symbols (2) +6.0 / −0.3 / ?, node-extensions (2) +5.7 / −5.4 / ?, dylib +5.5 / −1.1 / ?, dat-of-any-kind +4.9 / −3.2 / ?, rust-libraries +4.8 / −1.1 / ?, resources +4.0 / +3.6 / ?, ttc +3.7 / +0.2 / ?, exe (2) +3.5 / −13.0 / ?, java-classes +3.4 / +3.2 / ?, so-x64 +3.3 / −9.4 / ?, otf (2) +3.3 / −0.3 / ?, java-classes (2) +3.1 / +2.9 / ?, time-zones +3.0 / +2.4 / ?, android-dex (2) +2.9 / +2.7 / ?, python-bytecode (2) +2.2 / +1.9 / ?, time-zones (2) +1.7 / +1.7 / ?, so-x86 +1.3 / −6.6 / ?, bitmap-fonts (2) +1.1 / +0.8 / ?, roms (2) +1.0 / +0.1 / ?, bitmap-fonts +0.8 / +0.1 / ?, colour-tables +0.8 / −1.3 / ?, dat-of-any-kind (2) +0.7 / −2.2 / ?, ttc (2) −3.3 / +0.1 / ?.
- **Programs for ARM, RISC-V and WebAssembly:** so-riscv +45.3 / +1.5 / ?, dll-arm64 +22.6 / +7.0 / ?, so-arm64 +21.1 / +7.6 / ?, so-arm64 (2) +19.4 / +2.8 / ?, webassembly +19.1 / +7.8 / ?, webassembly (2) +18.1 / +2.2 / ?, so-arm32 (2) +17.4 / −0.7 / ?, dll-arm64 (2) +7.1 / +0.7 / ?, so-riscv (2) +4.8 / −2.8 / ?.
- **Old Office files:** word-old +10.4 / +23.8 / ?, word-old (2) +7.9 / +3.2 / ?, rtf (2) +7.8 / +6.6 / ?.
- **Games:** dds (2) +14.3 / +1.2 / ?, game-levels +11.5 / +1.7 / ?, unreal-maps +9.5 / −0.1 / ?, unity-assets (2) +8.0 / −0.4 / ?, unreal-maps (2) +4.3 / +6.6 / ?, game-levels (2) +6.2 / +1.5 / ?, dds +5.6 / +0.6 / ?, bik +4.8 / +0.2 / ?, unreal-assets +4.3 / −0.9 / ?, pcx-sgi +2.7 / −0.6 / ?, bik (2) +2.5 / same / ?, old-models-maps +2.3 / +2.1 / ?, trackmania +1.7 / −3.3 / ?, unity-assets +1.1 / −1.2 / ?.
- **Packed already:** msi (2) +7.2 / −0.1 / ?, tiff +4.1 / +0.2 / ?, gif +3.4 / +3.5 / ?, base64-hex +2.5 / +1.4 / ?, certificates (2) +1.6 / +2.1 / ?, gif (2) +0.1 / +1.7 / ?, jpeg-2000 +1.6 / +1.6 / ?, spreadsheets (2) +1.2 / −82.0 / ?, cab +1.2 / same / ?, flac (2) +1.0 / +1.0 / ?, avi (2) +0.9 / −2.0 / ?, blender (2) +0.9 / +0.9 / ?, blender +0.8 / +0.7 / ?, avi +0.8 / −0.7 / ?, disk-images +0.5 / −0.4 / ?, webp +0.5 / −0.1 / ?, hdr-exr +0.3 / −2.4 / ?, base64-hex (2) +0.2 / −1.2 / ?, cab (2) same / +0.1 / ?, zstd-7z-bz2 (2) same / +0.1 / ?.
- **Video without compression:** raw-video +70.3 / +14.5 / ?, raw-video (2) +8.9 / −11.6 / ?, edited-video +3.5 / −20.2 / ?.
- **Numbers written as text:** csv +7.0 / +6.5 / ?, postscript (2) +3.4 / +2.8 / ?, postscript +2.2 / +1.7 / ?, meshes +0.2 / +0.1 / ?.
- **Compiled translations and dictionaries:** translations-qm +41.1 / +0.4 / ?, translations-qm (2) +26.3 / +1.8 / ?, translations-mo (2) +14.9 / +5.4 / ?, dictionaries +8.3 / +5.0 / ?, translations-mo +8.1 / +0.7 / ?, dictionaries (2) −3.8 / +0.1 / ?.
- **Small folders of text:** logs (2) +8.7 / +7.0 / ?, toml-lock (2) +6.3 / +6.3 / ?, text-old-encodings (2) +4.6 / +4.1 / ?, gpu-code (2) +4.4 / +4.1 / ?, assembler +3.9 / +3.4 / ?, build-files (2) +3.8 / +2.1 / ?, kotlin-swift (2) +3.6 / +3.4 / ?, interface-lists (2) +3.5 / +2.1 / ?, csharp (2) +3.4 / +3.0 / ?, qml +3.4 / +2.9 / ?, templates (2) +3.3 / +3.0 / ?, templates +3.1 / +2.8 / ?, typescript (2) +2.6 / +2.4 / ?, sql (2) +2.2 / +1.9 / ?, ini-inf (2) +1.9 / +1.7 / ?, text-old-encodings +1.7 / +1.4 / ?, usd +1.5 / +1.3 / ?, svg (2) +1.2 / +0.4 / ?, translations-po (2) +1.2 / +1.2 / ?, text-foreign-utf-8 +0.9 / +0.6 / ?, json (2) +0.8 / +0.6 / ?, cpp (2) +0.8 / +0.5 / ?, source-maps +0.7 / −1.0 / ?, shaders (2) +0.7 / +0.2 / ?, build-files +0.6 / +0.1 / ?, resx-xaml (2) +0.5 / +0.5 / ?, c (2) +0.5 / +0.1 / ?, json +0.3 / +0.2 / ?, text-foreign-utf-8 (2) +0.2 / −0.1 / ?, kotlin-swift +0.1 / −0.3 / ?, javascript +0.1 / −0.7 / ?.
- **Bits that do not begin at a byte:** llvm-bitcode (2) +43.9 / −1.1 / ?, llvm-bitcode +9.4 / −0.2 / ?.
- **Science and maps:** parquet +17.6 / −3.8 / ?, genomes +3.1 / +2.2 / ?.
- **Sound and pictures:** ppm +3.6 / −0.7 / ?, bmp +2.5 / +1.8 / ?, midi-tracker (2) +0.5 / +0.6 / ?.
- **Fast, larger than with zstd:** certificates +42.2, llvm-bitcode (2) +33.5, translations-qm +24.8, signatures +18.8, translations-qm (2) +12.6, raw-video +11.5, word-old +9.9, msi (2) +7.5, sqlite-made (2) +6.3, so-riscv +5.9, so-arm32 (2) +5.9, signatures (2) +5.8, maps-shapes (2) +5.5, rtf +4.7, otf +4.5, resources (2) +4.0, so-x86 (2) +3.3, ttf +2.8, jar +2.2, trackmania +2.0, trackmania (2) +1.7, dictionaries (2) +1.3, unreal-maps +1.3, cab +1.2, parquet +1.2, java-classes +0.9, llvm-bitcode +0.8, java-modules (2) +0.7, jar (2) +0.7, webp +0.6, edited-video (2) +0.6, help-files (2) +0.4, webassembly +0.3, msix (2) +0.3, help-files +0.2, woff +0.2, office-xml (2) +0.2, woff (2) +0.2, jpeg-2000 (2) +0.2, nupkg-whl +0.1, neural-onnx (2) +0.1, roms (2) +0.1, time-zones (2) +0.1.
<!-- end -->

</details>

### Longer than zstd

How many times as long as zstd, to pack / to unpack. Bold is where Furl is slower.

<!-- evidence: slower -->
| What | Fast | Balanced | Plan |
|---|---|---|---|
| **Files that are opened** |  | kodak **7.9** / **2.5**<br>govdocs1-001 **2.3** / 0.67<br>166 kinds in one folder **1.67** / 0.43<br>packages **1.32** / 0.62<br>173 kinds in one folder **1.26** / 0.41 | Up to 16 MB are opened whatever else there is to do. A limit that knows how long the rest takes |
| **Tables as text** | covertype **2.3** / 0.44 | covertype **2.8** / 0.77<br>stanford-dragon **2.5** / 0.97 | Fast takes a gigabyte of memory for the 75 MB of `covertype`, and 0.1 for 100 MB of other text. Find out what for |
| **Single large files** | sounds and photographs as one TAR file 0.89 / **1.13** | minilm.safetensors **2.4** / **1.73**<br>linux-6.12.tar **1.79** / 0.88<br>ubuntu-24.04.3.tar **1.48** / **1.04**<br>Python as one TAR file **1.38** / 0.97<br>freedoom-0.13.0 **1.25** / **1.07**<br>sounds and photographs as one TAR file 0.97 / **1.15**<br>enwik8 **1.12** / 0.86<br>Windows programs as one TAR file **1.11** / 0.92<br>silesia.tar **1.04** / 0.84 | zstd needs a sixth to a ninth of the processor time. Quicker sorts, more to do for threads that wait |
| **Folders** |  | another compiled project **1.49** / 0.57<br>vlc-3.0.21 **1.42** / 0.58<br>nsynth-test **1.38** / 0.54<br>a compiled project **1.34** / 0.33<br>Python as a folder **1.19** / 0.46<br>Windows programs **1.04** / 0.98 | 1.6 finds out much sooner who has packed the icons in programs: [that took half of the time for VLC](RESEARCH.md#files-that-are-packed-already). Trials that do not win have to be given up sooner, above all in compiled projects |
<!-- end -->

**With one thread and with four,** for every program. Furl does four to nine times as much with a byte as zstd, so only quicker code for the same archive helps here: undoing the sort, the coder behind it, the search.

<!-- evidence: few-threads -->
| | Fast, 1 thread | Fast, 4 threads | Balanced, 1 thread | Balanced, 4 threads |
|---|---:|---:|---:|---:|
| enwik8 | **1.29** / **2.5** | **1.19** / 0.78 | **3.7** / **9.0** | **3.3** / **2.6** |
| vlc-3.0.21 | **2.8** / **2.1** | **1.48** / 0.70 | **9.0** / **3.7** | **4.4** / **1.12** |
| ubuntu-24.04.3.tar | **2.6** / **4.6** | **2.1** / **1.40** | **5.4** / **8.9** | **4.1** / **2.5** |
| covertype | **6.8** / 0.88 | **3.5** / 0.36 | **9.3** / **5.1** | **4.6** / **1.52** |
<!-- end -->

## What each level is to reach

**Today.** The first number is the mean over the 14 [public sets](BENCHMARKS-PUBLIC.md), the second one over seven [sets of our own](BENCHMARKS.md#was-furl-made-to-fit-its-benchmarks) that nothing was chosen with. Every set counts the same.

<!-- evidence: standing -->
| | Size against 7-Zip Ultra | Size against zstd | Time, zstd = 1:<br>to pack, to unpack | Times as quick as 7-Zip Ultra:<br>to pack, to unpack | Memory in MB:<br>to pack, to unpack |
|---|---:|---:|---:|---:|---:|
| **Fast** `-1` | +9.4 % · +7.3 % | −21.2 % · −14.5 % | 0.61 · 0.45<br>0.49 · 0.43 | 100 · 79<br>8 · 7 | 247 · 430<br>188 · 296 |
| **Balanced** `-2` | −6.2 % · −4.8 % | −32.4 % · −24.1 % | 1.43 · 1.03<br>0.85 · 0.51 | 43 · 35<br>5 · 6 | 442 · 624<br>245 · 430 |
| **Maximum** `-3` | −15.3 % · −16.2 % | −39.0 % · −33.2 % | 4.02 · 3.46<br>1.24 · 0.89 | 15 · 10<br>3 · 3 | 818 · 1,089<br>351 · 592 |
| **Ultra** `-4` | not measured | not measured | not measured | not measured | not measured |
<!-- end -->

**Next.** The last aims are from 26 December 2026.

<!-- evidence: aims -->
| Level | What has become of the last aims | Next aim | What to protect |
|---|---|---|---|
| **Fast** `-1` | It has kept its lead, and 1.6 makes mixed data another 6 % smaller | Quicker than zstd both ways on all 14 public sets (now 13), smaller for all 339 kinds of files (now 296) | Beat default zstd on size and both times. Keep expensive probes out |
| **Balanced** `-2` | 3 to 5 % smaller archives: only for mixed data (6 %), 1 to 2 % for source code and programs. 25 to 40 % less memory: a tenth to a quarter | Smaller than 7-Zip Ultra on 11 of 14 public sets (now 8) and for 270 of 339 kinds (now 194). At most 1.2 times the time of zstd to pack, in the mean with 12 cores (now 1.43) | Beat 7-Zip `-mx9` on size and match or beat default zstd on both times, for as many kinds of files as possible |
| **Maximum** `-3` | 8 to 12 % smaller archives: 8 % for mixed data, 1 to 3 % for the rest. 30 to 50 % less memory: reached | 20 % smaller than 7-Zip Ultra in the mean (now 15.3 %), larger on none of the public sets (now 1). Unpacks as quickly as zstd in the mean (now 1.24 times its time) | Extend the size lead over 7-Zip and keep packing many times as fast. Unpacking stays quick: whoever gets the archive has not chosen the level |
| **Ultra** `-4` | New with 1.6: source code 10 to 12 % smaller than at Maximum, programs 5 to 9 % | Silesia in 34.4 MB, a quarter more than PAQ8px (now 36.1, 31 % more), and smaller than ZPAQ at its strongest on every public set. Whatever is not made of small files unpacks at 100 MB/s (now 34 for packages, 71 for programs, 87 for source code, with 8 cores) | The same bytes on every processor. Unpacking in a time that people accept, and nobody gets it without having asked for it |
<!-- end -->

## Ultra

Ultra (`-4`) is for those who want the smallest archive and take the time for it, also when it is unpacked: whoever does that has to do all the work once more. It comes with 1.6, as an opt-in, and is never the default.

**What it does today.** All that Maximum does, and three things more. It [foretells text letter by letter](RESEARCH.md#mixing-contexts-for-text) from twelve things that stand before it, [programs and tables bit by bit](RESEARCH.md#programs-and-records-bit-by-bit), and
takes [more care behind the sort](RESEARCH.md#a-coder-that-weighs-27-december). Every block goes the way that makes it smallest.

**What it brings and what it costs** ([more numbers](RESEARCH.md#the-branch-against-156-29-december)).

<!-- evidence: ultra -->
8 cores, size in MB, seconds to pack / to unpack:

| | Ultra | Maximum | 7-Zip Ultra | Time: Ultra | Maximum | 7-Zip Ultra |
|---|---:|---:|---:|---:|---:|---:|
| Silesia, one file of 212 MB | 36.1 | 39.0 | 48.7 | 2.8 / 1.8 | 1.2 / 0.3 | 53 / 1.4 |
| Python, a folder of 101 MB | 15.0 | 17.1 | 20.0 | 1.8 / 1.2 | 1.2 / 0.4 | 21 / 1.7 |
| Windows programs, 72 MB | 16.6 | 17.4 | 20.5 | 1.4 / 1.0 | 0.6 / 0.1 | 19 / 0.6 |
| Packages, 260 MB | 98.2 | 108.5 | 228.3 | 15 / 7.7 | 9.2 / 2.6 | 24 / ? |

162 kinds of files, each by itself, come out 18 % smaller than with 7-Zip Ultra in the mean.
<!-- end -->

With fewer cores it takes longer: on one thread, source code takes four to six times as long to unpack as at Maximum. Photographs, sound and what cannot be opened are as large as at Maximum.

**How far it is from the best that is known.** These programs only want the smallest result. Theirs are published numbers from other PCs, for [Silesia](http://mattmahoney.net/dc/silesia.html), a mixture of 212 MB, and for [enwik8](http://mattmahoney.net/dc/text.html), 100 MB of Wikipedia.

<!-- evidence: smallest -->
| | Silesia, MB | enwik8, MB | A gigabyte takes, to pack / to unpack |
|---|---:|---:|---:|
| PAQ8px (v218; v206 for enwik8) | 27.5 | 15.8 | 81 / 82 hours |
| cmix v21 | 28.3 | 14.6 | 173 / 177 hours |
| ZPAQ at its strongest | 39.0 | 17.9 | 1.9 / 4.1 hours |
| **Furl Ultra** | **36.1** | not measured | 13 / 8 seconds |
| 7-Zip Ultra | 48.7 | 24.8 | 251 / 7 seconds |
<!-- end -->

Some programs get further with Silesia (25.5 MB and less), because they know something about just these twelve files. That helps nobody with files of their own.

**What could still come:** textures of games, prices and MP3 files, [see below](#what-comes-next). Then what the comparison with PAQ8px shows, file by file: it has not been made yet. Books and other prose are the first suspect, as Ultra still sorts them. And whatever is ahead at Ultra in [the list above](#where-7-zip-or-zstd-is-better).

## Taken over

| Since | What | What it brings |
|---|---|---|
| 1.6 | [Tables of numbers](RESEARCH.md#tables-of-numbers), column by column | GPS tracks, prices, star catalogues: half and less. All levels |
| | [Letters that stand for bytes](RESEARCH.md#bytes-that-stand-as-letters-28-december) (base64) become bytes again | A mailbox with attachments 19 to 37 % smaller, SVG drawings 12 to 18 %. From Balanced on |
| | [Pictures in GIF files](RESEARCH.md#pictures-in-gif-files-28-december) are opened | 23, 31 and 38 % smaller at Balanced, Maximum and Ultra |
| | [Calls in programs for ARM64](RESEARCH.md#calls-in-programs-for-arm64-27-december) say whom they call | 5 to 6.6 % smaller. All levels |
| | [Models that count](RESEARCH.md#models-that-count-27-december-version-5-of-the-format) what they have seen | Up to 2.7 % for folders of small files, 0.4 to 0.9 % for most others |
| | [Pictures in PNG files](RESEARCH.md#line-filters-of-png-pictures) without the filters of their lines | 6 to 8 % smaller at Maximum |
| | [Little text goes all ways](RESEARCH.md#little-text-goes-all-ways-28-december) at the same time | Up to 6 % smaller, up to 20 % quicker, never larger |
| | [Less memory](RESEARCH.md#less-memory-27-december) | A quarter to a half less to pack at Maximum, up to a third less at Balanced |
| | [Threads have something to do](RESEARCH.md#where-balanced-lost-its-time-28-december), and [no large pages](RESEARCH.md#what-the-system-takes-27-december) | 4 to 11 % less time to pack at Balanced; up to a third less where Windows has hardly any memory free |
| | Ultra | See above |
| 1.5.7 | Damaged archives | Everything that the damage has not reached can be extracted |

## Tried and left out

So that nobody tries it again without a new idea. The links lead to the numbers.

| What | Why not |
|---|---|
| [LZ and the text mixer in one block](RESEARCH.md#mixing-contexts-for-text) | 2.8 to 3.6 % of the mixed text at most, before positions and lengths are paid for |
| [A lighter mixer](RESEARCH.md#mixing-contexts-for-text) for few cores, or one that asks less | It still takes twice as long as without; asking less brings 0.1 to 0.3 % |
| [Typical text in front of every block](RESEARCH.md#mixing-contexts-for-text) | 4 to 6 % for 200 KB, below 1 % from a megabyte on, and every program gets 16 KB larger |
| [The coder that weighs](RESEARCH.md#mixing-contexts-for-text) at Maximum | 1.3 to 4.4 % smaller, but two to four times as long to unpack |
| [Text with filled lines](RESEARCH.md#a-coder-that-weighs-27-december) | 2.5 to 3 % for books, 0.5 to 1 % for documentation |
| [Better choices](RESEARCH.md#tables-of-numbers) between the methods | Perfect ones would save 0.04 % at Balanced and 0.27 % at Maximum, nearly all of it in tables, which are recognised now |
| [Another order](RESEARCH.md#tables-of-numbers) of the files in a TAR | Less than 1 % |
| [Streams of DEFLATE that come twice](RESEARCH.md#tables-of-numbers) | 5 % of one set of packages, 0.4 % of the other |
| [Calls in programs for 32-bit ARM](RESEARCH.md#calls-in-programs-for-arm64-27-december) | 0.2 % larger, and 1 % smaller for the short instructions |
| [Letting earlier bytes go sooner](RESEARCH.md#less-memory-27-december) while unpacking | 62 of 1,517 MB |
| [The graphics card](RESEARCH.md#the-graphics-card) for anything but undoing the sort | The other models learn after every symbol, so nothing can go side by side |

## What comes next

In this order: first where others are ahead today, then by how much people have of it, what it saves and what it costs. [Why, and where the numbers come from](RESEARCH.md#what-comes-next-and-why-29-december).

1. **Programs at Balanced.** Libraries that have code in common see each other, and a few megabytes get a better search. First trials: 4 to 10 % smaller, single kinds up to 26 %.
2. **Old Word files at Maximum.** Find out why they come out larger than at Balanced.
3. **Source code in one TAR file and large texts at Balanced.** The same cheap search for repeats far away. An earlier trial of it beat sorting for Go, but not for Python.
4. **Photographs at Balanced,** about 15 % smaller, if a simple coder turns out to be quick enough. 7-Zip and zstd get 2 to 3 % out of them.
5. **Textures of games, and prices.** 13 to 25 % smaller. It works; times and tests are missing.
6. **Files that are packed already, at Balanced.** Open more of them in the same time.
7. **Pictures without losses:** PNG, BMP, TIFF, camera RAW, and video that nobody has packed.
8. **Numbers written as text:** tables, SQL, 3D models, column by column. First trials go from 24 % smaller to 59 % larger, so every file has to be asked.
9. **More packed files that nobody opens:** CAB and MSI, fax pictures in PDF, layers in PSD, Snappy in Parquet. And Java classes.
10. **MP3 at Maximum and Ultra.** Another program makes them 16 % smaller.

1 to 3 need no new format. 4 and 5 are the first ones for version 6.

**Also open, for whenever it fits:**

| Idea | First comparison | Reason to stop |
|---|---|---|
| **The programs' predictor for text** at Ultra | JavaScript and CSS 3.1 % smaller, XML 1.6, HTML 1.3. In general the text mixer is 2 to 4 % ahead, and only a trial of both tells | The trial takes longer than 1 % is worth |
| **Single texts of 5 to 50 MB** at Balanced | 1.3 to 3 times the time of zstd, for archives that are a third to a half smaller | A fifth of a second at most, and there is nothing to be had without giving up size |
| **Letters inside of something packed** | Base64 in a ZIP file or an Office document stays as it is. Needs a second list of notes in the index | Fewer than one set in a hundred has any |
| **Large mailboxes** at Balanced | Letters are only opened up to 16 MB and an eighth of the files. A mailbox of a gigabyte is all letters | Time to pack, against zstd |
| **Parquet and genomes** | [What Maximum does better](RESEARCH.md#eleven-more-kinds-of-files-28-december), and whether Balanced can afford it. Contexts of twelve letters and more | The gain at Balanced stays below 5 % |
| **Matches in what is nearly noise** | Floating point numbers get 0.3 to 0.6 % smaller without any match. Prices from what literals really cost would say so | It costs time for everything else |
| **Small files about the same thing** in other formats | [Genomes and maps](RESEARCH.md#eleven-more-kinds-of-files-28-december): 7-Zip makes more of what four files have in common | Below 3 % for folders of small files, or other sets get larger |

## How to judge a trial

1. Change one thing. Choose with the `tune` sets of [`bench/sets.json`](../bench/sets.json), confirm with those that nothing was chosen with, once the choice is made.
2. [Measure](DEVELOPMENT.md#measuring) size, both times and the peaks of memory for **each** set, the old and the new build in turns. A win on one set cannot hide a loss on another. What lies within the noise is not decided yet.
3. Unpack to disk and compare every byte, also in archives with several groups, with versions, and in damaged ones. The same input makes the same archive, whatever the number of threads.
4. Write the decision into [RESEARCH.md](RESEARCH.md) with its numbers, also if the idea was left out, and bring this page up to date.
