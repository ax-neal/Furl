# Benchmarks

Furl 1.5.6 against 7-Zip 26.06 and zstd 1.5.7, measured on 28 December 2026 with `bench/compare.py`. `bench/chart.py` and `bench/evidence.py` draw the
charts and write the tables from `docs/benchmarks.json`.

Up to version 1.5.5 the numbers came from another PC, with 16 cores instead of 12. [What the number of cores means](#the-number-of-cores) has both.

**[14 public collections](BENCHMARKS-PUBLIC.md)**, which everybody can fetch and measure, have a page of their own, with ten more settings and programs to compare with. This one has our own sets.

## In short

Below zero Furl's archives are smaller than those of 7-Zip at its strongest (`-mx9`), below 1 it is quicker than zstd at its default. Each set counts the same in a mean, however large it is.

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

- **Data that the methods were not chosen with** is what counts. `go`, `packages2`, `photos2`, the WAV files and `bigfolder2` were kept aside and only used to confirm what had been chosen with the others. The folders with 173 and 166 kinds of files were collected after the methods had been released: they are the same in 1.5.0 of
  25 December 2026, which makes the same archives out of them, but for 11 bytes in 222 MB. [Every kind by itself](BENCHMARKS-KINDS.md).
- **Balanced** (`-2`, the default level) is meant to be smaller than 7-Zip at its strongest setting and no slower than zstd at its default. The first holds for eleven of these thirteen sets, for two of them by less than 1 %; Go's source code is 0.2 % larger and another compiled project 2.1 %. It packs 20 to 187 times as quick as 7-Zip.
  Against zstd it packs in 0.6 to 1.7 times the time, and unpacks quicker in all of them, for archives that are smaller in all of them.
- **Files that are packed already.** Balanced opens the streams in them that are worth their time, Maximum all of them: packages get 40 to 52 % smaller than with 7-Zip.
- **Not for source code in a single tar file.** That comes out 10 % larger than with 7-Zip and takes longer to pack than with zstd. As a folder it is smaller than with 7-Zip, and at Maximum it is that as a tar file as well.
- **Fast** (`-1`) is smaller than zstd at its default on all of them, by 1 to 45 %, and larger than 7-Zip at its strongest on most.
- **Where zstd stays ahead.** Its quickest setting (`-1`) packs single files in half of the time that Balanced takes, for larger archives. With all threads (`-T0`), its default level takes half to nine tenths of that time for single files. And it needs far less memory.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/benchmarks-dark.svg">
  <img alt="Bars for size, time to pack and time to unpack, for four of the sets" src="images/benchmarks-light.svg">
</picture>

## Conditions

- Ryzen 9 3900X (12 cores, 24 threads), 32 GB DDR4-2133, SATA SSD, Windows 11 build 26300, on-access virus scanning off.
- Nobody used the PC. Every set waited until all other programs together had needed less than one and a half cores for a minute and a half. The tools take turns, and best and middle runs are close to each other.
- Times are for the whole program, from its start to its end, best and middle of all runs. Inputs are in the system's file cache, archives are written to the same disk. Everything
  unpacked is compared with the original.
- All programs ran a little above normal priority, with normal priority for the disk.
- zstd only knows single files. For folders it is connected to the `tar.exe` of Windows by a pipe, `tar | zstd` and `zstd | tar`, which is how it is used for them. Tar reads and writes one
  file after the other, and with a virus scanner, which looks at each of them, it would lose more.
- zstd's defaults are level 3 and up to 4 threads; `-T0` means all of them. 7-Zip and Furl use all threads by default.
- `-1` and `-2` of Furl and the quick settings of zstd ran nine times, `-3` of Furl four times, zstd `-19` and 7-Zip once. For the large folder it was two runs, and one of `-3` and the slow ones. There 7-Zip had 12 threads
  at `-mx9`: with all 24 it needs more memory than the PC has.

## The number of cores

Furl uses all cores, zstd up to four threads unless somebody asks for more. So the more cores there are, the better Furl does. How long Balanced takes, as a part of the time of zstd at its default, to pack / to unpack; below 1.00 Furl is quicker:

| | 8 cores | 12 cores | 16 cores |
|---|---:|---:|---:|
| Python's source code | 1.40 / 0.38 | 1.19 / 0.46 | 0.91 / 0.47 |
| Windows programs | 1.22 / 1.27 | 1.04 / 0.98 | 0.72 / 0.49 |
| Sounds and photographs | 0.88 / 0.78 | 0.76 / 0.60 | 0.49 / 0.36 |
| Packages | 1.67 / 0.90 | 1.32 / 0.62 | 0.98 / 0.44 |
| The large folder | 1.69 / 0.67 | 1.34 / 0.33 | 0.59 / 0.24 |
| Silesia | 1.42 / 1.12 | 1.04 / 0.84 | 0.99 / 0.78 |
| Source code, one tar file | 1.62 / 1.34 | 1.38 / 0.97 | 1.05 / 0.94 |
| Programs, one tar file | 1.28 / 1.18 | 1.11 / 0.92 | 0.79 / 0.80 |
| Media, one tar file | 1.12 / 1.42 | 0.97 / 1.15 | 0.72 / 0.92 |

12 cores is the PC from above. 8 and 16 are half and all of a Ryzen 9 5950X, which differs in more than that: 8 cores with version 1.5.6 and all files in memory (a RAM disk), 16 cores with 1.5.0 on NVMe SSDs, while other programs were running. Archives are of the same size on all of them.

### One thread and four

Four of the [public sets](BENCHMARKS-PUBLIC.md) on the PC with 12 cores, with as many threads as it says for every program (29 December 2026, Furl 1.5.6, zstd 1.5.7). Seconds, the best run. Sizes hardly depend on it.

<!-- evidence: threads -->
| | Threads | Pack: Balanced | zstd | 7-Zip Ultra | Unpack: Balanced | zstd | 7-Zip Ultra |
|---|---:|---:|---:|---:|---:|---:|---:|
| enwik8 | 1 | 1.86 | 0.50 | 69.62 | 1.15 | 0.13 | 0.83 |
| enwik8 | 4 | 0.50 | 0.15 | 51.13 | 0.32 | 0.12 | 0.82 |
| vlc-3.0.21 | 1 | 6.20 | 0.69 | 51.13 | 2.39 | 0.65 | 1.68 |
| vlc-3.0.21 | 4 | 1.69 | 0.38 | 29.67 | 0.76 | 0.68 | 1.95 |
| ubuntu-24.04.3.tar | 1 | 1.54 | 0.28 | 25.51 | 0.77 | 0.09 | 0.62 |
| ubuntu-24.04.3.tar | 4 | 0.43 | 0.10 | 14.27 | 0.22 | 0.09 | 0.64 |
| covertype | 1 | 1.89 | 0.20 | 24.49 | 0.62 | 0.12 | 0.39 |
| covertype | 4 | 0.60 | 0.13 | 19.16 | 0.18 | 0.12 | 0.40 |
<!-- end -->

**With one thread Balanced takes 4 to 10 times as long as zstd,** to pack and to unpack, and a little longer than 7-Zip to unpack. It still packs 8 to 37 times as quick as 7-Zip at its strongest. With four it unpacks two to three times as quick as 7-Zip, and up to three times as slowly as zstd.
What Furl does with the data costs more processor time than what zstd does; that it takes about as long is because it does it on all cores at once.

## Data that Furl's methods were not chosen with

The first five were kept aside, and only used to confirm what had been chosen with the others. The last two were collected later, from installed programs, development kits and public files; [every kind in them by itself](BENCHMARKS-KINDS.md).

### Go's source code

The source code of the Go language with its tests.

<!-- numbers: go -->
**127,490,340 bytes in 11,476 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 23,621,682 | 18.53 % | 0.249 / 0.270 s | 512 | 2.413 / 2.615 s | 53 | 339 / 357 MB |
| **Furl -2** (default) | 20,001,896 | 15.69 % | 0.711 / 0.725 s | 179 | 2.736 / 2.763 s | 47 | 841 / 430 MB |
| Furl -3 | 19,863,384 | 15.58 % | 1.005 / 1.010 s | 127 | 2.443 / 2.669 s | 52 | 984 / 524 MB |
| tar + zstd (default, -3) | 27,920,237 | 21.90 % | 1.168 / 1.180 s | 109 | 5.190 / 5.457 s | 25 | 79 / 16 MB |
| tar + zstd -T0 | 27,920,237 | 21.90 % | 1.173 / 1.189 s | 109 | 5.087 / 5.286 s | 25 | 147 / 16 MB |
| tar + zstd -1 | 31,096,569 | 24.39 % | 1.154 / 1.168 s | 110 | 5.168 / 5.440 s | 25 | 32 / 15 MB |
| tar + zstd -19 -T0 | 21,971,509 | 17.23 % | 13.383 / 13.383 s | 10 | 5.392 / 5.392 s | 24 | 599 / 23 MB |
| 7-Zip (default, -mx5) | 20,836,872 | 16.34 % | 19.408 / 19.408 s | 7 | 10.511 / 10.511 s | 12 | 410 / 158 MB |
| 7-Zip -mx9 | 19,958,378 | 15.65 % | 24.315 / 24.315 s | 5 | 10.399 / 10.399 s | 12 | 1,305 / 157 MB |
<!-- end -->

### Other packages

More packages for .NET, Java and Rust.

<!-- numbers: packages2 -->
**139,995,781 bytes in 315 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 107,778,717 | 76.99 % | 0.135 / 0.140 s | 1,037 | 0.114 / 0.118 s | 1,228 | 368 / 302 MB |
| **Furl -2** (default) | 103,663,435 | 74.05 % | 0.242 / 0.244 s | 578 | 0.158 / 0.166 s | 886 | 566 / 427 MB |
| Furl -3 | 63,129,130 | 45.09 % | 3.223 / 3.288 s | 43 | 0.987 / 0.997 s | 142 | 2,567 / 1,335 MB |
| tar + zstd (default, -3) | 108,571,751 | 77.55 % | 0.241 / 0.243 s | 581 | 0.332 / 0.339 s | 422 | 111 / 16 MB |
| tar + zstd -T0 | 108,571,751 | 77.55 % | 0.245 / 0.253 s | 571 | 0.330 / 0.342 s | 424 | 169 / 16 MB |
| tar + zstd -1 | 110,281,474 | 78.77 % | 0.204 / 0.213 s | 686 | 0.323 / 0.329 s | 433 | 34 / 15 MB |
| tar + zstd -19 -T0 | 105,608,913 | 75.44 % | 12.174 / 12.174 s | 11 | 0.337 / 0.337 s | 415 | 685 / 22 MB |
| 7-Zip (default, -mx5) | 104,530,301 | 74.67 % | 12.696 / 12.696 s | 11 | 1.301 / 1.301 s | 108 | 664 / 253 MB |
| 7-Zip -mx9 | 104,334,676 | 74.53 % | 12.726 / 12.726 s | 11 | 1.396 / 1.396 s | 100 | 1,543 / 252 MB |
<!-- end -->

### Other photographs

JPEG files.

<!-- numbers: photos2 -->
**39,085,575 bytes in 199 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 37,928,724 | 97.04 % | 0.058 / 0.061 s | 674 | 0.075 / 0.084 s | 521 | 174 / 125 MB |
| **Furl -2** (default) | 37,855,200 | 96.85 % | 0.071 / 0.074 s | 551 | 0.079 / 0.087 s | 495 | 184 / 128 MB |
| Furl -3 | 30,116,333 | 77.05 % | 0.543 / 0.544 s | 72 | 0.366 / 0.370 s | 107 | 263 / 167 MB |
| tar + zstd (default, -3) | 38,281,310 | 97.94 % | 0.104 / 0.108 s | 376 | 0.143 / 0.149 s | 273 | 87 / 16 MB |
| tar + zstd -T0 | 38,281,310 | 97.94 % | 0.097 / 0.104 s | 403 | 0.144 / 0.150 s | 271 | 82 / 16 MB |
| tar + zstd -1 | 38,527,072 | 98.57 % | 0.075 / 0.077 s | 521 | 0.146 / 0.154 s | 268 | 33 / 15 MB |
| tar + zstd -19 -T0 | 37,933,739 | 97.05 % | 7.259 / 7.259 s | 5 | 0.144 / 0.144 s | 271 | 262 / 22 MB |
| 7-Zip (default, -mx5) | 37,976,820 | 97.16 % | 2.624 / 2.624 s | 15 | 0.614 / 0.614 s | 64 | 389 / 85 MB |
| 7-Zip -mx9 | 37,975,134 | 97.16 % | 2.581 / 2.581 s | 15 | 0.606 / 0.606 s | 64 | 434 / 85 MB |
<!-- end -->

### Sounds of games and programs

WAV files.

<!-- numbers: everyday-wav -->
**60,336,300 bytes in 196 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 25,466,225 | 42.21 % | 0.097 / 0.099 s | 622 | 0.111 / 0.112 s | 544 | 204 / 98 MB |
| **Furl -2** (default) | 25,432,534 | 42.15 % | 0.119 / 0.122 s | 507 | 0.113 / 0.117 s | 534 | 208 / 97 MB |
| Furl -3 | 25,281,133 | 41.90 % | 0.233 / 0.237 s | 259 | 0.099 / 0.100 s | 609 | 255 / 96 MB |
| tar + zstd (default, -3) | 46,351,648 | 76.82 % | 0.126 / 0.130 s | 479 | 0.180 / 0.186 s | 335 | 98 / 16 MB |
| tar + zstd -T0 | 46,351,648 | 76.82 % | 0.118 / 0.125 s | 511 | 0.180 / 0.187 s | 335 | 100 / 16 MB |
| tar + zstd -1 | 46,946,576 | 77.81 % | 0.100 / 0.103 s | 603 | 0.175 / 0.184 s | 345 | 34 / 15 MB |
| tar + zstd -19 -T0 | 41,474,348 | 68.74 % | 7.697 / 7.697 s | 8 | 0.177 / 0.177 s | 341 | 287 / 22 MB |
| 7-Zip (default, -mx5) | 33,960,940 | 56.29 % | 6.564 / 6.564 s | 9 | 1.119 / 1.119 s | 54 | 329 / 48 MB |
| 7-Zip -mx9 | 33,956,340 | 56.28 % | 6.698 / 6.698 s | 9 | 1.120 / 1.120 s | 54 | 329 / 48 MB |
<!-- end -->

### Another compiled project

Another Rust project with all that its compiler left there. 7-Zip had 12 threads at `-mx9`, because with 24 it needs more memory than the PC has.

<!-- numbers: bigfolder2 -->
**3,707,870,022 bytes in 6,027 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 852,499,547 | 22.99 % | 2.621 / 2.630 s | 1,415 | 4.755 / 4.795 s | 780 | 1,704 / 882 MB |
| **Furl -2** (default) | 549,644,099 | 14.82 % | 8.801 / 8.830 s | 421 | 5.747 / 5.834 s | 645 | 1,525 / 2,041 MB |
| Furl -3 | 536,758,525 | 14.48 % | 17.306 / 17.306 s | 214 | 5.962 / 5.962 s | 622 | 3,644 / 2,110 MB |
| tar + zstd (default, -3) | 985,338,137 | 26.57 % | 5.913 / 5.916 s | 627 | 10.143 / 10.256 s | 366 | 94 / 17 MB |
| tar + zstd -T0 | 985,338,137 | 26.57 % | 5.791 / 5.852 s | 640 | 10.212 / 10.322 s | 363 | 162 / 17 MB |
| tar + zstd -1 | 1,116,111,519 | 30.10 % | 5.508 / 5.541 s | 673 | 10.752 / 11.165 s | 345 | 36 / 15 MB |
| tar + zstd -19 -T0 | 740,616,665 | 19.97 % | 115.931 / 115.931 s | 32 | 10.704 / 10.704 s | 346 | 1,702 / 23 MB |
| 7-Zip (default, -mx5) | 584,348,710 | 15.76 % | 83.789 / 83.789 s | 44 | 14.654 / 14.654 s | 253 | 6,071 / 3,744 MB |
| 7-Zip -mx9 | 538,569,848 | 14.53 % | 177.072 / 177.072 s | 21 | 15.711 / 15.711 s | 236 | 16,488 / 3,928 MB |
<!-- end -->

### 173 kinds of files, in one folder

<!-- numbers: wide -->
**278,804,414 bytes in 3,444 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 123,953,999 | 44.46 % | 0.284 / 0.289 s | 982 | 0.592 / 0.666 s | 471 | 620 / 447 MB |
| **Furl -2** (default) | 112,671,422 | 40.41 % | 0.882 / 0.899 s | 316 | 0.747 / 0.785 s | 373 | 1,085 / 764 MB |
| Furl -3 | 104,750,062 | 37.57 % | 2.885 / 2.922 s | 97 | 1.073 / 1.092 s | 260 | 1,733 / 977 MB |
| tar + zstd (default, -3) | 134,703,832 | 48.31 % | 0.698 / 0.701 s | 399 | 1.834 / 1.972 s | 152 | 98 / 16 MB |
| tar + zstd -T0 | 134,703,832 | 48.31 % | 0.693 / 0.708 s | 402 | 1.830 / 2.097 s | 152 | 165 / 16 MB |
| tar + zstd -1 | 144,777,916 | 51.93 % | 0.626 / 0.648 s | 445 | 1.961 / 2.147 s | 142 | 37 / 15 MB |
| tar + zstd -19 -T0 | 123,859,319 | 44.43 % | 11.731 / 11.731 s | 24 | 2.012 / 2.012 s | 139 | 1,186 / 23 MB |
| 7-Zip (default, -mx5) | 118,378,816 | 42.46 % | 14.142 / 14.142 s | 20 | 3.871 / 3.871 s | 72 | 1,059 / 374 MB |
| 7-Zip -mx9 | 115,500,207 | 41.43 % | 31.700 / 31.700 s | 9 | 4.719 / 4.719 s | 59 | 2,685 / 371 MB |
<!-- end -->

### 166 kinds of files, in one folder

<!-- numbers: blind -->
**246,436,748 bytes in 2,859 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 117,412,317 | 47.64 % | 0.269 / 0.272 s | 916 | 0.550 / 0.630 s | 448 | 577 / 386 MB |
| **Furl -2** (default) | 107,196,191 | 43.50 % | 1.041 / 1.045 s | 237 | 0.664 / 0.720 s | 371 | 1,224 / 759 MB |
| Furl -3 | 101,131,617 | 41.04 % | 2.728 / 2.751 s | 90 | 0.993 / 1.022 s | 248 | 1,702 / 1,097 MB |
| tar + zstd (default, -3) | 128,155,018 | 52.00 % | 0.622 / 0.626 s | 396 | 1.534 / 1.574 s | 161 | 103 / 16 MB |
| tar + zstd -T0 | 128,155,018 | 52.00 % | 0.635 / 0.643 s | 388 | 1.542 / 1.760 s | 160 | 165 / 16 MB |
| tar + zstd -1 | 135,214,391 | 54.87 % | 0.568 / 0.569 s | 434 | 1.484 / 1.613 s | 166 | 36 / 15 MB |
| tar + zstd -19 -T0 | 119,411,227 | 48.46 % | 10.495 / 10.495 s | 23 | 1.669 / 1.669 s | 148 | 1,064 / 23 MB |
| 7-Zip (default, -mx5) | 114,681,532 | 46.54 % | 12.714 / 12.714 s | 19 | 3.719 / 3.719 s | 66 | 1,022 / 337 MB |
| 7-Zip -mx9 | 111,757,844 | 45.35 % | 25.264 / 25.264 s | 10 | 4.238 / 4.238 s | 58 | 2,280 / 334 MB |
<!-- end -->

## Folders

### Python's source code

Nearly nine tenths of it are text. 5 MB are packed already (wheels, icons, pictures): Maximum opens all of them, Balanced what is worth its time.

<!-- numbers: py -->
**101,012,766 bytes in 4,498 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 22,592,164 | 22.37 % | 0.160 / 0.165 s | 631 | 0.838 / 0.868 s | 121 | 266 / 288 MB |
| **Furl -2** (default) | 18,114,226 | 17.93 % | 0.644 / 0.649 s | 157 | 0.934 / 0.970 s | 108 | 759 / 417 MB |
| Furl -3 | 17,543,740 | 17.37 % | 0.983 / 1.024 s | 103 | 0.892 / 0.942 s | 113 | 955 / 584 MB |
| tar + zstd (default, -3) | 26,524,223 | 26.26 % | 0.541 / 0.555 s | 187 | 2.012 / 2.103 s | 50 | 82 / 16 MB |
| tar + zstd -T0 | 26,524,223 | 26.26 % | 0.549 / 0.564 s | 184 | 2.040 / 2.334 s | 50 | 127 / 16 MB |
| tar + zstd -1 | 28,484,886 | 28.20 % | 0.511 / 0.522 s | 198 | 2.051 / 2.247 s | 49 | 33 / 15 MB |
| tar + zstd -19 -T0 | 21,071,312 | 20.86 % | 14.741 / 14.741 s | 7 | 2.141 / 2.141 s | 47 | 480 / 23 MB |
| 7-Zip (default, -mx5) | 20,579,422 | 20.37 % | 19.749 / 19.749 s | 5 | 3.943 / 3.943 s | 26 | 405 / 130 MB |
| 7-Zip -mx9 | 20,021,495 | 19.82 % | 23.786 / 23.786 s | 4 | 4.011 / 4.011 s | 25 | 1,061 / 129 MB |
<!-- end -->

### Windows programs

<!-- numbers: x64 -->
**72,140,840 bytes in 7 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 20,829,662 | 28.87 % | 0.115 / 0.117 s | 627 | 0.075 / 0.076 s | 962 | 305 / 249 MB |
| **Furl -2** (default) | 19,791,211 | 27.43 % | 0.142 / 0.145 s | 508 | 0.097 / 0.097 s | 744 | 315 / 322 MB |
| Furl -3 | 17,486,248 | 24.24 % | 0.510 / 0.521 s | 141 | 0.120 / 0.123 s | 601 | 685 / 354 MB |
| tar + zstd (default, -3) | 31,680,159 | 43.91 % | 0.137 / 0.142 s | 527 | 0.099 / 0.103 s | 729 | 99 / 16 MB |
| tar + zstd -T0 | 31,680,159 | 43.91 % | 0.139 / 0.144 s | 519 | 0.098 / 0.108 s | 736 | 113 / 16 MB |
| tar + zstd -1 | 35,558,240 | 49.29 % | 0.107 / 0.110 s | 674 | 0.095 / 0.100 s | 759 | 34 / 15 MB |
| tar + zstd -19 -T0 | 25,517,796 | 35.37 % | 14.763 / 14.763 s | 5 | 0.129 / 0.129 s | 559 | 368 / 22 MB |
| 7-Zip (default, -mx5) | 21,627,044 | 29.98 % | 16.552 / 16.552 s | 4 | 0.735 / 0.735 s | 98 | 404 / 102 MB |
| 7-Zip -mx9 | 20,496,194 | 28.41 % | 16.314 / 16.314 s | 4 | 0.692 / 0.692 s | 104 | 762 / 97 MB |
<!-- end -->

### Sounds and photographs

<!-- numbers: media -->
**49,878,984 bytes in 106 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 30,254,214 | 60.66 % | 0.073 / 0.075 s | 683 | 0.071 / 0.076 s | 703 | 203 / 128 MB |
| **Furl -2** (default) | 30,228,210 | 60.60 % | 0.084 / 0.086 s | 594 | 0.073 / 0.074 s | 683 | 179 / 132 MB |
| Furl -3 | 23,274,969 | 46.66 % | 0.489 / 0.494 s | 102 | 0.306 / 0.308 s | 163 | 404 / 169 MB |
| tar + zstd (default, -3) | 41,580,732 | 83.36 % | 0.111 / 0.124 s | 449 | 0.122 / 0.129 s | 409 | 99 / 16 MB |
| tar + zstd -T0 | 41,580,732 | 83.36 % | 0.115 / 0.123 s | 434 | 0.121 / 0.124 s | 412 | 99 / 16 MB |
| tar + zstd -1 | 42,072,075 | 84.35 % | 0.079 / 0.082 s | 631 | 0.120 / 0.124 s | 416 | 34 / 15 MB |
| tar + zstd -19 -T0 | 39,439,685 | 79.07 % | 8.254 / 8.254 s | 6 | 0.129 / 0.129 s | 387 | 274 / 22 MB |
| 7-Zip (default, -mx5) | 33,872,487 | 67.91 % | 6.141 / 6.141 s | 8 | 0.862 / 0.862 s | 58 | 344 / 62 MB |
| 7-Zip -mx9 | 33,852,497 | 67.87 % | 6.313 / 6.313 s | 8 | 0.866 / 0.866 s | 58 | 344 / 62 MB |
<!-- end -->

## Files that are packed already

Packages from the public registries: 60 for .NET (nupkg), 119 for Java (jar) and 213 for Rust (crate). The first two are ZIP files, the last ones TAR files packed with GZIP. Maximum opens them, packs their
873 MB of contents, and makes the very same packages again when it unpacks. That takes time: it has to find out what zlib or another packer did with all of it. Balanced only opens the streams with the least content for a packed byte, up to 16 MB and an eighth of
the files' size.

<!-- numbers: packages -->
**259,973,188 bytes in 392 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 231,835,739 | 89.18 % | 0.242 / 0.249 s | 1,074 | 0.180 / 0.185 s | 1,444 | 584 / 507 MB |
| **Furl -2** (default) | 219,811,369 | 84.55 % | 0.523 / 0.535 s | 497 | 0.323 / 0.348 s | 805 | 896 / 774 MB |
| Furl -3 | 110,073,920 | 42.34 % | 6.220 / 6.274 s | 42 | 2.046 / 2.057 s | 127 | 2,875 / 1,713 MB |
| tar + zstd (default, -3) | 236,523,062 | 90.98 % | 0.397 / 0.407 s | 655 | 0.524 / 0.552 s | 496 | 111 / 16 MB |
| tar + zstd -T0 | 236,523,062 | 90.98 % | 0.396 / 0.415 s | 656 | 0.527 / 0.534 s | 493 | 186 / 16 MB |
| tar + zstd -1 | 244,791,485 | 94.16 % | 0.345 / 0.361 s | 754 | 0.496 / 0.529 s | 524 | 34 / 15 MB |
| tar + zstd -19 -T0 | 228,584,719 | 87.93 % | 11.426 / 11.426 s | 23 | 0.526 / 0.526 s | 494 | 1,182 / 22 MB |
| 7-Zip (default, -mx5) | 228,484,887 | 87.89 % | 12.110 / 12.110 s | 21 | 2.130 / 2.130 s | 122 | 1,180 / 497 MB |
| 7-Zip -mx9 | 228,269,559 | 87.81 % | 23.473 / 23.473 s | 11 | 3.123 / 3.123 s | 83 | 2,623 / 496 MB |
<!-- end -->

## A large folder whose files have much in common

The folder of a Rust project with all that the compiler had left there: libraries, programs, debug information and caches, many of them twice or three times in different versions. Up to version 1.4 this was another folder,
with 7.3 GB.

<!-- numbers: bigfolder -->
**5,877,528,450 bytes in 10,061 files**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 1,210,334,459 | 20.59 % | 3.192 / 7.460 s | 1,841 | 5.252 / 5.555 s | 1,119 | 2,344 / 1,487 MB |
| **Furl -2** (default) | 784,614,264 | 13.35 % | 11.829 / 11.937 s | 497 | 6.671 / 6.733 s | 881 | 2,314 / 3,015 MB |
| Furl -3 | 763,682,998 | 12.99 % | 22.257 / 22.257 s | 264 | 6.981 / 6.981 s | 842 | 3,835 / 2,622 MB |
| tar + zstd (default, -3) | 1,679,875,362 | 28.58 % | 8.857 / 8.932 s | 664 | 20.002 / 20.609 s | 294 | 110 / 16 MB |
| tar + zstd -T0 | 1,679,875,362 | 28.58 % | 8.882 / 8.896 s | 662 | 17.280 / 18.796 s | 340 | 173 / 16 MB |
| tar + zstd -1 | 1,882,642,992 | 32.03 % | 8.169 / 8.181 s | 719 | 18.585 / 19.455 s | 316 | 37 / 15 MB |
| tar + zstd -19 -T0 | 1,303,412,280 | 22.18 % | 179.436 / 179.436 s | 33 | 19.893 / 19.893 s | 295 | 1,720 / 23 MB |
| 7-Zip (default, -mx5) | 1,082,219,957 | 18.41 % | 116.902 / 116.902 s | 50 | 21.785 / 21.785 s | 270 | 6,197 / 3,938 MB |
| 7-Zip -mx9 | 947,484,462 | 16.12 % | 231.107 / 231.107 s | 25 | 23.934 / 23.934 s | 246 | 16,568 / 6,654 MB |
<!-- end -->

zstd can look farther back when told to: `-19 --long=31` makes 948,107,237 bytes of the tar file, in 314 s (measured with version 1.3.0 of Furl, on the PC with 16 cores).

## Single files

### Silesia, one tar file

<!-- numbers: silesia.tar -->
**211,948,032 bytes**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 57,500,354 | 27.13 % | 0.141 / 0.147 s | 1,503 | 0.088 / 0.089 s | 2,409 | 212 / 281 MB |
| **Furl -2** (default) | 48,050,559 | 22.67 % | 0.289 / 0.303 s | 733 | 0.181 / 0.185 s | 1,171 | 470 / 465 MB |
| Furl -3 | 42,358,830 | 19.99 % | 1.285 / 1.306 s | 165 | 0.327 / 0.331 s | 648 | 1,404 / 930 MB |
| zstd (default, -3) | 66,218,492 | 31.24 % | 0.279 / 0.349 s | 760 | 0.215 / 0.217 s | 986 | 99 / 11 MB |
| zstd -T0 | 66,218,492 | 31.24 % | 0.188 / 0.198 s | 1,127 | 0.215 / 0.219 s | 986 | 195 / 11 MB |
| zstd -1 | 73,292,293 | 34.58 % | 0.143 / 0.144 s | 1,482 | 0.186 / 0.187 s | 1,140 | 34 / 9 MB |
| zstd -19 -T0 | 52,849,006 | 24.93 % | 21.137 / 21.137 s | 10 | 0.259 / 0.259 s | 818 | 868 / 17 MB |
| 7-Zip (default, -mx5) | 49,610,026 | 23.41 % | 25.155 / 25.155 s | 8 | 1.069 / 1.069 s | 198 | 953 / 270 MB |
| 7-Zip -mx9 | 48,690,074 | 22.97 % | 54.178 / 54.178 s | 4 | 1.613 / 1.613 s | 131 | 2,191 / 268 MB |
<!-- end -->

### The three folders from above as tar files

All programs get the same ones.

**Python's source code**

<!-- numbers: py.tar -->
**104,684,032 bytes**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 24,701,818 | 23.60 % | 0.069 / 0.071 s | 1,517 | 0.046 / 0.047 s | 2,276 | 128 / 161 MB |
| **Furl -2** (default) | 22,093,101 | 21.10 % | 0.174 / 0.176 s | 602 | 0.096 / 0.099 s | 1,090 | 423 / 257 MB |
| Furl -3 | 17,844,322 | 17.05 % | 1.063 / 1.069 s | 98 | 0.199 / 0.202 s | 526 | 912 / 682 MB |
| zstd (default, -3) | 26,524,475 | 25.34 % | 0.126 / 0.129 s | 831 | 0.099 / 0.100 s | 1,057 | 87 / 11 MB |
| zstd -T0 | 26,524,475 | 25.34 % | 0.081 / 0.085 s | 1,292 | 0.099 / 0.101 s | 1,057 | 147 / 11 MB |
| zstd -1 | 28,483,538 | 27.21 % | 0.073 / 0.075 s | 1,434 | 0.088 / 0.089 s | 1,190 | 31 / 9 MB |
| zstd -19 -T0 | 21,076,456 | 20.13 % | 13.545 / 13.545 s | 8 | 0.100 / 0.100 s | 1,047 | 474 / 17 MB |
| 7-Zip (default, -mx5) | 20,655,666 | 19.73 % | 17.686 / 17.686 s | 6 | 0.623 / 0.623 s | 168 | 402 / 133 MB |
| 7-Zip -mx9 | 20,099,252 | 19.20 % | 21.891 / 21.891 s | 5 | 0.625 / 0.625 s | 167 | 1,091 / 133 MB |
<!-- end -->

**Windows programs**

<!-- numbers: x64.tar -->
**72,146,432 bytes**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 20,918,540 | 28.99 % | 0.095 / 0.096 s | 759 | 0.063 / 0.065 s | 1,145 | 204 / 175 MB |
| **Furl -2** (default) | 19,856,958 | 27.52 % | 0.122 / 0.125 s | 591 | 0.084 / 0.084 s | 859 | 234 / 254 MB |
| Furl -3 | 17,486,338 | 24.24 % | 0.464 / 0.486 s | 155 | 0.105 / 0.108 s | 687 | 679 / 308 MB |
| zstd (default, -3) | 31,680,151 | 43.91 % | 0.110 / 0.113 s | 656 | 0.091 / 0.092 s | 793 | 97 / 11 MB |
| zstd -T0 | 31,680,151 | 43.91 % | 0.077 / 0.080 s | 937 | 0.091 / 0.092 s | 793 | 122 / 11 MB |
| zstd -1 | 35,558,194 | 49.29 % | 0.062 / 0.064 s | 1,164 | 0.082 / 0.083 s | 880 | 32 / 9 MB |
| zstd -19 -T0 | 25,517,682 | 35.37 % | 13.860 / 13.860 s | 5 | 0.118 / 0.118 s | 611 | 361 / 17 MB |
| 7-Zip (default, -mx5) | 23,856,956 | 33.07 % | 16.310 / 16.310 s | 4 | 0.741 / 0.741 s | 97 | 402 / 104 MB |
| 7-Zip -mx9 | 23,603,602 | 32.72 % | 17.819 / 17.819 s | 4 | 0.754 / 0.754 s | 96 | 798 / 104 MB |
<!-- end -->

**Sounds and photographs**

<!-- numbers: media.tar -->
**49,899,520 bytes**

| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |
|---|---:|---:|---:|---:|---:|---:|---:|
| Furl -1 | 30,422,691 | 60.97 % | 0.065 / 0.067 s | 768 | 0.053 / 0.054 s | 942 | 157 / 145 MB |
| **Furl -2** (default) | 30,339,424 | 60.80 % | 0.071 / 0.073 s | 703 | 0.054 / 0.055 s | 924 | 131 / 138 MB |
| Furl -3 | 23,277,348 | 46.65 % | 0.490 / 0.497 s | 102 | 0.297 / 0.303 s | 168 | 419 / 187 MB |
| zstd (default, -3) | 41,576,626 | 83.32 % | 0.073 / 0.077 s | 684 | 0.047 / 0.048 s | 1,062 | 100 / 11 MB |
| zstd -T0 | 41,576,626 | 83.32 % | 0.064 / 0.065 s | 780 | 0.047 / 0.048 s | 1,062 | 107 / 11 MB |
| zstd -1 | 42,045,933 | 84.26 % | 0.040 / 0.041 s | 1,247 | 0.044 / 0.044 s | 1,134 | 35 / 9 MB |
| zstd -19 -T0 | 39,444,821 | 79.05 % | 8.051 / 8.051 s | 6 | 0.072 / 0.072 s | 693 | 268 / 17 MB |
| 7-Zip (default, -mx5) | 35,894,897 | 71.93 % | 4.440 / 4.440 s | 11 | 0.820 / 0.820 s | 61 | 400 / 94 MB |
| 7-Zip -mx9 | 35,877,977 | 71.90 % | 4.818 / 4.818 s | 10 | 0.824 / 0.824 s | 61 | 531 / 94 MB |
<!-- end -->

## Everyday folders

Smaller collections of one kind of files each, taken from the software on this PC; sizes in bytes. The columns with a percentage say how
much smaller (or larger) Furl's archive is than that of 7-Zip at its strongest setting, the last two compare the times of `-2` with those of tar
and zstd at its default. Best of five runs.

| | files | bytes | Furl -1 | Furl -2 | Furl -3 | 7-Zip -mx9 | -2 | -3 | pack: Furl / zstd | unpack: Furl / zstd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C# and PowerShell | 559 | 6,174,090 | 791,891 | 686,708 | 679,533 | 720,505 | 4.7 % smaller | 5.7 % smaller | 0.10 / 0.13 s | 0.34 / 0.51 s |
| CSS | 363 | 10,039,343 | 394,985 | 321,902 | 318,438 | 329,521 | 2.3 % smaller | 3.4 % smaller | 0.09 / 0.07 s | 0.12 / 0.22 s |
| JavaScript | 1,022 | 30,153,455 | 6,701,728 | 5,536,178 | 5,502,824 | 5,520,559 | 0.3 % larger | 0.3 % smaller | 0.19 / 0.15 s | 0.32 / 0.50 s |
| Text and Markdown | 2,998 | 12,072,386 | 2,373,258 | 2,099,358 | 2,081,816 | 2,151,864 | 2.4 % smaller | 3.3 % smaller | 0.16 / 0.31 s | 0.62 / 1.31 s |
| JSON | 513 | 12,019,843 | 1,704,183 | 1,369,951 | 1,354,794 | 1,389,667 | 1.4 % smaller | 2.5 % smaller | 0.11 s | 0.24 s |
| HTML | 755 | 15,022,991 | 2,011,264 | 1,686,860 | 1,667,604 | 1,765,796 | 4.5 % smaller | 5.6 % smaller | 0.13 / 0.13 s | 0.22 / 0.43 s |
| XML | 178 | 21,171,105 | 1,455,507 | 1,063,382 | 1,063,432 | 1,177,906 | 9.7 % smaller | 9.7 % smaller | 0.10 / 0.06 s | 0.09 / 0.14 s |
| C headers | 3,306 | 59,766,132 | 5,246,177 | 4,231,669 | 4,187,345 | 4,467,548 | 5.3 % smaller | 6.3 % smaller | 0.23 / 0.41 s | 0.84 / 1.70 s |
| Python | 1,229 | 20,045,051 | 3,579,970 | 3,089,207 | 3,050,953 | 3,166,312 | 2.4 % smaller | 3.6 % smaller | 0.15 / 0.15 s | 0.26 / 0.62 s |
| SVG | 1,030 | 6,000,020 | 1,535,727 | 1,326,081 | 1,313,260 | 1,318,530 | 0.6 % larger | 0.4 % smaller | 0.11 / 0.14 s | 0.26 / 0.49 s |
| Libraries (DLL) | 31 | 43,402,360 | 9,828,418 | 8,816,124 | 7,612,257 | 9,054,606 | 2.6 % smaller | 15.9 % smaller | 0.11 / 0.10 s | 0.07 / 0.09 s |

All together, `-2` is 2.7 % smaller than 7-Zip and `-3` 7.2 %. The `tar.exe` of Windows gives up on the JSON files: some of their names are Czech,
Chinese and Korean.

## Other settings of 7-Zip

The sizes of 7-Zip were measured along with version 1.1.0, those of Furl are the ones of 1.5.0.
7-Zip can also use PPMd, which is made for text (`-m0=PPMd:o=32:mem=1g`, the best of the three settings tried except for the
programs, where it was `-m0=PPMd -mx9`):

| | 7-Zip -mx9 | 7-Zip PPMd | Furl -2 | Furl -3 |
|---|---:|---:|---:|---:|
| Silesia | 48,689,328 | 47,850,455 | 48,050,559 | 42,358,826 |
| Python source | 20,006,930 | 20,158,009 | 18,114,464 | 17,543,978 |
| Windows programs | 20,496,189 | 21,683,952 | 19,791,207 | 17,486,244 |

On folders with only one kind of file it can be ahead of Furl by more, above all for XML, C headers and HTML.

## Archives of other kinds

The same 212 MB (the twelve files of Silesia) with `bench/formats.py`, best of three runs. The library that Furl uses for them has one thread for most
methods; Furl cuts the data into parts, has them packed side by side and joins the results to ordinary archives.

| | size | pack | MB/s | test | MB/s |
|---|---:|---:|---:|---:|---:|
| ZIP, Furl fast | 75,939,867 | 0.41 s | 522 | 0.15 s | 1,404 |
| ZIP, Furl balanced | 68,279,371 | 0.73 s | 291 | 0.15 s | 1,441 |
| ZIP, Furl maximum | 67,718,452 | 1.40 s | 151 | 0.14 s | 1,499 |
| 7z, Furl fast | 58,798,259 | 1.55 s | 137 | 0.18 s | 1,157 |
| 7z, Furl balanced | 49,639,402 | 9.50 s | 22 | 0.24 s | 886 |
| 7z, Furl maximum | 48,848,201 | 33.54 s | 6 | 0.59 s | 360 |
| TAR.GZ, Furl fast | 75,955,756 | 0.45 s | 466 | 0.97 s | 219 |
| TAR.GZ, Furl balanced | 68,306,735 | 0.78 s | 271 | 0.91 s | 232 |
| TAR.GZ, Furl maximum | 67,745,306 | 1.50 s | 141 | 0.90 s | 235 |
| TAR.XZ, Furl fast | 58,801,268 | 1.41 s | 150 | 0.36 s | 588 |
| TAR.XZ, Furl balanced | 49,654,880 | 9.47 s | 22 | 0.48 s | 446 |
| TAR.XZ, Furl maximum | 48,844,136 | 33.43 s | 6 | 1.19 s | 178 |
| TAR.ZST, Furl fast | 66,217,119 | 0.21 s | 1,027 | 0.48 s | 437 |
| TAR.ZST, Furl balanced | 59,184,716 | 0.80 s | 264 | 0.45 s | 467 |
| TAR.ZST, Furl maximum | 54,235,916 | 13.51 s | 16 | 0.45 s | 466 |
| TAR.BZ2, Furl fast | 60,532,010 | 1.08 s | 197 | 3.33 s | 64 |
| TAR.BZ2, Furl balanced | 54,614,113 | 1.34 s | 159 | 4.32 s | 49 |
| TAR.BZ2, Furl maximum | 54,614,113 | 1.35 s | 157 | 4.31 s | 49 |
| ZIP, 7-Zip -mx1 | 70,252,349 | 0.86 s | 248 | 0.84 s | 252 |
| ZIP, 7-Zip -mx5 | 65,636,292 | 4.27 s | 50 | 0.81 s | 261 |
| ZIP, 7-Zip -mx9 | 64,727,105 | 29.17 s | 7 | 0.81 s | 262 |
| 7z, 7-Zip -mx1 | 59,126,532 | 0.62 s | 341 | 0.17 s | 1,261 |
| 7z, 7-Zip -mx5 | 49,597,369 | 22.83 s | 9 | 0.96 s | 220 |
| 7z, 7-Zip -mx9 | 48,688,198 | 49.17 s | 4 | 1.45 s | 147 |

The ZIP files are 4 % larger than those of 7-Zip, which searches harder.

## How to repeat this

```
python tools/benchlock.py --limit 3000 -- python bench/compare.py -n 9 --zstd path\to\zstd.exe --json docs/benchmarks.json silesia.tar folder...
python bench/chart.py
python tools/benchlock.py --limit 3000 -- python bench/formats.py folder
```

Silesia is the usual [corpus](https://sun.aei.polsl.pl/~sdeor/index.php?page=silesia) as one tar file. The Python source is the
source tree of Python 3.12.4 (4,498 files). The packages are what a developer's PC had in its caches, chosen by a hash of their names. The Windows programs are 7 files: `7z.dll`, `KernelBase.dll`,
`Windows.UI.Xaml.dll`, `d3d11.dll`, `mshtml.dll`, `ntoskrnl.exe`, `shell32.dll`. Media are 70 sounds without compression and 36
photographs in JPEG. Other data gives other results; pictures, sound and video that are compressed already hardly shrink with any
of them.
