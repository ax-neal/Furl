# Furl compression dream sheet

**Can we get close to paq8px sizes while packing and unpacking at hundreds of MB/s, with less memory than Furl uses today?**

**Current levels on `experimental`.** Maximum (`-3`) uses LZ and block sorting for text. Ultra (`-4`) also considers context mixing.
That option can make text smaller and slower to extract. See the [roadmap](ROADMAP.md#next-research-and-development-tasks) for the next trials.

## What we would like to see

Compare Fast, Balanced and Maximum with the same level on an unchanged build of `dev`. Compare Ultra with Maximum on the same experimental build.
Measure size, time and peak RAM separately for packing and extraction. The [published benchmarks](BENCHMARKS.md) give historical context.

| Level | Smaller archives | Less peak RAM | What to protect |
|---|---:|---:|---|
| Fast `-1` | Keep its lead | Take shared savings | Beat default zstd on size and both times. Keep expensive probes out. |
| Balanced `-2` | 3–5% | 25–40% | Beat 7-Zip `-mx9` on size and match or beat default zstd on both times. |
| Maximum `-3` | 8–12% | 30–50% | Keep extraction quick while extending the size lead over 7-Zip. |
| Ultra `-4` | Beat Maximum on structured text | Track both peaks | Report the extra packing and extraction time alongside the size saving. |

**The long shot for Ultra.** Aim for a median size gap to PAQ8px of at most 15%, then 10%, at 200 MB/s or more in each direction on 16 cores.
This cycle, benchmark CompressionAlgo on identical inputs. Use published PAQ8px results as background only. Report each file, the worst loss and the median.

Why the median? [CompressionAlgo's 100 comparable samples](https://github.com/Dizzident/CompressionAlgo/blob/main/prototype/results/WIDE.md#against-paq8px)
were just 0.6% larger in total than paq8px `-9L`, but the median was 12.5% larger. On [13 whole files](https://github.com/Dizzident/CompressionAlgo/blob/main/prototype/FINDINGS.md#whole-files-not-slices)
against `-8`, the star catalogue was 44.5% smaller and the Samba sources 60.5% larger. Those are the other project's results. Borrow ideas and write our own code and tables.

## Where this stands (27 December 2026)

**Historical results before Ultra.** In these trials, experimental `-3` included the text mixer. That option has since moved to `-4`.
The [results](#results) cover 12 datasets, five runs per build and 32 threads. They predate the four-level comparison.

| | smaller or larger | time to pack | time to unpack | peak RAM to pack | to unpack |
|---|---|---|---|---|---|
| Fast `-1` | -6 to 0, half of them 0 or smaller | -8 to +3, half of them +0.5 or less | -5 to +6, half of them +2 or less | -7 to +8, half of them -0.1 or less | -15 to +2, half of them -5 or less |
| Balanced `-2` | -6 to +0.1, half of them -0.3 or smaller | -2 to +5, half of them +1 or less | -8 to +7, half of them +2 or less | -41 to +2, half of them -1 or less | -12 to +1, half of them -4 or less |
| Maximum `-3` | -14 to 0, half of them -4 or smaller | -12 to +48, half of them +19 or less | -12 to +233, half of them +41 or less | -53 to -12, half of them -42 or less | -34 to 0, half of them -20 or less |

- **Maximum before the split** made the Python and Go archives 11–14% smaller. The mixer also made extraction slower, particularly on machines with fewer cores.
  That tradeoff led to [separate Maximum and Ultra levels](ROADMAP.md#decisions). See the [mixer measurements](RESEARCH.md#mixing-contexts-for-text).
- **Balanced** gets 6 % smaller for Silesia, which is more than the 3 to 5 % above, but only 1 to 1.5 % for folders of source code and for programs, and hardly at all for packed files, photographs and sound. Programs take 3 to 6 % longer to pack (repeated 21 times), which leaves them ahead of zstd; all else takes as long as before, give or take a few milliseconds. Memory falls by up to 40 % for folders of small files; for large files 32 threads need
  what 32 blocks need.
- **Fast** gets up to 6 % smaller, too. At first `go.tar` took 13 % longer to pack there, because everything waited for trials that this level does not need. Now it takes as long as before, and programs 2 to 4 % longer (21 runs).
- The comparison with paq8px has not been made.

## First trials

### 1. Give the match finder one less buffer

- [x] **Pack with less memory.** Done, and more than that. The lists were the smaller part: most of it were the samples of the whole stream and blocks that nobody needed any more. Long streams are searched in several passes, what is found is kept in fewer bytes and merged right into the parser's buffer,
  and memory that waits too long goes back to the system. Same matches, same archives. [Numbers](RESEARCH.md#less-memory-27-december).

### 2. Let go of earlier bytes as soon as the last copy is made

- [x] **Unpack with less memory.** Replayed from the index of a large build folder: 177 MB are kept at most, 115 if every range went by itself, of 1.5 GB in all. Left out. The recycler has taken that run from 2,146 to 1,517 MB.

### 3. Find the unit hidden in a column of floats

- [x] Done, as a codec for all kinds of tables (`codec/columns`): `sao` 2.08 instead of 4.24 MB, less than half, and in less time. GPS tracks, prices and readings of instruments get 20 to 60 % smaller, tables of cameras and textures of games up to 28 and 14 %. No set gets larger, and it is quick enough for all levels.
  [How it works, and what kept it out of programs](RESEARCH.md#tables-of-numbers).

## What was on `experimental` already

| Trial | Question | Answer |
|---|---|---|
| Text mixing (now Ultra) | Did the 5% margin pay? | Raising the margin saved little time for the size lost. In the original trials, extraction took up to three times as long with four threads. |
| Undo PNG line filters at `-3` | Do related pictures still benefit? What time does it take? | `py` 1.0% smaller, nothing larger, `-1` and `-2` unchanged. 6% more time to pack, none to unpack |
| Warm starts and record positions in LZ | Each by itself? | Models that count what they have seen replaced the warm start: LZ blocks 0.7% smaller, small ones up to 3.5%. Positions in records save up to 0.14% and cost nothing |

The format has its version 5, released decoders are untouched, and the fuzzer knows all new codecs. `fuzz --seed 3 --only versions --case 570` was a damaged list of files and is corrected.

## Two bigger bets

**Can LZ and the mixer share a block?** No. Copies from other blocks could save 2.8 to 3.6% of the mixed text at most, before positions and lengths are paid for.

**Can Balanced choose almost as well as an exhaustive search?** It does already: perfect choices would save 0.04% at `-2`. At `-3` it was 0.27%, nearly all of it in tables of a database, which are recognised now.

## More ideas

| Idea | What came of it |
|---|---|
| Reuse memory between stages | Done: steps of a task use the same memory, and working memory ends with the step that needs it. 20 to 35% less at `-3` |
| Skip duplicate DEFLATE work | Counted: 5% of the packed bytes in one set of packages, 0.4% in the other. [Too little](RESEARCH.md#tables-of-numbers) to be worth it |
| A second look at a bad choice | Done for tables and for text at `-3`: small trials first, a larger one only where two ways are close. 6 to 12% less time to pack, same sizes |
| Repeated fields in tables | Columns: done, see above. Tables whose rows come again go to LZ where it sees everything: two to three times smaller at `-2` than before, as small as before at `-3`. Rows with the same key: not tried |
| Cheaper predictions on text | Counted: 87 ns for a byte, half of it for one byte in four. Leaving out any context or table costs more than it saves |
| Repeats across a source TAR | Another order of the files in it changes the size by less than 1% at `-2`. Small blocks are what costs, 19% against a folder with the same files |
| Contexts made for programs at `-4` | Done, as a codec of its own: 5 to 9 % smaller for large programs, 10 to 35 % for Java classes, programs for phones and databases. Unpacking takes many times as long as with LZ, but 212 MB of Silesia still take a second. [How, and what did not help](RESEARCH.md#programs-and-records-bit-by-bit) |
| A better coder behind the sort at `-4` | Done: eight opinions for every bit, 4.4 % smaller on average, 2 % for Dickens and 2.5 % for Webster. [How](RESEARCH.md#a-coder-that-weighs-27-december) |
| Calls in programs for ARM64 | Done, at all levels: 5 to 6.6 % smaller, for hardly any time. [Numbers](RESEARCH.md#calls-in-programs-for-arm64-27-december) |
| Fewer page faults | Done, in another way than planned: Furl asked Windows for pages of 64 KB, which cost it up to a third of the time when hardly any memory was free, and next to nothing otherwise. [What it was](RESEARCH.md#what-the-system-takes-27-december). Buffers that threads use again have not been tried |
| Fill the threads at `-2` | Done: 4 to 11 % less time to pack, up to 15 % for single files of text, same sizes. Trials first, some threads kept free, better estimates, half the sample for text. On eight sets the level is ahead of zstd or within 4 % of it now, but for a small folder of XML. [What it was](RESEARCH.md#where-balanced-lost-its-time-28-december) |
| Ultra packs what it needs only once | Done in a simpler way: the normal search instead of the thorough one, 3 to 10 % less time. And half the sample for text, another 5 to 37 % |
| The coder that weighs at `-3` | No: 1.3 to 4.4 % smaller, but unpacking takes two to four times as long |
| The text mixer asks less | No: 0.12 % in the real codec, 0.30 with tables of its own, instead of 1.3 in the test bench |
| Begin with typical text in mind | No: 4 to 6 % for texts of 200 KB, less than 1 % from a megabyte on, and 16 KB more in every program |
| Small folders of text | Done: up to 2 MB go all ways at the same time, and the shortest counts. Up to 6 % smaller, up to 20 % quicker, never larger. [What was wrong with samples](RESEARCH.md#little-text-goes-all-ways-28-december) |
| Bytes that stand as letters | Done, from Balanced on: base64 and hexadecimal numbers become bytes again, and what is packed in there is opened. A mailbox with attachments gets 19 to 37 % smaller, SVG drawings 12 to 18 %. [How](RESEARCH.md#bytes-that-stand-as-letters-28-december). Left: letters inside of something that is packed |
| Pictures in GIF files | Done, from Balanced on: 23 % smaller there, 31 at Maximum and 38 at Ultra. [How](RESEARCH.md#pictures-in-gif-files-28-december) |
| A lighter mixer for few cores | No: a fifth less time is not what is missing there, it still takes twice as long as without |
| Lines that are filled | No: 2.5 to 3 % for books, but 0.5 to 1 for documentation, and the limit was 1 |
| Faster verification | Done: 85 instead of 112 s for the same 373 tests, by giving each program half of the processors. [Numbers](RESEARCH.md#looking-for-mistakes) |

**Still open, or new:**

| Idea | First comparison | Reason to stop |
|---|---|---|
| Textures of games (DDS, BC1 to BC7) | Colours and indices of a block told from the blocks to the left and above, against LZ. Columns alone save 1% of such files on average, with up to 14% for some | Few people pack them unpacked, or the gain stays below 10% |
| Numbers told from another field of the same record | Highest and lowest price from the last one, end from beginning. Try on made-up and real tables | Trying more pairs costs more time than tables are worth |
| Fewer, larger sorts at `-2` for large files | 3-byte positions for blocks of 2 MB | Sorting takes longer |
| Single files full of text at `-2` | 5 to 50 MB take 1.3 to 3 times as long to pack as with zstd, for archives that are a third to a half smaller | A fifth of a second at most, and there is nothing to be had without giving up size |
| Programs' predictor for text at `-4` | `foretell` beats the text mixer for some: JavaScript and CSS 3.1 % smaller, XML 1.6, HTML 1.3, C# and PowerShell 1.2. In general the mixer is 2 to 4 % ahead, and nothing tells beforehand but a trial of both | The trial takes longer than 1 % is worth |
| Letters inside of something packed | Base64 in a ZIP file or an Office document stays as it is. Needs a second list of notes in the index | Fewer than one set in a hundred has any |
| Large mailboxes at `-2` | Runs of letters are only opened up to 16 MB and an eighth of the files. A mailbox of a gigabyte is all letters | Time to pack, against zstd |
| Matches in what is nearly noise | Floating-point numbers get 0.3 to 0.6 % smaller without any match. Prices from what literals really cost would say so | It costs time for everything else |
| Small files that are about the same thing in other formats | [Genomes and maps](RESEARCH.md#eleven-more-kinds-of-files-28-december): 7-Zip makes more of what four files have in common, and `-3` gets nothing out of three files where `-2` gets 5 % | The gain stays below 3 % for folders of small files, or other sets get larger |
| Parquet | `-3` gets 12 % less than `-2` out of a file full of numbers, and 7-Zip is between them. Find out which of its ways does that, and whether `-2` can afford it | The gain at `-2` stays below 5 % |
| Get more out of a damaged archive | One flipped byte: to extract everything gives 59 of 559 files, to name them one by one 436. Go on behind the damage | Nobody can tell any more which files are whole |

## How to judge a trial

1. Record both commits, build profile, inputs, disk, processor and thread count. Change one thing. Use the [tuning sets](../bench/sets.json) to choose.
   Reserve the check sets until the choice is fixed. If a set already influenced the design, find a fresh one.
2. Use the [measurement tools](DEVELOPMENT.md#measuring). Replay recorded blocks for codec changes. Re-record after a change to selection or transforms.
   Alternate old and new builds under `tools/benchlock.py`. Time both directions with `quick` or release builds. Repeat close calls and report the spread.
3. Compare whole archive bytes, median pack and unpack times and both memory peaks for **each** set. A difference within the noise is unresolved.
   For memory-only changes, compare the archive bytes themselves. A win on one set cannot hide a regression on another.
4. Extract to disk and compare every byte. Check old archives, more than one group, updates, versions, cancellation, refused memory and damaged input.
   Require identical archives across thread counts. Follow the [test guide](DEVELOPMENT.md#testing) and fuzz changes to readers.
5. Record the decision in [RESEARCH.md](RESEARCH.md), including ideas left out. Use one row per set, with each pair in old / new order. `bench/trial.py` does steps 2 to 4 for whole archives and prints such rows.

## Results

These rows retain the original level numbers. The experimental `-3` build used here could select text mixing. Neither current level has been measured in this table.

All trials together, 27 December 2026: `dev` at 04d14f4 and `experimental` at 9d7b170, profile `quick`, Ryzen 9 5950X with 32 threads, Windows 11, data and archives on a RAM disk, middle of five runs. What each part brought stands in [RESEARCH.md](RESEARCH.md). For memory see `bench/trial.py`: the most that was in use, with the
parts of files that are mapped.

| Set and level | Archive B | Pack s | Unpack s | Peak pack MB | Peak unpack MB | Byte check |
|---|---:|---:|---:|---:|---:|---|
| silesia.tar `-1` | 57,500,356 / 54,220,842 | 0.119 / 0.121 | 0.068 / 0.072 | 249 / 254 | 300 / 286 | good / good |
| silesia.tar `-2` | 48,050,559 / 45,203,244 | 0.243 / 0.243 | 0.148 / 0.150 | 585 / 575 | 497 / 462 | good / good |
| silesia.tar `-3` | 42,358,826 / 38,434,052 | 1.083 / 1.329 | 0.258 / 0.500 | 1,582 / 961 | 914 / 721 | good / good |
| py `-1` | 22,592,402 / 22,012,513 | 0.133 / 0.122 | 0.311 / 0.312 | 299 / 309 | 305 / 308 | good / good |
| py `-2` | 18,114,462 / 17,856,610 | 0.551 / 0.542 | 0.390 / 0.359 | 816 / 511 | 446 / 452 | good / good |
| py `-3` | 17,543,976 / 15,130,006 | 0.808 / 1.171 | 0.424 / 0.740 | 1,011 / 616 | 602 / 457 | good / good |
| py.tar `-1` | 24,701,818 / 24,701,840 | 0.064 / 0.064 | 0.041 / 0.039 | 155 / 156 | 173 / 170 | good / good |
| py.tar `-2` | 22,093,101 / 22,066,272 | 0.148 / 0.148 | 0.090 / 0.092 | 505 / 502 | 285 / 251 | good / good |
| py.tar `-3` | 17,844,322 / 15,460,842 | 0.919 / 1.283 | 0.191 / 0.543 | 967 / 679 | 712 / 540 | good / good |
| x64 `-1` | 20,829,658 / 20,829,677 | 0.097 / 0.100 | 0.064 / 0.065 | 357 / 333 | 277 / 266 | good / good |
| x64 `-2` | 19,791,207 / 19,485,474 | 0.124 / 0.128 | 0.078 / 0.080 | 384 / 386 | 352 / 345 | good / good |
| x64 `-3` | 17,486,244 / 17,365,558 | 0.445 / 0.393 | 0.102 / 0.090 | 738 / 405 | 373 / 331 | good / good |
| x64.tar `-1` | 20,918,540 / 20,918,552 | 0.086 / 0.087 | 0.053 / 0.056 | 256 / 239 | 201 / 190 | good / good |
| x64.tar `-2` | 19,856,956 / 19,554,868 | 0.106 / 0.106 | 0.075 / 0.075 | 300 / 305 | 292 / 278 | good / good |
| x64.tar `-3` | 17,486,338 / 17,378,768 | 0.426 / 0.409 | 0.096 / 0.085 | 728 / 401 | 320 / 314 | good / good |
| media `-1` | 30,254,210 / 30,254,234 | 0.061 / 0.061 | 0.051 / 0.053 | 227 / 217 | 152 / 137 | good / good |
| media `-2` | 30,228,208 / 30,219,552 | 0.068 / 0.070 | 0.053 / 0.054 | 204 / 207 | 153 / 141 | good / good |
| media `-3` | 23,274,967 / 23,274,825 | 0.428 / 0.430 | 0.271 / 0.267 | 431 / 324 | 188 / 187 | good / good |
| media.tar `-1` | 30,422,691 / 30,422,711 | 0.057 / 0.058 | 0.045 / 0.044 | 179 / 179 | 157 / 134 | good / good |
| media.tar `-2` | 30,339,426 / 30,320,412 | 0.062 / 0.064 | 0.046 / 0.047 | 180 / 175 | 155 / 142 | good / good |
| media.tar `-3` | 23,277,348 / 23,277,122 | 0.430 / 0.435 | 0.273 / 0.270 | 500 / 326 | 201 / 201 | good / good |
| packages `-1` | 231,835,751 / 231,835,831 | 0.218 / 0.219 | 0.137 / 0.142 | 632 / 656 | 546 / 513 | good / good |
| packages `-2` | 219,811,371 / 219,665,175 | 0.460 / 0.459 | 0.280 / 0.286 | 993 / 971 | 823 / 803 | good / good |
| packages `-3` | 110,073,868 / 105,598,555 | 5.329 / 6.141 | 1.618 / 2.548 | 3,139 / 1,716 | 1,846 / 1,495 | good / good |
| go `-1` | 23,622,204 / 22,952,542 | 0.200 / 0.201 | 0.786 / 0.754 | 381 / 380 | 383 / 390 | good / good |
| go `-2` | 20,002,420 / 19,737,618 | 0.610 / 0.623 | 0.847 / 0.811 | 966 / 571 | 469 / 463 | good / good |
| go `-3` | 19,863,908 / 17,503,796 | 0.899 / 1.151 | 0.881 / 1.100 | 1,020 / 529 | 536 / 355 | good / good |
| go.tar `-1` | 27,228,223 / 27,201,277 | 0.092 / 0.087 | 0.050 / 0.051 | 324 / 320 | 229 / 216 | good / good |
| go.tar `-2` | 23,914,728 / 23,804,163 | 0.175 / 0.184 | 0.111 / 0.115 | 677 / 674 | 388 / 349 | good / good |
| go.tar `-3` | 20,327,883 / 18,076,614 | 0.856 / 1.264 | 0.166 / 0.553 | 1,077 / 561 | 678 / 494 | good / good |
| packages2 `-1` | 107,778,713 / 107,778,736 | 0.122 / 0.123 | 0.077 / 0.081 | 424 / 457 | 326 / 319 | good / good |
| packages2 `-2` | 103,663,429 / 103,590,291 | 0.212 / 0.217 | 0.124 / 0.127 | 643 / 647 | 466 / 459 | good / good |
| packages2 `-3` | 63,129,124 / 60,392,400 | 2.517 / 3.356 | 0.811 / 1.277 | 2,888 / 1,353 | 1,491 / 1,132 | good / good |
| photos2 `-1` | 37,928,720 / 37,928,740 | 0.050 / 0.049 | 0.040 / 0.041 | 197 / 195 | 143 / 135 | good / good |
| photos2 `-2` | 37,855,194 / 37,875,252 | 0.060 / 0.060 | 0.043 / 0.046 | 211 / 200 | 149 / 143 | good / good |
| photos2 `-3` | 30,116,323 / 30,115,817 | 0.450 / 0.453 | 0.262 / 0.261 | 288 / 252 | 184 / 181 | good / good |
