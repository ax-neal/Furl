"""Draws the bars in the README: what becomes of a gigabyte with every program, and how many kinds of files come out smaller or larger than with 7-Zip. Writes the tables that belong to them.

    python bench/evidence.py        docs/images/overview-*.svg, docs/images/unseen-*.svg, docs/BENCHMARKS-KINDS.md, docs/BENCHMARKS-PUBLIC.md, and what stands between "<!-- evidence: NAME -->" and "<!-- end -->" in README.md, BENCHMARKS.md and DREAM-SHEET.md (bench/behind.py)

Takes docs/benchmarks-public.json (the public sets of bench/public.py), docs/benchmarks-threads.json (some of them with one thread and with four, `compare.py --threads`), docs/benchmarks.json (both from bench/compare.py --json) and docs/benchmarks-kinds.json: for each folder with one kind of files the size that every program makes of it. Every set counts the same, however large it is, so
all means are geometric ones of proportions. The bars themselves come from bench/chart.py: from zero, with a number on each, because people have to understand them at first sight.
"""
import json, math, os, sys
from xml.sax.saxutils import escape

import behind, chart

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
# what the methods were chosen with, and what only came afterwards or was only used to confirm what had been chosen
MADE_WITH = ["py", "silesia.tar", "packages", "x64", "media", "bigfolder"]
CONFIRMED = ["go", "packages2", "photos2", "everyday-wav", "bigfolder2"]
LATER = ["wide", "blind"]
NAMES = {
    "py": "Python's source code", "silesia.tar": "Silesia, one large file", "packages": "Packages (.NET, Java, Rust)", "x64": "Windows programs", "media": "Sounds and photographs", "bigfolder": "A Rust project, compiled",
    "go": "Go's source code", "packages2": "Other packages", "photos2": "Other photographs", "everyday-wav": "Sounds of games and programs (WAV)", "bigfolder2": "Another compiled project",
    "wide": "173 kinds of files, in one folder", "blind": "166 kinds of files, in one folder",
}
REFERENCE = "7-Zip -mx9"


def mean(proportions):
    """The geometric one."""
    proportions = list(proportions)
    return math.exp(sum(map(math.log, proportions)) / len(proportions))


def tool(results, name, of):
    """zstd needs tar for folders, and is called like that there."""
    tools = results[name]["tools"]
    return tools.get(of) or tools.get("tar + " + of)


def everyday_words(results, sets):
    """What becomes of a gigabyte: the mean over all sets, in the form that bench/chart.py draws and describes."""
    names = [name for name in results[sets[0]]["tools"] if not name.startswith("zpaq")]
    names = [name.removeprefix("tar + ") for name in names]
    per_byte = lambda name, value: mean(value(tool(results, s, name)) / results[s]["bytes"] for s in sets) * 1e9
    tools = {n: dict(size=per_byte(n, lambda t: t["size"]), pack=[per_byte(n, lambda t: t["pack"][0])], unpack=[per_byte(n, lambda t: t["unpack"][0])]) for n in names if all(tool(results, s, n) for s in sets)}
    return {"mean": {"bytes": 1e9, "files": 1, "tools": tools}}


def shares(kinds, name):
    return sorted(k[name] / k[REFERENCE] - 1 for k in kinds.values())


# how much smaller or larger, up to where, and whether Furl's colour belongs there
STEPS = [("Over 20 % smaller", -.2, True), ("5 to 20 % smaller", -.05, True), ("Within 5 %", .05, False), ("5 to 20 % larger", .2, False), ("Over 20 % larger", math.inf, False)]


def unseen(kinds, theme):
    """How many of the folders end up how much smaller or larger than with 7-Zip."""
    c, left, gap, top = chart.THEMES[theme], 150, 40, 82
    column = (chart.WIDTH - left - gap) / 2
    text = lambda x, y, s, kind: f'<text x="{x:.1f}" y="{y:.1f}" class="{kind}">{escape(s)}</text>'
    out, said = [text(0, 18, f"{len(kinds)} kinds of files, a folder for each", "title"), text(0, 37, "How many of them come out how much smaller or larger than with 7-Zip Ultra", "second")], []
    out += [text(0, top + i * chart.ROW + chart.ROW / 2 + 4, label, "furl" if ours else "value") for i, (label, _, ours) in enumerate(STEPS)]
    for half, (name, called) in enumerate((("Furl -2", "Balanced"), ("Furl -3", "Maximum"))):
        all_, x, below = shares(kinds, name), left + half * (column + gap), 0
        counts = []
        for _, up_to, _ in STEPS:
            counts.append(sum(v <= up_to for v in all_) - below)
            below += counts[-1]
        out.append(text(x, top - 9, f"Furl {called}", "head"))
        for i, (n, (_, _, ours)) in enumerate(zip(counts, STEPS)):
            y, w = top + i * chart.ROW + (chart.ROW - chart.BAR) / 2, n / max(counts) * (column - chart.VALUE)
            out += [chart.bar(x, y, w, c["furl" if ours else "other"]), text(x + max(w, 1.5) + 6, y + chart.BAR - 2, str(n), "furl" if ours else "value")]
        out.append(f'<path stroke="{c["line"]}" d="M{x - .5:.1f} {top}v{len(STEPS) * chart.ROW}"/>')
        said.append(f"Furl {called}: " + ", ".join(f"{n} {label.lower()}" for n, (label, _, _) in zip(counts, STEPS)))
    return chart.page(top + len(STEPS) * chart.ROW + 4, theme, f"{len(kinds)} kinds of files against 7-Zip Ultra. " + "; ".join(said), out)


def percent(v):
    return "as large" if abs(v) < .0005 else f"{abs(v):.1%} {'smaller' if v < 0 else 'larger'}".replace("%", " %")


def tables(results, kinds):
    against = lambda s, name, other, value: value(tool(results, s, name)) / value(tool(results, s, other))
    size, pack, unpack = lambda t: t["size"], lambda t: t["pack"][0], lambda t: t["unpack"][0]
    signed = lambda v: "same" if abs(v) < .0005 else f"{v:+.1%}".replace("%", " %").replace("-", "\u2212")

    def row(name, sets, bold=False):
        cells = [signed(mean(against(s, t, REFERENCE, size) for s in sets) - 1) for t in ("Furl -2 (default)", "Furl -3")]
        cells += [f"{mean(against(s, 'Furl -2 (default)', 'zstd (default, -3)', what) for s in sets):.2f}" for what in (pack, unpack)]
        cells = [f"**{c}**" if bold else c for c in [name, *cells]]
        return "| " + " | ".join(cells) + " |"

    lines = ["| | Balanced: size against 7-Zip Ultra | Maximum: size against 7-Zip Ultra | Balanced: time to pack, zstd = 1 | Balanced: time to unpack, zstd = 1 |", "|---|---:|---:|---:|---:|"]
    for title, sets in (("Not chosen with these, mean", CONFIRMED + LATER), ("Chosen with these, mean", MADE_WITH)):
        lines.append(row(title, sets, True))
        lines += [row(NAMES[s], [s]) for s in sets]
    single = lambda name: signed(mean(1 + v for v in shares(kinds, name)) - 1)
    lines.insert(2 + 1 + len(CONFIRMED + LATER), f"| The {len(kinds)} folders of the last two, one by one, mean | {single('Furl -2')} | {single('Furl -3')} | | |")
    return {"sets": "\n".join(lines)}


# the columns of the page about public data: name in the measurements, name there
ALL_PROGRAMS = [("Furl -1", "Furl Fast"), ("Furl -2 (default)", "Furl Balanced"), ("Furl -3", "Furl Maximum"), ("zstd (default, -3)", "zstd"), ("zstd -19 -T0", "zstd -19"), ("lz4 (default, -1)", "LZ4"), ("7-Zip (default, -mx5)", "7-Zip"),
                (REFERENCE, "7-Zip Ultra"), ("xz (default, -6)", "xz"), ("brotli (default, -11)", "Brotli"), ("7-Zip BZip2 -mx9", "BZip2"), ("7-Zip PPMd -mx9", "PPMd"), ("zpaq -m5", "ZPAQ")]


def grid(results, value, middle=None):
    """A row for each set, a column for each program."""
    lines = ["| | " + " | ".join(called for _, called in ALL_PROGRAMS) + " |", "|---|" + "---:|" * len(ALL_PROGRAMS)]
    for name in results:
        cells = [value(name, t) if (t := tool(results, name, program)) else "" for program, _ in ALL_PROGRAMS]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    if middle:
        lines.append("| **Mean** | " + " | ".join(f"**{middle(program)}**" if all(tool(results, s, program) for s in results) else "" for program, _ in ALL_PROGRAMS) + " |")
    return lines


def public_page(results, sets):
    signed = lambda v: "same" if abs(v) < .0005 else f"{v:+.1%}".replace("%", " %").replace("-", "\u2212")
    time = lambda v: f"{v:,.0f}" if v >= 99.5 else f"{v:.1f}" if v >= 9.95 else f"{v:.2f}"
    against = lambda s, program: tool(results, s, program)["size"] / tool(results, s, REFERENCE)["size"]
    some = next(iter(results.values()))
    with open(os.path.join(ROOT, "bench", "programs.json"), encoding="utf-8") as f:
        programs = json.load(f)
    versions = ", ".join(f"{name} {programs[key]['version']}" for key, name in (("zstd", "zstd"), ("lz4", "LZ4"), ("xz", "xz"), ("brotli", "Brotli"), ("zpaq", "ZPAQ")))
    lines = ["# Benchmarks: data that everybody can fetch", "",
             f"{len(results)} public collections, {sum(x['bytes'] for x in results.values()) / 1e9:.1f} GB in {sum(x['files'] for x in results.values()):,} files, measured with {some['furl'].replace('furl', 'Furl')} on a PC with {some['threads'] // 2} cores, beside 7-Zip 26.06, {versions}. `bench/evidence.py` writes this page from "
             "`docs/benchmarks-public.json`.", "",
             "**How they were chosen.** To cover what people keep: text, source code, documents, programs, pictures, sound, tables, logs, models, many small files. The list with all checksums was written down before anything of it had been measured, and nothing was taken out afterwards. The methods of Furl 1.5.6 had been "
             "released three days before. Six small files of VLC also lie in the folders with [single kinds of files](BENCHMARKS-KINDS.md). The Canterbury Corpus would have been on the list, but its server did not answer.", "",
             "**To repeat it,** with Python 3.12 or newer, 7-Zip, and Furl:", "", "```", "python bench/public.py programs programs", "python bench/public.py measure data -- --programs programs --furl furl.exe", "```", "",
             "That fetches 1.2 GB, checks every file by SHA-256, measures, compares everything that was unpacked with the original, and puts your sizes beside these. Sizes are the same on every PC. All of it takes hours, because of the slow programs; `python bench/public.py measure data enwik8 kodak -- ...` only takes two sets.", "",
             "## Size", "", "Against 7-Zip at its strongest (`-mx9`); below zero is smaller.", "", *grid(results, lambda s, t: signed(t["size"] / tool(results, s, REFERENCE)["size"] - 1), lambda p: signed(mean(against(s, p) for s in results) - 1)), "",
             "## Time to pack", "", "In seconds, the best run.", "", *grid(results, lambda s, t: time(t["pack"][0])), "", "## Time to unpack", "", "In seconds, the best run.", "", *grid(results, lambda s, t: time(t["unpack"][0])), "",
             "## Processor time to pack", "", "In seconds, all cores together. What takes four cores for a second counts as four. That is closer to what it costs in energy than the time on the clock.", "", *grid(results, lambda s, t: time(t.get("cpu") or 0)), "",
             "## Memory to pack", "", "In megabytes, at most.", "", *grid(results, lambda s, t: f"{t['memory'][0]:,}"), "",
             "ZPAQ, by far the slowest, was only measured with the sets below 110 MB. zstd, LZ4, xz and Brotli only know single files and got folders by way of the `tar.exe` of Windows. BZip2 and PPMd are the methods of 7-Zip. Programs without another word ran with their default settings.", "",
             "## The data", "", "Nothing of it comes with Furl. Whose it is and on what terms stands beside each.", "", "| | What | Files | Bytes | From | Terms |", "|---|---|---:|---:|---|---|"]
    for name in results:
        x = sets[name]
        lines.append(f"| {name} | {x['what']} | {x['files']:,} | {x['bytes']:,} | [{x['by']}]({x['page']}) | {x['terms']} |")
    return "\n".join(lines) + "\n"


def few_threads(results):
    """What is left of Furl's speed if it may not use all cores. `results`: by the number of threads."""
    programs = ["Furl -2 (default)", "zstd (default, -3)", REFERENCE]
    best = lambda x, name, way: f"{tool(x, name, way[1])[way[0]][0]:.2f}"
    lines = ["| | Threads | Pack: Balanced | zstd | 7-Zip Ultra | Unpack: Balanced | zstd | 7-Zip Ultra |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name in next(iter(results.values())):
        for threads, x in results.items():
            lines.append(f"| {name} | {threads} | " + " | ".join(best(x, name, (what, p)) for what in ("pack", "unpack") for p in programs) + " |")
    return "\n".join(lines)


def all_kinds(kinds):
    raw, files = sum(k["bytes"] for k in kinds.values()), sum(k["files"] for k in kinds.values())
    lines = ["# Benchmarks: single kinds of files", "",
             f"{len(kinds)} folders with one kind of files each, {raw:,} bytes in {files:,} files: how large the archives of Furl 1.5.6, 7-Zip 26.06 and zstd 1.5.7 are. `bench/evidence.py` writes this page from `docs/benchmarks-kinds.json`.", "",
             "**Nobody could have made Furl for these.** They were collected on 27 and 28 December 2026, from installed programs, development kits and public files. The methods of 1.5.6 are those of 1.5.0, which had been released on 25 December. Whoever has both versions can see it: 1.5.0 makes the same "
             "archives out of them, but for 11 bytes in 222 MB.", "",
             "The folders are small, most of them with a megabyte or two, because each is to show what Furl makes of one kind of files and nothing else. In a large folder there is more that repeats, and that is where Furl gains most. What the files are cannot be published: they belong to "
             "others. So these numbers show what to expect, but nobody can repeat them. For that there is public data: `python bench/public.py list`.", "",
             "Percentages are the size against 7-Zip at its strongest (`-mx9`); below zero Furl is smaller. The list begins with those where Balanced does worst.", "",
             "| Kind | Files | Bytes | 7-Zip Ultra | zstd | Fast | Balanced | Maximum |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    signed = lambda v: f"{v:+.1%}".replace("%", " %").replace("-", "\u2212")
    for name, k in sorted(kinds.items(), key=lambda x: -x[1]["Furl -2"] / x[1][REFERENCE]):
        lines.append(f"| {name.split('/')[1]}{' (2)' if name.startswith('blind') else ''} | {k['files']:,} | {k['bytes']:,} | {k[REFERENCE]:,} | " + " | ".join(signed(k[t] / k[REFERENCE] - 1) for t in ("zstd", "Furl -1", "Furl -2", "Furl -3")) + " |")
    return "\n".join(lines) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    load = lambda name: json.load(open(os.path.join(DOCS, name), encoding="utf-8"))
    results, kinds = load("benchmarks.json")["inputs"], load("benchmarks-kinds.json")
    with open(os.path.join(ROOT, "bench", "public.json"), encoding="utf-8") as f:
        listed = json.load(f)
    # all of them, or it is no fair list
    public = load("benchmarks-public.json")["inputs"] if os.path.exists(os.path.join(DOCS, "benchmarks-public.json")) else {}
    public = {name: public[name] for name in listed} if public else {}
    sets = [s for s in MADE_WITH + CONFIRMED + LATER if s in results and tool(results, s, REFERENCE)]

    def put(path, content):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

    if public:
        overview, what = everyday_words(public, list(public)), f"Average of {len(public)} public collections that Furl's methods were not chosen with. Each counts the same."
    else:
        fair = [s for s in sets if s not in MADE_WITH]
        overview, what = everyday_words(results, fair), f"Average of {len(fair)} sets of data that Furl's methods were not chosen with. Each counts the same."
    for theme in chart.THEMES:
        put(os.path.join(DOCS, "images", f"overview-{theme}.svg"), chart.draw(overview, theme, [("mean", "What becomes of 1 GB", what)]))
        put(os.path.join(DOCS, "images", f"unseen-{theme}.svg"), unseen(kinds, theme))
    put(os.path.join(DOCS, "BENCHMARKS-KINDS.md"), all_kinds(kinds))
    if public:
        put(os.path.join(DOCS, "BENCHMARKS-PUBLIC.md"), public_page(public, listed))
    written = {**tables(results, kinds), "threads": few_threads(load("benchmarks-threads.json")), **behind.tables(load)}
    for path in (os.path.join(ROOT, "README.md"), os.path.join(DOCS, "BENCHMARKS.md"), os.path.join(DOCS, "DREAM-SHEET.md")):
        with open(path, encoding="utf-8") as f:
            page_ = f.read()
        put(path, behind.fill(page_, written))
    print(f"{len(sets)} sets, {sum(results[s]['bytes'] for s in sets) / 1e9:.1f} GB in {sum(results[s]['files'] for s in sets):,} files; {len(kinds)} kinds")
    print(chart.describe(overview, "mean", "What becomes of 1 GB"))
    print(written["sets"])


if __name__ == "__main__":
    main()
