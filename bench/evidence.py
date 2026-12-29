"""Draws the charts in the README that answer people who doubt: how size and time go together for all programs over all data, and how Furl does with data that it was not made with. Writes the tables that belong to them.

    python bench/evidence.py        docs/images/tradeoff-*.svg, docs/images/unseen-*.svg, docs/BENCHMARKS-KINDS.md, and what stands between "<!-- evidence: NAME -->" and "<!-- end -->"

Takes docs/benchmarks.json (bench/compare.py --json) and docs/benchmarks-kinds.json: for each folder with one kind of files the size that every program makes of it. Every set counts the same, however large it is, so
all means are geometric ones of proportions. Colours, and that every point has a shape and a name as well, are chosen so that people who see colours differently can read them.
"""
import json, math, os, re, sys
from xml.sax.saxutils import escape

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
# program, its presets from quick to thorough: name in the measurements, name in the chart, where the name stands beside its point in both halves
PROGRAMS = [
    ("Furl", "furl", [("Furl -1", "Fast", "left", "left"), ("Furl -2 (default)", "Balanced", "right", "right"), ("Furl -3", "Maximum", "right", "right")]),
    ("zstd", "zstd", [("zstd -1", "-1", "right", "right"), ("zstd (default, -3)", "-3 (default)", "below", "right"), ("zstd -19 -T0", "-19", "below", "right")]),
    ("7-Zip", "seven", [("7-Zip (default, -mx5)", "default", "right", "right"), (REFERENCE, "Ultra (-mx9)", "below", "below")]),
]
THEMES = {
    "light": dict(furl="#e0562a", zstd="#2a78d6", seven="#1f8a5b", ink="#191919", second="#5c6167", line="#d5d8dc", more="#8d939a", back="#ffffff"),
    "dark": dict(furl="#f0693c", zstd="#4f9bee", seven="#3fa577", ink="#efefef", second="#a0a6ad", line="#363c43", more="#7d848c", back="#0d1117"),
}
WIDTH = 880


def mean(proportions):
    """The geometric one."""
    proportions = list(proportions)
    return math.exp(sum(map(math.log, proportions)) / len(proportions))


def tool(results, name, of):
    """zstd needs tar for folders, and is called like that there."""
    tools = results[name]["tools"]
    return tools.get(of) or tools.get("tar + " + of)


def points(results, sets):
    """For each preset: its size as a part of that of 7-Zip Ultra, and megabytes per second, to pack and to unpack."""
    out = {}
    for _, _, presets in PROGRAMS:
        for name, *_ in presets:
            size = mean(tool(results, s, name)["size"] / tool(results, s, REFERENCE)["size"] for s in sets)
            out[name] = (size, *(mean(results[s]["bytes"] / 1e6 / tool(results, s, name)[what][0] for s in sets) for what in ("pack", "unpack")))
    return out


def page(height, theme, said, body):
    c = THEMES[theme]
    style = (f'text{{font:12px system-ui,-apple-system,"Segoe UI",sans-serif;fill:{c["second"]}}}.title{{font-size:15px;font-weight:600;fill:{c["ink"]}}}'
             f'.name{{font-weight:600;fill:{c["ink"]}}}.ink{{fill:{c["ink"]}}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img"><title>{escape(said)}</title>'
            f'<style>{style}</style>' + "".join(body) + "</svg>\n")


def text(x, y, s, kind="", anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}"' + (f' class="{kind}"' if kind else "") + (f' text-anchor="{anchor}"' if anchor != "start" else "") + f">{escape(s)}</text>"


def mark(shape, x, y, color, back):
    """A circle, a square or a triangle, each with a ring so that it stands out from the lines."""
    ring = f'fill="{color}" stroke="{back}" stroke-width="2"'
    if shape == "furl":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" {ring}/>'
    if shape == "zstd":
        return f'<rect x="{x - 5.5:.1f}" y="{y - 5.5:.1f}" width="11" height="11" rx="1.5" {ring}/>'
    return f'<path d="M{x:.1f} {y - 7:.1f}l7 12h-14z" {ring}/>'


def tradeoff(results, sets, theme):
    c, p = THEMES[theme], points(results, sets)
    left, gap, top, high = 52, 66, 84, 270
    wide = (WIDTH - left - gap - 16) / 2
    sizes = [x[0] for x in p.values()]
    low, most = math.floor(min(sizes) * 10) / 10, math.ceil(max(sizes) * 10) / 10
    y = lambda size: top + (most - size) / (most - low) * high
    out = [text(0, 16, "Down and to the right is better: smaller archives in less time", "title")]
    x = 0
    for name, key, _ in PROGRAMS:
        out += [mark(key, x + 7, 38, c[key], c["back"]), text(x + 20, 42, name, "name")]
        x += 82
    for half, title in enumerate(("To pack", "To unpack")):
        from_x = left + half * (wide + gap)
        speeds = [v[1 + half] for v in p.values()]
        begin, end = math.log10(min(speeds) / 1.35), math.log10(max(speeds) * 1.6)
        at = lambda speed: from_x + (math.log10(speed) - begin) / (end - begin) * wide
        out.append(text(from_x, top - 14, title + ", megabytes per second", "name"))
        step = 0.1 if most - low < 0.75 else 0.2
        for i in range(round((most - low) / step) + 1):
            v = low + i * step
            out.append(f'<path stroke="{c["line"]}" d="M{from_x:.1f} {y(v):.1f}h{wide:.1f}"/>')
            out.append(text(from_x - 8, y(v) + 4, f"{100 * v:.0f} %", "", "end"))
        for v in (1, 3, 10, 30, 100, 300, 1000, 3000):
            if begin <= math.log10(v) <= end:
                out += [f'<path stroke="{c["line"]}" d="M{at(v):.1f} {top + high}v5"/>', text(at(v), top + high + 19, f"{v:,}", "", "middle")]
        for name, key, presets in PROGRAMS:
            places = [(at(p[n][1 + half]), y(p[n][0])) for n, *_ in presets]
            out.append(f'<path fill="none" stroke="{c[key]}" stroke-width="2" stroke-opacity=".55" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in places) + '"/>')
        for name, key, presets in PROGRAMS:
            for n, called, *where in presets:
                a, b = at(p[n][1 + half]), y(p[n][0])
                out += [mark(key, a, b, c[key], c["back"]), text(a + dict(left=-13, right=13, below=0)[where[half]], b + (21 if where[half] == "below" else 4), called, "ink" if key == "furl" else "", dict(left="end", right="start", below="middle")[where[half]])]
    height = top + high + 56
    out.append(text(0, height - 6, f"Size of the archive: 100 % is 7-Zip at its strongest. Mean over {len(sets)} sets of data that Furl's methods were not chosen with; each counts the same."))
    said = "Size of the archive as a part of that of 7-Zip Ultra, and megabytes per second to pack and to unpack: " + "; ".join(
        f"{program} {called} {100 * p[n][0]:.0f} %, {p[n][1]:,.0f} and {p[n][2]:,.0f}" for program, _, presets in PROGRAMS for n, called, *_ in presets)
    return page(height, theme, said, out)


def shares(kinds, name):
    return sorted(k[name] / k[REFERENCE] - 1 for k in kinds.values())


def unseen(kinds, theme):
    c = THEMES[theme]
    left, gap, top, high, up, down = 52, 66, 76, 230, .5, -.6
    wide = (WIDTH - left - gap - 8) / 2
    y = lambda v: top + (up - max(min(v, up), down)) / (up - down) * high
    out, said = [text(0, 16, f"{len(kinds)} folders that Furl was not made with, one kind of files in each: every line is one of them", "title")], []
    for half, (name, called) in enumerate((("Furl -2", "Balanced"), ("Furl -3", "Maximum"))):
        all_, from_x = shares(kinds, name), left + half * (wide + gap)
        smaller, average = sum(v < 0 for v in all_), mean(1 + v for v in all_) - 1
        out.append(text(from_x, top - 34, f"{called} against 7-Zip Ultra", "name"))
        out.append(text(from_x, top - 16, f"smaller for {smaller}, larger for {len(all_) - smaller}; on average {abs(average):.1%} {'smaller' if average < 0 else 'larger'}".replace("%", " %")))
        for v in (.4, .2, 0, -.2, -.4, -.6):
            out.append(f'<path stroke="{c["second" if v == 0 else "line"]}" d="M{from_x:.1f} {y(v):.1f}h{wide:.1f}"/>')
            out.append(text(from_x - 8, y(v) + 4, "same" if v == 0 else f"{v:+.0%}".replace("%", " %").replace("-", "\u2212"), "", "end"))
        step = wide / len(all_)
        for color, part in ((c["furl"], [(i, v) for i, v in enumerate(all_) if v < 0]), (c["more"], [(i, v) for i, v in enumerate(all_) if v >= 0])):
            path = "".join(f"M{from_x + (i + .5) * step:.2f} {y(0):.1f}V{y(v):.1f}" for i, v in part)
            out.append(f'<path stroke="{color}" stroke-width="{step + .15:.2f}" d="{path}"/>')
        out.append(text(from_x + wide * .16, y(-.5) + 4, "Furl is smaller", "ink"))
        out.append(text(from_x + wide * .97, y(.3) + 4, "Furl is larger", "ink", "end"))
        beyond = sum(v > up for v in all_), sum(v < down for v in all_)
        said.append(f"Furl {called} is smaller than 7-Zip Ultra for {smaller} of {len(all_)}, from {-all_[0]:.0%} smaller to {all_[-1]:.0%} larger, {abs(average):.1%} {'smaller' if average < 0 else 'larger'} on average")
        note = [f"{n} of them {'is' if n == 1 else 'are'} beyond the {edge}" for n, edge in zip(beyond, ("top", "bottom")) if n]
        if note:
            out.append(text(from_x + wide, top + high + 18, "; ".join(note), "", "end"))
    return page(top + high + 30, theme, "; ".join(said), out)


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

    for theme in THEMES:
        put(os.path.join(DOCS, "images", f"tradeoff-{theme}.svg"), tradeoff(results, [s for s in sets if s not in MADE_WITH], theme))
        put(os.path.join(DOCS, "images", f"unseen-{theme}.svg"), unseen(kinds, theme))
    put(os.path.join(DOCS, "BENCHMARKS-KINDS.md"), all_kinds(kinds))
    written = tables(results, kinds)
    for path in (os.path.join(ROOT, "README.md"), os.path.join(DOCS, "BENCHMARKS.md")):
        with open(path, encoding="utf-8") as f:
            page_ = f.read()
        put(path, re.sub(r"(<!-- evidence: (\S+) -->)\n.*?(<!-- end -->)", lambda m: f"{m[1]}\n{written[m[2]]}\n{m[3]}", page_, flags=re.S))
    print(f"{len(sets)} sets, {sum(results[s]['bytes'] for s in sets) / 1e9:.1f} GB in {sum(results[s]['files'] for s in sets):,} files; {len(kinds)} kinds")
    for name, (size, pack, unpack) in points(results, [s for s in sets if s not in MADE_WITH]).items():
        print(f"  {name:24} {size:7.1%} {pack:8,.0f} {unpack:8,.0f} MB/s")
    print(written["sets"])


main()
