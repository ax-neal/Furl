"""Draws the bars in the README: what becomes of a gigabyte with every program, and how many kinds of files come out smaller or larger than with 7-Zip. Writes the tables that belong to them.

    python bench/evidence.py        docs/images/overview-*.svg, docs/images/unseen-*.svg, docs/BENCHMARKS-KINDS.md, and what stands between "<!-- evidence: NAME -->" and "<!-- end -->"

Takes docs/benchmarks.json (bench/compare.py --json) and docs/benchmarks-kinds.json: for each folder with one kind of files the size that every program makes of it. Every set counts the same, however large it is, so
all means are geometric ones of proportions. The bars themselves come from bench/chart.py: from zero, with a number on each, because people have to understand them at first sight.
"""
import json, math, os, re, sys
from xml.sax.saxutils import escape

import chart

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


def all_kinds(kinds):
    raw, files = sum(k["bytes"] for k in kinds.values()), sum(k["files"] for k in kinds.values())
    lines = ["# Benchmarks: single kinds of files", "",
             f"{len(kinds)} folders with one kind of files each, {raw:,} bytes in {files:,} files: how large the archives of Furl 1.5.6, 7-Zip 26.06 and zstd 1.5.7 are. `bench/evidence.py` writes this page from `docs/benchmarks-kinds.json`.", "",
             "**Nobody could have made Furl for these.** They were collected on 27 and 28 December 2026, from installed programs, development kits and public files. The methods of 1.5.6 are those of 1.5.0, which had been released on 25 December. Whoever has both versions can see it: 1.5.0 makes the same "
             "archives out of them, but for 11 bytes in 222 MB.", "",
             "The folders are small, most of them with a megabyte or two, because each is to show what Furl makes of one kind of files and nothing else. In a large folder there is more that repeats, and that is where Furl gains most. What the files are cannot be published: they belong to "
             "others. So these numbers show what to expect, but nobody can repeat them. A part that everybody can fetch is [on the roadmap](ROADMAP.md#evidence-for-people-who-doubt).", "",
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
    sets = [s for s in MADE_WITH + CONFIRMED + LATER if s in results and tool(results, s, REFERENCE)]

    def put(path, content):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

    fair = [s for s in sets if s not in MADE_WITH]
    overview, what = everyday_words(results, fair), f"Average of {len(fair)} sets of data that Furl's methods were not chosen with. Each counts the same."
    for theme in chart.THEMES:
        put(os.path.join(DOCS, "images", f"overview-{theme}.svg"), chart.draw(overview, theme, [("mean", "What becomes of 1 GB", what)]))
        put(os.path.join(DOCS, "images", f"unseen-{theme}.svg"), unseen(kinds, theme))
    put(os.path.join(DOCS, "BENCHMARKS-KINDS.md"), all_kinds(kinds))
    written = tables(results, kinds)
    for path in (os.path.join(ROOT, "README.md"), os.path.join(DOCS, "BENCHMARKS.md")):
        with open(path, encoding="utf-8") as f:
            page_ = f.read()
        put(path, re.sub(r"(<!-- evidence: (\S+) -->)\n.*?(<!-- end -->)", lambda m: f"{m[1]}\n{written[m[2]]}\n{m[3]}", page_, flags=re.S))
    print(f"{len(sets)} sets, {sum(results[s]['bytes'] for s in sets) / 1e9:.1f} GB in {sum(results[s]['files'] for s in sets):,} files; {len(kinds)} kinds")
    print(chart.describe(overview, "mean", "What becomes of 1 GB"))
    print(written["sets"])


if __name__ == "__main__":
    main()
