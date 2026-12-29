"""Makes the graphs, sentences and tables with numbers in README.md and docs/BENCHMARKS*.md, and the tables of docs/DREAM-SHEET.md, out of what was measured.

    python bench/evidence.py        docs/images/*.svg, docs/BENCHMARKS-KINDS.md, docs/BENCHMARKS-PUBLIC.md, and what stands between "<!-- evidence: NAME -->" and "<!-- end -->" in the other pages

It takes docs/benchmarks.json (our own sets), docs/benchmarks-public.json (the public sets of bench/public.py), docs/benchmarks-threads.json (some of them with one thread and with four), all three from bench/compare.py --json, and
docs/benchmarks-kinds.json: for each folder with one kind of files the size that every program makes of it. Each set counts the same in a mean, however large it is, and all means are geometric ones of proportions. Ultra appears as soon as
all of a kind of numbers have it ("Furl -4"). Graphs come first on every page, and tables are folded away: people want to see, and some want to check.
"""
import json, math, os, re, sys

import behind, chart

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
# what the methods were chosen with, and what only came afterwards or was only used to confirm what had been chosen
MADE_WITH = ["py", "silesia.tar", "packages", "x64", "media", "bigfolder"]
CONFIRMED = ["go", "packages2", "photos2", "everyday-wav", "bigfolder2"]
LATER = ["wide", "blind"]
OWN = {
    "silesia.tar": ("Silesia, one large file", "the well-known mixture of texts, tables, programs and pictures as one TAR file"),
    "py": ("Python's source code", "of version 3.12.4"),
    "packages": ("Packages", "60 for .NET, 119 for Java and 213 for Rust: ZIP and GZIP files, which Furl opens and makes again"),
    "x64": ("Windows programs", "7z.dll, KernelBase.dll, Windows.UI.Xaml.dll, d3d11.dll, mshtml.dll, ntoskrnl.exe and shell32.dll"),
    "media": ("Sounds and photographs", "70 sounds without compression and 36 photographs (JPEG)"),
    "bigfolder": ("A large project in Rust", "with everything that the compiler has left there. 7-Zip Ultra had 12 threads, as it takes more memory than the PC has with 24"),
    "py.tar": ("Python's source code as one TAR file", "the same files as above"),
    "x64.tar": ("Windows programs as one TAR file", "the same files as above"),
    "media.tar": ("Sounds and photographs as one TAR file", "the same files as above"),
    "go": ("Go's source code", "with its tests; not used for choosing methods"),
    "packages2": ("Other packages", "for .NET, Java and Rust; not used for choosing methods"),
    "photos2": ("Other photographs", "JPEG; not used for choosing methods"),
    "everyday-wav": ("Sounds of games and programs", "WAV files; not used for choosing methods"),
    "bigfolder2": ("Another project in Rust", "not used for choosing methods. 7-Zip Ultra had 12 threads"),
    "wide": ("173 kinds of files in one folder", "collected after the methods had been released"),
    "blind": ("166 kinds of files in one folder", "collected after the methods had been released"),
}
REFERENCE, ZSTD, BALANCED = "7-Zip -mx9", "zstd (default, -3)", "Furl -2 (default)"
LEVELS = [("Furl -1", "Fast"), (BALANCED, "Balanced"), ("Furl -3", "Maximum"), ("Furl -4", "Ultra")]
MAIN = [*((name, "Furl " + called) for name, called in LEVELS), (ZSTD, "zstd"), ("7-Zip (default, -mx5)", "7-Zip"), (REFERENCE, "7-Zip Ultra")]
ALL_PROGRAMS = [*MAIN[:5], ("zstd -19 -T0", "zstd -19"), ("lz4 (default, -1)", "LZ4"), *MAIN[5:], ("xz (default, -6)", "xz"), ("brotli (default, -11)", "Brotli"), ("7-Zip BZip2 -mx9", "BZip2"), ("7-Zip PPMd -mx9", "PPMd"), ("zpaq -m5", "ZPAQ")]
# what people call the public sets
PUBLIC_NAMES = {
    "enwik8": "Wikipedia as text", "linux-6.12.tar": "Source code of Linux", "govdocs1-001": "PDF and Office files", "kodak": "Photographs (PNG)", "loghub": "Log files of servers", "covertype": "A large table of numbers",
    "minilm.safetensors": "A neural network", "vlc-3.0.21": "A program with its libraries", "ubuntu-24.04.3.tar": "A system, Ubuntu", "freedoom-0.13.0": "A game", "nsynth-test": "Recorded sounds (WAV)", "stanford-dragon": "A 3D scan",
    "github-users": "9,000 tiny files (JSON)", "flowers17": "Photographs (JPEG)",
}
# all kinds of files that were measured one by one, in groups that people know
GROUPS = {
    "Source code": "assembler basic c c-headers cmake-make build-files cpp cpp-headers csharp css editor-scripts fortran go gpu-code html java javascript kotlin-swift perl python qml rust shaders shell sql tcl-lua templates typescript interface-lists source-maps",
    "Other text (JSON, XML, logs)": "ini-inf json latex markdown plain-text policies protobuf-text resx-xaml rst-adoc schemas svg text-foreign-utf-8 text-old-encodings text-utf-16 toml-lock translations-po xml yaml logs server-logs usd base64-hex certificates csv",
    "Office files, PDF, mail": "pdf office-xml word-old rtf spreadsheets onenote postscript mail manuals help-files",
    "Windows and Linux programs": "dll-x64 dll-x86 dll-dotnet drivers exe so-x64 so-x86 elf-objects coff-objects static-libraries debug-symbols type-libraries resources firmware-efi python-extensions node-extensions",
    "Programs for ARM, Java, web": "dll-arm64 so-arm32 so-arm64 so-riscv dylib android-dex java-classes java-modules python-bytecode webassembly llvm-bitcode rust-libraries roms signatures",
    "Packages, packed files": "jar nupkg-whl zip gzip zstd-7z-bz2 cab msi msix disk-images tar",
    "Photographs and pictures": "jpeg jpeg-2000 png gif bmp tiff tga ppm pcx-sgi webp hdr-exr icons camera-raw metafiles colour-tables",
    "Sound": "wav flac ogg mp3-m4a opus-aac midi-tracker sound-banks sound-other-numbers",
    "Video": "raw-video edited-video avi bik mp4 webm-mkv",
    "Games and 3D": "dds unity-assets unreal-assets unreal-maps game-levels game-paks old-models-maps meshes fbx materials blender trackmania effects",
    "Databases, science, maps": "sqlite sqlite-made parquet hdf5 numpy float-fields dat-of-any-kind bin-of-any-kind genomes sequencing elevation maps-osm maps-shapes neural-onnx neural-others network-captures",
    "Fonts and translations": "ttf otf ttc woff bitmap-fonts font-metrics dictionaries language-models locale-tables translations-mo translations-mui translations-qm time-zones",
}


def mean(proportions):
    """The geometric one."""
    proportions = list(proportions)
    return math.exp(sum(map(math.log, proportions)) / len(proportions))


def tool(results, name, of):
    """zstd and others need tar for folders, and are called like that there."""
    tools = results[name]["tools"]
    return tools.get(of) or tools.get("tar + " + of)


def signed(v):
    return "same" if abs(v) < .0005 else f"{v:+.1%}".replace("%", " %").replace("-", "\u2212")


def seconds(v):
    return f"{v:,.0f}" if v >= 99.5 else f"{v:.1f}" if v >= 9.95 else f"{v:.2f}"


class Numbers:
    """All that was measured, and what the graphs need of it."""

    def __init__(self, load):
        self.own, self.kinds, self.threads = load("benchmarks.json")["inputs"], load("benchmarks-kinds.json"), load("benchmarks-threads.json")
        with open(os.path.join(ROOT, "bench", "public.json"), encoding="utf-8") as f:
            self.about = json.load(f)
        public = load("benchmarks-public.json")["inputs"]
        self.public = {name: public[name] for name in self.about}  # all of them, or it is no fair list
        self.furl = next(iter(self.public.values()))["furl"].replace("furl", "Furl")
        self.cores = next(iter(self.public.values()))["threads"] // 2

    def has(self, results, name, sets=None):
        return all(tool(results, s, name) for s in sets or results)

    def per_gigabyte(self, name):
        """Megabytes, seconds to pack, seconds to unpack: what becomes of a gigabyte in the mean of the public sets."""
        of = lambda value: mean(value(tool(self.public, s, name)) / x["bytes"] for s, x in self.public.items()) * 1e9
        return [of(lambda t: t["size"]) / 1e6, of(lambda t: t["pack"][0]), of(lambda t: t["unpack"][0])]

    def programs(self, names):
        return [(called, called.startswith("Furl"), self.per_gigabyte(name)) for name, called in names if self.has(self.public, name)]

    def against(self, results, sets, name, other, what=lambda t: t["size"]):
        return mean(what(tool(results, s, name)) / what(tool(results, s, other)) for s in sets)

    def sizes(self, results, sets, levels):
        return [self.against(results, sets, name, REFERENCE) - 1 for name, _ in levels]

    def groups(self, levels):
        """How much smaller or larger than with 7-Zip Ultra each group of kinds gets, in the mean of its folders, the best one first."""
        of = {kind: group for group, names in GROUPS.items() for kind in names.split()}
        if strange := {name.split("/")[1] for name in self.kinds} ^ set(of):
            sys.exit(f"evidence.py: GROUPS and the measured kinds do not agree: {sorted(strange)}")
        ratio = lambda k, name: k[name.split(" (")[0]] / k[REFERENCE]
        rows = [(group, [mean(ratio(k, name) for at, k in self.kinds.items() if of[at.split("/")[1]] == group) - 1 for name, _ in levels]) for group in GROUPS]
        return sorted(rows, key=lambda row: row[1][0])


def graphs(n):
    """By name: what draws it for a theme."""
    after = [x for x in LEVELS[1:] if n.has(n.public, x[0])]
    of_kinds = [x for x in LEVELS[1:] if all(x[0].split(" (")[0] in k for k in n.kinds.values())]
    of_own = [x for x in after if n.has(n.own, x[0], MADE_WITH + CONFIRMED + LATER)]
    count, title = len({name.split("/")[1] for name in n.kinds}), "Smaller or larger than 7-Zip Ultra?"
    called = lambda levels: [c for _, c in levels]
    collections = sorted(((PUBLIC_NAMES[s], n.sizes(n.public, [s], after)) for s in n.public), key=lambda row: row[1][0])
    few = list(next(iter(n.threads.values())))
    ways = {**{f"{k} thread" + "s" * (k != "1"): x for k, x in n.threads.items()}, f"All {n.cores * 2}": n.public}
    with_threads = lambda what: [(c, c.startswith("Furl"), [mean(tool(x, s, name)[what][0] / x[s]["bytes"] for s in few) * 1e8 for x in ways.values()]) for name, c in ((BALANCED, "Furl Balanced"), (ZSTD, "zstd"), (REFERENCE, "7-Zip Ultra"))]
    memory = [(c, c.startswith("Furl"), [mean(tool(n.public, s, name)["memory"][i] for s in n.public) for i in (0, 1)]) for name, c in MAIN if n.has(n.public, name)]
    fit = [(what, n.sizes(results, sets, of_own)) for what, results, sets in ((f"{len(MADE_WITH)} sets that it was made with", n.own, MADE_WITH), (f"{len(CONFIRMED + LATER)} other sets of ours", n.own, CONFIRMED + LATER), (f"{len(n.public)} public collections", n.public, n.public))]
    three = [("Size", "MB"), ("Time to pack", "s"), ("Time to unpack", "s")]
    return {
        "overview": lambda t: chart.beside(t, "What becomes of 1 GB", f"Average of {len(n.public)} public collections that Furl was not made with", three, n.programs(MAIN)),
        "kinds": lambda t: chart.both_sides(t, title, f"Furl at Balanced, {count} kinds of files", n.groups([LEVELS[1]]), ["Balanced"]),
        "kinds-levels": lambda t: chart.both_sides(t, title, f"{count} kinds of files, in {len(n.kinds)} folders", n.groups(of_kinds), called(of_kinds)),
        "public": lambda t: chart.both_sides(t, title, f"{len(n.public)} public collections", collections, called(after)),
        "programs": lambda t: chart.beside(t, "All programs", f"What becomes of 1 GB, average of {len(n.public)} public collections, smallest archive first", three, sorted(n.programs(ALL_PROGRAMS), key=lambda row: row[2][0])),
        "memory": lambda t: chart.beside(t, "How much memory it takes", f"Average of {len(n.public)} public collections", [("To pack", "MB"), ("To unpack", "MB")], memory),
        "threads-pack": lambda t: chart.beside(t, "Packing with few threads", f"Seconds for 100 MB, average of {len(few)} public collections", [(w, "s") for w in ways], with_threads("pack")),
        "threads-unpack": lambda t: chart.beside(t, "Unpacking with few threads", f"Seconds for 100 MB, average of {len(few)} public collections", [(w, "s") for w in ways], with_threads("unpack")),
        "fit": lambda t: chart.both_sides(t, "Data that Furl was made with, and other data", "Size against 7-Zip Ultra", fit, called(of_own)),
    }


def picture(name, drawn, folder):
    """The tag for a page. What the graph says in numbers is there for those who cannot see it."""
    said = re.search(r"<title>(.*?)</title>", drawn)[1].replace('"', "'")
    return f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{folder}images/{name}-dark.svg">\n  <img alt="{said}" src="{folder}images/{name}-light.svg">\n</picture>'


def in_words(n):
    """What each level does, in the mean of the public sets."""
    pack, unpack = lambda t: t["pack"][0], lambda t: t["unpack"][0]
    size = lambda name, other: n.against(n.public, n.public, name, other) - 1
    than = lambda v: f"{abs(v):.0%} {'smaller' if v < 0 else 'larger'}".replace("%", " %")
    quick = lambda name, what: f"{1 / n.against(n.public, n.public, name, REFERENCE, what):.0f}"
    both = all(n.against(n.public, n.public, "Furl -1", ZSTD, what) < 1 for what in (pack, unpack))
    lines = [f"- **Balanced**, the default: {than(size(BALANCED, REFERENCE))} than 7-Zip at its strongest, packed {quick(BALANCED, pack)} times as quickly and unpacked {quick(BALANCED, unpack)} times as quickly.",
             f"- **Maximum:** {than(size('Furl -3', REFERENCE))} than 7-Zip at its strongest, packed {quick('Furl -3', pack)} times as quickly.",
             f"- **Fast:** {than(size('Furl -1', ZSTD))} than zstd" + (", and quicker both ways." if both else ".")]
    if n.has(n.public, "Furl -4"):
        lines.append(f"- **Ultra,** if you switch it on: {than(size('Furl -4', REFERENCE))} than 7-Zip at its strongest. It takes longer, to unpack as well.")
    return "\n".join(lines)


def in_the_explanation(n):
    """The passages with numbers in docs/HOW-IT-WORKS.md."""
    own, mb = n.own, lambda b: f"{b / 1e6:,.0f} MB" if b >= 1e8 else f"{b / 1e6:.1f} MB"
    took = lambda s: f"{s:.{2 if s < 9.995 else 1 if s < 99.95 else 0}f} s"
    result = lambda name, of: f"{mb(tool(own, name, of)['size'])} in {took(tool(own, name, of)['pack'][0])}"
    than = lambda v, more, less: f"{abs(v):.0%}".replace("%", " %") + " " + (more if v > 0 else less)
    levels = [x for x in LEVELS if tool(own, "py", x[0]) and tool(own, "bigfolder", x[0])]
    rows = ["| | " + " | ".join(f"{called} (`{of[5:7]}`)" for of, called in levels) + " | zstd | 7-Zip Ultra |", "|---|" + "---:|" * (len(levels) + 2)]
    for name, called in (("py", "101 MB of source code"), ("bigfolder", "A folder of 5.9 GB")):
        rows.append(f"| {called} | " + " | ".join(result(name, of) for of in [x[0] for x in levels] + [ZSTD, REFERENCE]) + " |")
    program = next(iter(own.values()))["furl"].replace("furl", "Furl")
    rows += ["", f"Measured with {program} on a PC with 12 cores. zstd is made for speed and runs at its default here, 7-Zip Ultra is 7-Zip at its strongest (`-mx9`). [BENCHMARKS.md](BENCHMARKS.md) has all numbers."]
    packed = f"Of {own['packages']['bytes'] / 1e6:.0f} MB of software packages Balanced makes {result('packages', BALANCED)}, Maximum {result('packages', 'Furl -3')}, and 7-Zip at its strongest {result('packages', REFERENCE)}."
    others = [x for x in CONFIRMED + LATER if x in own]
    size = n.against(own, others, BALANCED, REFERENCE) - 1
    times = sorted(tool(own, x, BALANCED)["pack"][0] / tool(own, x, ZSTD)["pack"][0] - 1 for x in own)
    catch = f"In the [benchmarks](BENCHMARKS.md) Balanced makes archives that are {than(size, 'larger', 'smaller')} than those of 7-Zip at its strongest, on average for data that its methods were not chosen with. Packing takes from {than(times[0], 'more', 'less')} to {than(times[-1], 'more', 'less')} time than with zstd at its default. Four things make that possible:"
    tar = [tool(own, "py.tar", BALANCED)[k] if k == "size" else tool(own, "py.tar", BALANCED)[k][0] for k in ("size", "pack")]
    size, time = tar[0] / tool(own, "py.tar", REFERENCE)["size"] - 1, tar[1] / tool(own, "py.tar", ZSTD)["pack"][0] - 1
    weak = f"- **Source code in one `tar` file:** Balanced makes it {than(size, 'larger', 'smaller')} than 7-Zip at its strongest, and takes {than(time, 'longer', 'less time')} than zstd."
    return {"how-levels": "\n".join(rows), "how-packed": packed, "how-catch": catch, "how-tar": weak}


def table(r):
    raw = r["bytes"]
    lines = ["| | size | of original | pack: best / middle | MB/s | unpack: best / middle | MB/s | memory pack / unpack |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, t in r["tools"].items():
        name = "**Furl -2** (default)" if name.startswith("Furl -2") else name
        p, u, m = t["pack"], t["unpack"], t["memory"]
        lines.append(f"| {name} | {t['size']:,} | {100 * t['size'] / raw:.2f} % | {p[0]:.3f} / {p[1]:.3f} s | {raw / p[0] / 1e6:,.0f} | {u[0]:.3f} / {u[1]:.3f} s | {raw / u[0] / 1e6:,.0f} | {m[0]:,} / {m[1]:,} MB |")
    return "\n".join(lines)


def folded(summary, *text):
    return "\n".join([f"<details>\n<summary>{summary}</summary>\n", *text, "\n</details>"])


def own_tables(n):
    many = lambda x: f", {x['files']:,} files" if x["files"] > 1 else ""
    large = lambda b: f"{b / 1e9:.1f} GB" if b >= 1e9 else f"{b / 1e6:.0f} MB"
    return "\n\n".join(folded(f"<b>{title}</b>, {large(n.own[s]['bytes'])}{many(n.own[s])}", f"{what[0].upper()}{what[1:]}.\n", table(n.own[s])) for s, (title, what) in OWN.items() if s in n.own)


def few_threads(results):
    """What is left of Furl's speed if it may not use all cores. `results`: by the number of threads."""
    programs = [BALANCED, ZSTD, REFERENCE]
    lines = ["| | Threads | Pack: Balanced | zstd | 7-Zip Ultra | Unpack: Balanced | zstd | 7-Zip Ultra |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name in next(iter(results.values())):
        for threads, x in results.items():
            lines.append(f"| {name} | {threads} | " + " | ".join(f"{tool(x, name, p)[what][0]:.2f}" for what in ("pack", "unpack") for p in programs) + " |")
    return "\n".join(lines)


def grid(results, value, middle=None):
    """A row for each set, a column for each program."""
    programs = [(name, called) for name, called in ALL_PROGRAMS if any(tool(results, s, name) for s in results)]
    lines = ["| | " + " | ".join(called for _, called in programs) + " |", "|---|" + "---:|" * len(programs)]
    for s in results:
        cells = [value(s, t) if (t := tool(results, s, name)) else "" for name, _ in programs]
        lines.append(f"| {s} | " + " | ".join(cells) + " |")
    if middle:
        lines.append("| **Mean** | " + " | ".join(f"**{middle(name)}**" if all(tool(results, s, name) for s in results) else "" for name, _ in programs) + " |")
    return "\n".join(lines)


def public_page(n, pictures):
    results = n.public
    with open(os.path.join(ROOT, "bench", "programs.json"), encoding="utf-8") as f:
        programs = json.load(f)
    versions = ", ".join(f"{name} {programs[key]['version']}" for key, name in (("zstd", "zstd"), ("lz4", "LZ4"), ("xz", "xz"), ("brotli", "Brotli"), ("zpaq", "ZPAQ")))
    size = grid(results, lambda s, t: signed(t["size"] / tool(results, s, REFERENCE)["size"] - 1), lambda p: signed(n.against(results, results, p, REFERENCE) - 1))
    data = ["| | What | Files | Bytes | From | Terms |", "|---|---|---:|---:|---|---|"]
    data += [f"| {s} | {n.about[s]['what']} | {n.about[s]['files']:,} | {n.about[s]['bytes']:,} | [{n.about[s]['by']}]({n.about[s]['page']}) | {n.about[s]['terms']} |" for s in results]
    return f"""# Benchmarks with data that everybody can fetch

{len(results)} public collections, {sum(x['bytes'] for x in results.values()) / 1e9:.1f} GB in {sum(x['files'] for x in results.values()):,} files. Others have chosen what is in them, not we.

{pictures['public']}

{pictures['programs']}

**How they were chosen.** To cover what people keep: text, source code, documents, programs, pictures, sound, tables, logs, models, many small files. The list was written down before anything of it had been measured, three days after the methods of Furl 1.5.6 had been released, and nothing was taken out afterwards.

## Do it yourself

With Python 3.12 or newer, 7-Zip, and Furl:

```
python bench/public.py programs programs
python bench/public.py measure data -- --programs programs --furl furl.exe
```

That fetches 1.2 GB, checks every file, measures, compares everything that was unpacked with the original, and puts your sizes beside these. Sizes are the same on every PC. All of it takes hours, because of the slow programs; `python bench/public.py measure data enwik8 kodak -- ...` only takes two sets.

## All numbers

{n.furl}, 7-Zip 26.06, {versions}, on a PC with {n.cores} cores.

{folded("<b>Size</b> against 7-Zip Ultra", "Below zero is smaller." + chr(10), size)}

{folded("<b>Time to pack</b>", "In seconds, the best run." + chr(10), grid(results, lambda s, t: seconds(t["pack"][0])))}

{folded("<b>Time to unpack</b>", "In seconds, the best run." + chr(10), grid(results, lambda s, t: seconds(t["unpack"][0])))}

{folded("<b>Processor time to pack</b>", "In seconds, all cores together: four cores for a second count as four. That is closer to what it costs in energy than the time on the clock." + chr(10), grid(results, lambda s, t: seconds(t.get("cpu") or 0)))}

{folded("<b>Memory to pack</b>", "In megabytes, at most." + chr(10), grid(results, lambda s, t: f"{t['memory'][0]:,}"))}

{folded("<b>The data:</b> what it is, where it comes from, on what terms", "Nothing of it comes with Furl. Six small files of VLC also lie in the folders with [single kinds of files](BENCHMARKS-KINDS.md)." + chr(10), chr(10).join(data))}

ZPAQ, by far the slowest, was only measured with the sets below 110 MB. zstd, LZ4, xz and Brotli only know single files and got folders by way of the `tar.exe` of Windows. BZip2 and PPMd are the methods of 7-Zip. Programs without another word ran with their default settings.
"""


def kinds_page(n, pictures):
    raw, files = sum(k["bytes"] for k in n.kinds.values()), sum(k["files"] for k in n.kinds.values())
    levels = [x for x in LEVELS if all(x[0].split(" (")[0] in k for k in n.kinds.values())]
    lines = ["| Kind | Files | Bytes | 7-Zip Ultra | zstd | " + " | ".join(called for _, called in levels) + " |", "|---|" + "---:|" * (4 + len(levels))]
    share = lambda v: signed(v - 1)
    for name, k in sorted(n.kinds.items(), key=lambda x: -x[1]["Furl -2"] / x[1][REFERENCE]):
        cells = [share(k[t.split(" (")[0]] / k[REFERENCE]) for t in ("zstd", *(x for x, _ in levels))]
        lines.append(f"| {name.split('/')[1]}{' (2)' if name.startswith('blind') else ''} | {k['files']:,} | {k['bytes']:,} | {k[REFERENCE]:,} | " + " | ".join(cells) + " |")
    better = lambda name: sum(k[name] < k[REFERENCE] * .9995 for k in n.kinds.values())
    return f"""# Benchmarks with single kinds of files

{len(n.kinds)} folders, each with one kind of files and nothing else.

{pictures['kinds-levels']}

Balanced makes {better('Furl -2')} of them smaller than 7-Zip Ultra, Maximum {better('Furl -3')}. What we do about the others stands on the [dream sheet](DREAM-SHEET.md).

**Nobody could have made Furl for these files.** They were collected on 27 and 28 December 2026, from installed programs, development kits and public files, after the methods of Furl 1.5 had been released. Most folders have a megabyte or two; in a large folder more repeats, and that is where Furl gains most.
The files belong to others, so they cannot be published. For numbers that you can check there are the [public collections](BENCHMARKS-PUBLIC.md).

## Every kind

{raw / 1e6:,.0f} MB in {files:,} files. Sizes against 7-Zip Ultra, below zero is smaller. The worst ones for Balanced come first.

{folded(f"<b>All {len(n.kinds)} folders</b>", *lines)}
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    load = lambda name: json.load(open(os.path.join(DOCS, name), encoding="utf-8"))
    n = Numbers(load)

    def put(path, content):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

    drawn = {name: draw for name, draw in graphs(n).items()}
    for name, draw in drawn.items():
        for theme in chart.THEMES:
            put(os.path.join(DOCS, "images", f"{name}-{theme}.svg"), draw(theme))
    pictures = {folder: {name: picture(name, draw("light"), folder) for name, draw in drawn.items()} for folder in ("", "docs/")}
    put(os.path.join(DOCS, "BENCHMARKS-KINDS.md"), kinds_page(n, pictures[""]))
    put(os.path.join(DOCS, "BENCHMARKS-PUBLIC.md"), public_page(n, pictures[""]))
    written = {"levels": in_words(n), "own-tables": own_tables(n), "threads": few_threads(n.threads), "measured-with": f"Our own sets, with {next(iter(n.own.values()))['furl'].replace('furl', 'Furl')}, 7-Zip 26.06 and zstd 1.5.7.", **behind.tables(load), **in_the_explanation(n)}
    for path, folder in ((os.path.join(ROOT, "README.md"), "docs/"), (os.path.join(DOCS, "BENCHMARKS.md"), ""), (os.path.join(DOCS, "DREAM-SHEET.md"), ""), (os.path.join(DOCS, "HOW-IT-WORKS.md"), "")):
        with open(path, encoding="utf-8") as f:
            page = f.read()
        put(path, behind.fill(page, {**written, **{f"graph-{name}": x for name, x in pictures[folder].items()}}))
    print(written["levels"])


if __name__ == "__main__":
    main()
