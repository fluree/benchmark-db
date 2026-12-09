#!/usr/bin/env python3
"""Charts for the BSBM cross-model comparison, from results/summary.tsv (written by summarize.py).

  assets/bsbm-cross-model-c64.svg          grouped bars: QMpH at 64 clients, 16 vs 32 vCPU database server
  assets/bsbm-cross-model-clients-32v.svg  lines: QMpH vs concurrent clients, 32 vCPU database server
  assets/bsbm-cross-model-clients-16v.svg  lines: the same on the 16 vCPU server

Hand-rolled SVG in the style of the other BSBM charts (reports/v5.0.2/make_comparison_charts.py). Hue encodes the data
model and the marker shape the engine within it (nine engines would exceed a categorical palette's eight hues); every
line is also labelled directly. The four model hues pass the dataviz palette validator on the adjacent pairlist; orange
and yellow sit below 3:1 on white, so values are labelled and README.md has the tables. Hollow markers and dashed
segments mark cells that missed an acceptance check (see summarize.py); their median is still drawn.

  python3 make_charts.py
"""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "..", "..", "assets")
INK, MUTED, GRID = "#1e293b", "#64748b", "#e2e8f0"
FONT = "font-family='-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif'"
MODELS = {  # data model -> (label, hue)
    "rdf": ("RDF / SPARQL", "#0d9488"),
    "graph": ("property graph / Cypher", "#257de0"),
    "relational": ("relational / SQL", "#f47230"),
    "document": ("document / aggregation", "#f2a600"),
}
# results directory -> (chart label, data model, marker)
ENGINES = {
    "fluree": ("Fluree v5.0.1", "rdf", "circle"),
    "virtuoso": ("Virtuoso 7.2", "rdf", "square"),
    "oxigraph": ("Oxigraph 0.5", "rdf", "triangle"),
    "neo4j": ("Neo4j 5.26 Community", "graph", "circle"),
    "memgraph": ("Memgraph 3.11", "graph", "square"),
    "falkordb": ("FalkorDB 6.0", "graph", "triangle"),
    "mongodb": ("MongoDB 8.0", "document", "circle"),
    "postgres": ("PostgreSQL 16", "relational", "circle"),
    "mysql": ("MySQL 8.0", "relational", "square"),
}
col = lambda e: MODELS[ENGINES[e][1]][1]


def marker(shape, cx, cy, colour, filled, r=4.5, ring=True):
    fill, stroke, sw = (colour, "white" if ring else colour, 1.5) if filled else ("white", colour, 2)
    if shape == "square":
        return f"<rect x='{cx - r:.1f}' y='{cy - r:.1f}' width='{2 * r:.1f}' height='{2 * r:.1f}' rx='1' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>"
    if shape == "triangle":
        return (f"<path d='M{cx:.1f} {cy - r * 1.2:.1f} L{cx + r * 1.1:.1f} {cy + r * 0.8:.1f} L{cx - r * 1.1:.1f} {cy + r * 0.8:.1f} Z' "
                f"fill='{fill}' stroke='{stroke}' stroke-width='{sw}' stroke-linejoin='round'/>")
    return f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>"


def model_legend(s, x0, y0):
    x = x0
    for label, hue in MODELS.values():
        s.append(f"<rect x='{x}' y='{y0 - 10}' width='12' height='12' rx='2' fill='{hue}'/>")
        s.append(f"<text x='{x + 17}' y='{y0}' font-size='11.5' fill='{INK}'>{label}</text>")
        x += 17 + len(label) * 6.2 + 22
HERO = "fluree"
TIERS = {"16v": "16 vCPU", "32v": "32 vCPU"}
HOSTS = {"16v": "m7a.4xlarge (16 vCPU, 64 GiB)", "32v": "m7a.8xlarge (32 vCPU, 128 GiB)"}


ERRORED = set()


def load():
    cells = {}
    for r in csv.DictReader(open(os.path.join(HERE, "results", "summary.tsv")), delimiter="\t"):
        if not r["qmph_median"]:  # a repeat errored: no median to draw (README.md lists these cells)
            ERRORED.add((r["engine"], r["tier"], int(r["clients"])))
            continue
        cells[(r["engine"], r["tier"], int(r["clients"]))] = (float(r["qmph_median"]), r["accepted"] == "yes", float(r["spread_pct"]))
    return cells


def fmt(v):
    return f"{v / 1e6:.2f}M" if v >= 1e6 else f"{v / 1e3:.0f}k"


def tick(v):
    return "0" if v == 0 else (f"{v / 1e6:g}M" if v >= 1e6 else f"{v / 1e3:g}k")


def nice_axis(top):
    top *= 1.06
    mag = 10 ** math.floor(math.log10(top))
    for step in (0.1, 0.2, 0.25, 0.5, 1, 2):
        s = step * mag
        if math.ceil(top / s) <= 8:
            hi = math.ceil(top / s) * s
            return hi, [i * s for i in range(int(round(hi / s)) + 1)]
    return top, [0, top]


def svg(W, H):
    return [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' {FONT}>",
            f"<rect width='{W}' height='{H}' fill='white'/>"]


def tint(hexcol, a):  # mix with white
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(round(255 - (255 - x) * a) for x in (r, g, b))


def write(name, s):
    s.append("</svg>")
    open(os.path.join(ASSETS, name), "w").write("\n".join(s) + "\n")
    print("wrote", name)


def bars(cells, c=64):
    engines = [e for e in ENGINES if (e, "16v", c) in cells or (e, "32v", c) in cells]
    best = lambda e: max(cells.get((e, t, c), (0,))[0] for t in TIERS)
    order = sorted(engines, key=lambda e: -cells.get((e, "32v", c), cells.get((e, "16v", c)))[0])
    W, H = 1100, 580
    ML, MR, MT, MB = 70, 24, 140, 112
    pw, ph = W - ML - MR, H - MT - MB
    hi, ticks = nice_axis(max(best(e) for e in engines))
    y = lambda v: MT + ph * (1 - v / hi)
    s = svg(W, H)
    s.append(f"<text x='{ML}' y='28' font-size='17' font-weight='700' fill='{INK}'>BSBM 100M Explore · "
             f"{c} concurrent clients · 16 vs 32 vCPU database server</text>")
    s.append(f"<text x='{ML}' y='47' font-size='12' fill='{MUTED}'>25-query Explore mix · same data, queries and "
             f"driver for every engine · median of 3 repeats · separate driver host</text>")
    s.append(f"<text x='{ML}' y='72' font-size='13' font-weight='700' fill='{INK}'>HIGHER IS FASTER · QMpH "
             f"(query mixes per hour)</text>")
    lx = ML
    for t, a in (("16v", 0.42), ("32v", 1.0)):
        s.append(f"<rect x='{lx}' y='86' width='14' height='14' rx='2' fill='{tint(MUTED, a)}'/>")
        lab = f"{TIERS[t]} · {HOSTS[t]}"
        s.append(f"<text x='{lx + 20}' y='97' font-size='12' fill='{INK}'>{lab}</text>")
        lx += 20 + len(lab) * 6.6 + 26
    s.append(f"<text x='{lx}' y='97' font-size='11' fill='{MUTED}'>×N = 32 vCPU ÷ 16 vCPU</text>")
    model_legend(s, ML, 118)
    for t in ticks:
        s.append(f"<line x1='{ML}' y1='{y(t):.1f}' x2='{ML + pw}' y2='{y(t):.1f}' stroke='{GRID}'/>")
        s.append(f"<text x='{ML - 7}' y='{y(t) + 4:.1f}' font-size='10.5' fill='{MUTED}' text-anchor='end'>{tick(t)}</text>")
    s.append(f"<line x1='{ML}' y1='{MT + ph}' x2='{ML + pw}' y2='{MT + ph}' stroke='{MUTED}' stroke-opacity='0.5'/>")
    gw = pw / len(order); bw = min(44, gw * 0.3); flagged = False
    for i, e in enumerate(order):
        name, model, _ = ENGINES[e]; colour, cat = col(e), MODELS[model][0]
        cx = ML + gw * (i + 0.5)
        for j, (t, a) in enumerate((("16v", 0.42), ("32v", 1.0))):
            if (e, t, c) not in cells:
                continue
            q, ok, _ = cells[(e, t, c)]
            x0 = cx - bw - 1 + j * (bw + 2)
            top = y(q); r = 4
            s.append(f"<path d='M{x0:.1f} {MT + ph:.1f} V{top + r:.1f} Q{x0:.1f} {top:.1f} {x0 + r:.1f} {top:.1f} "
                     f"H{x0 + bw - r:.1f} Q{x0 + bw:.1f} {top:.1f} {x0 + bw:.1f} {top + r:.1f} V{MT + ph:.1f} Z' fill='{tint(colour, a)}'/>")
            mark = "" if ok else "†"; flagged |= not ok
            s.append(f"<text x='{x0 + bw / 2:.1f}' y='{top - 6:.1f}' font-size='{11.5 if e == HERO else 10.5}' "
                     f"font-weight='{700 if e == HERO and t == '32v' else 400}' fill='{INK}' text-anchor='middle'>{fmt(q)}{mark}</text>")
        s.append(f"<text x='{cx:.1f}' y='{MT + ph + 19}' font-size='12' font-weight='{700 if e == HERO else 600}' "
                 f"fill='{INK}' text-anchor='middle'>{name}</text>")
        s.append(f"<text x='{cx:.1f}' y='{MT + ph + 35}' font-size='10.5' fill='{MUTED}' text-anchor='middle'>{cat.split(' / ')[0]}</text>")
        if (e, "32v", c) in cells and (e, "16v", c) in cells:
            ratio = cells[(e, "32v", c)][0] / cells[(e, "16v", c)][0]
            s.append(f"<text x='{cx:.1f}' y='{MT + ph + 53}' font-size='12' font-weight='700' "
                     f"fill='{INK if ratio >= 1.5 else MUTED}' text-anchor='middle'>×{ratio:.2f}</text>")
    notes = []
    if flagged:
        notes.append("† the cell missed an acceptance check: repeats spread by more than 5%, or their result counts differed (median shown).")
    notes.append("MongoDB runs in Docker with a container memory limit: without one, mongod 8.0 sizes its tcmalloc "
                 "per-CPU caches to zero (SERVER-109273).")
    for k, line in enumerate(notes):
        s.append(f"<text x='{ML}' y='{H - 14 - 15 * (len(notes) - 1 - k)}' font-size='11' fill='{MUTED}'>{line}</text>")
    write(f"bsbm-cross-model-c{c}.svg", s)


def spread_labels(ys, gap, lo, hi):
    """Place labels as close as possible (least squares) to their lines' end points, at least `gap` apart and within
    [lo, hi]. Subtracting k*gap from the k-th lowest target turns the spacing rule into "non-decreasing", which
    pool-adjacent-violators solves exactly; clamping that solution to the bounds keeps it optimal. Only labels that
    actually collide move, and each colliding group centres on its lines instead of shifting the whole column."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    blocks = []  # [sum, count]
    for k, i in enumerate(order):
        blocks.append([ys[i] - k * gap, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s, n = blocks.pop(); blocks[-1][0] += s; blocks[-1][1] += n
    z = [b[0] / b[1] for b in blocks for _ in range(b[1])]
    top = hi - (len(ys) - 1) * gap
    placed = {i: min(max(z[k], lo), top) + k * gap for k, i in enumerate(order)}
    return [placed[i] for i in range(len(ys))]


def lines(cells, tier):
    clients = sorted({c for (e, t, c) in cells if t == tier})
    W, H = 960, 620
    ML, MR, MT, MB = 70, 230, 132, 92
    pw, ph = W - ML - MR, H - MT - MB
    hi, ticks = nice_axis(max(cells[k][0] for k in cells if k[1] == tier))
    x = lambda i: ML + pw * i / (len(clients) - 1)
    y = lambda v: MT + ph * (1 - v / hi)
    s = svg(W, H)
    s.append(f"<text x='{ML}' y='28' font-size='17' font-weight='700' fill='{INK}'>BSBM 100M Explore · "
             f"throughput vs concurrent clients, {TIERS[tier]} database server</text>")
    s.append(f"<text x='{ML}' y='47' font-size='12' fill='{MUTED}'>{HOSTS[tier]} database · separate driver host · "
             f"25-query Explore mix · median of 3 repeats</text>")
    s.append(f"<text x='{ML}' y='72' font-size='13' font-weight='700' fill='{INK}'>HIGHER IS FASTER · QMpH "
             f"(query mixes per hour)</text>")
    s.append(marker("circle", ML + 4, 88, MUTED, True) + f"<text x='{ML + 13}' y='92' font-size='11' fill='{MUTED}'>accepted cell</text>")
    s.append(f"<line x1='{ML + 104}' y1='88' x2='{ML + 124}' y2='88' stroke='{MUTED}' stroke-width='1.6' stroke-dasharray='4 3'/>"
             + marker("circle", ML + 114, 88, MUTED, False) +
             f"<text x='{ML + 131}' y='92' font-size='11' fill='{MUTED}'>missed a check: repeats spread over 5% or result counts differed (median shown)</text>")
    model_legend(s, ML, 116)
    for t in ticks:
        s.append(f"<line x1='{ML}' y1='{y(t):.1f}' x2='{ML + pw}' y2='{y(t):.1f}' stroke='{GRID}'/>")
        s.append(f"<text x='{ML - 7}' y='{y(t) + 4:.1f}' font-size='10.5' fill='{MUTED}' text-anchor='end'>{tick(t)}</text>")
    s.append(f"<line x1='{ML}' y1='{MT + ph}' x2='{ML + pw}' y2='{MT + ph}' stroke='{MUTED}' stroke-opacity='0.5'/>")
    for i, c in enumerate(clients):
        s.append(f"<text x='{x(i):.1f}' y='{MT + ph + 17}' font-size='10.5' fill='{MUTED}' text-anchor='middle'>{c}</text>")
    s.append(f"<text x='{ML + pw / 2:.1f}' y='{MT + ph + 36}' font-size='11' fill='{INK}' text-anchor='middle'>concurrent clients</text>")
    ends = []
    for e in sorted((e for e in ENGINES if any((e, tier, c) in cells for c in clients)), key=lambda e: e == HERO):
        colour, shape = col(e), ENGINES[e][2]; wd = 3.2 if e == HERO else 2
        pts = [(i, cells[(e, tier, c)]) for i, c in enumerate(clients) if (e, tier, c) in cells]
        for (i, a), (j, b) in zip(pts, pts[1:]):
            dash = "" if a[1] and b[1] else " stroke-dasharray='5 4'"
            s.append(f"<line x1='{x(i):.1f}' y1='{y(a[0]):.1f}' x2='{x(j):.1f}' y2='{y(b[0]):.1f}' stroke='{colour}' "
                     f"stroke-width='{wd}' stroke-linecap='round'{dash}/>")
        for i, (q, ok, _) in pts:
            s.append(marker(shape, x(i), y(q), colour, ok))
        peak_c, (peak, _, _) = max(((clients[i], v) for i, v in pts), key=lambda t: t[1][0])
        ends.append((e, y(pts[-1][1][0]), peak, peak_c))
    order = sorted(ends, key=lambda t: list(ENGINES).index(t[0]))
    ys = spread_labels([t[1] for t in order], 30, MT + 4, MT + ph)
    for (e, _, peak, pc), ly in zip(order, ys):
        name, colour, shape = ENGINES[e][0], col(e), ENGINES[e][2]
        s.append(f"<line x1='{ML + pw + 8}' y1='{ly:.1f}' x2='{ML + pw + 26}' y2='{ly:.1f}' stroke='{colour}' "
                 f"stroke-width='{4 if e == HERO else 2.5}' stroke-linecap='round'/>" + marker(shape, ML + pw + 17, ly, colour, True, ring=False))
        s.append(f"<text x='{ML + pw + 30}' y='{ly + 4:.1f}' font-size='12' font-weight='{700 if e == HERO else 400}' "
                 f"fill='{INK}'>{name}</text>")
        s.append(f"<text x='{ML + pw + 30}' y='{ly + 18:.1f}' font-size='10' fill='{MUTED}'>peak {peak:,.0f} @{pc}</text>")
    notes = [f"{ENGINES[e][0]} has no point at {c} clients: a repeat failed with an engine error, so the cell has no median."
             for (e, t, c) in sorted(ERRORED) if t == tier]
    notes.append("MongoDB runs in Docker with a container memory limit: without one, mongod 8.0 sizes its tcmalloc "
                 "per-CPU caches to zero (SERVER-109273).")
    for k, line in enumerate(notes):
        s.append(f"<text x='{ML}' y='{H - 14 - 15 * (len(notes) - 1 - k)}' font-size='11' fill='{MUTED}'>{line}</text>")
    write(f"bsbm-cross-model-clients-{tier}.svg", s)


if __name__ == "__main__":
    cells = load()
    bars(cells, 64); lines(cells, "32v"); lines(cells, "16v")
