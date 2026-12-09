#!/usr/bin/env python3
"""Chart for the WGPB Wikidata report, from engines/fluree_summary.tsv and meta.json.

  assets/wgpb-latency-by-family.svg   one dot per query (its median latency, log scale), grouped by the 17
                                      graph-pattern families, with each family's geometric mean, under a row of
                                      headline figures

One series (Fluree), so no legend box: a key line explains the marks. Dots are spread vertically within their row
(beeswarm) so that 50 queries per family stay visible; a dot's height inside its row carries no meaning. Each dot has
a <title> (query id and median) for viewers that show SVG tooltips.

  python3 make_chart.py
"""
import csv, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "..", "..", "..", "assets")
INK, MUTED, GRID, HUE = "#1e293b", "#64748b", "#e2e8f0", "#0d9488"
FONT = "font-family='-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif'"
GROUPS = [  # (group label, [(family, shape)])
    ("stars", [("T2", "subject out-star, 2"), ("T3", "subject out-star, 3"), ("T4", "subject out-star, 4"),
               ("TI2", "object in-star, 2"), ("TI3", "object in-star, 3"), ("TI4", "object in-star, 4")]),
    ("paths", [("P2", "path, length 2"), ("P3", "path, length 3"), ("P4", "path, length 4")]),
    ("joins", [("J3", "object-object join, 3"), ("J4", "object-object join, 4")]),
    ("triangles", [("Tr1", "triangle"), ("Tr2", "triangle, variant")]),
    ("squares", [("S1", "directed 4-cycle"), ("S2", "bipartite square"), ("S3", "mixed-direction 4-cycle"),
                 ("S4", "converging square")]),
]
LO, HI = 0.4, 25000.0  # ms, log axis


def geo(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def ms(v):
    return f"{v / 1000:.1f} s" if v >= 1000 else (f"{v:.1f} ms" if v >= 10 else f"{v:.2f} ms")


def beeswarm(xs, r, half):
    """Vertical offsets so that circles of radius r at the given x positions overlap as little as possible within
    +-half. Greedy, in x order: the first offset (0, +d, -d, +2d, ...) that clears every placed dot, else the least
    crowded one."""
    d, placed, out = 1.6, [], {}
    cands = [0.0] + [s * k * d for k in range(1, int(half / d) + 1) for s in (1, -1)]
    for i in sorted(range(len(xs)), key=lambda i: xs[i]):
        best, best_hits = 0.0, None
        for c in cands:
            hits = sum(1 for (px, py) in placed if abs(px - xs[i]) < 2 * r and (px - xs[i]) ** 2 + (py - c) ** 2 < (2 * r) ** 2)
            if hits == 0:
                best, best_hits = c, 0
                break
            if best_hits is None or hits < best_hits:
                best, best_hits = c, hits
        placed.append((xs[i], best)); out[i] = best
    return [out[i] for i in range(len(xs))]


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "engines", "fluree_summary.tsv")), delimiter="\t"))
    meta = json.load(open(os.path.join(HERE, "meta.json")))
    assert len(rows) == 850 and all(r["status"] == "200" for r in rows)
    fam = {}
    for r in rows:
        fam.setdefault(r["query_id"].split("-")[0], []).append((r["query_id"], float(r["median_ms"])))
    allv = [float(r["median_ms"]) for r in rows]
    triples, version = meta["dataset"]["triples"], meta["engine"]["version"]

    W, ML, MR = 960, 244, 104
    RH, GAP, MT = 23, 12, 214
    nrows = sum(len(g) for _, g in GROUPS)
    ph = nrows * RH + (len(GROUPS) - 1) * GAP
    H = MT + ph + 92
    pw = W - ML - MR
    x = lambda v: ML + pw * (math.log10(v) - math.log10(LO)) / (math.log10(HI) - math.log10(LO))
    s = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' {FONT}>",
         f"<rect width='{W}' height='{H}' fill='white'/>"]
    s.append(f"<text x='24' y='30' font-size='17' font-weight='700' fill='{INK}'>Wikidata Graph Pattern Benchmark · "
             f"Fluree {version} on {triples / 1e9:.1f} billion triples</text>")
    s.append(f"<text x='24' y='49' font-size='12' fill='{MUTED}'>Full Wikidata dump · 850 queries in 17 graph-pattern "
             f"families · SELECT * … LIMIT 1000 · median of 3 requests after 1 warmup · AWS r7a.8xlarge (32 vCPU, 256 GiB)</text>")

    # headline figures
    under1 = sum(1 for v in allv if v < 1000)
    tiles = [(f"{triples / 1e9:.1f} B", "distinct triples"),
             ("850 / 850", "queries completed, no errors"),
             (f"{geo(allv):.1f} ms", "geometric mean"),
             (f"{statistics_median(allv):.1f} ms", "median query"),
             (f"{100 * under1 / len(allv):.1f}%", f"under 1 second ({under1} of {len(allv)})")]
    tw = (W - 48) / len(tiles)
    for k, (big, small) in enumerate(tiles):
        tx = 24 + k * tw
        if k:
            s.append(f"<line x1='{tx - 14:.1f}' y1='70' x2='{tx - 14:.1f}' y2='118' stroke='{GRID}' stroke-width='1.5'/>")
        s.append(f"<text x='{tx:.1f}' y='100' font-size='28' font-weight='700' fill='{INK}'>{big}</text>")
        s.append(f"<text x='{tx:.1f}' y='118' font-size='11.5' fill='{MUTED}'>{small}</text>")

    s.append(f"<text x='24' y='156' font-size='13' font-weight='700' fill='{INK}'>LOWER IS FASTER · each query's "
             f"median latency, log scale</text>")
    s.append(f"<circle cx='29' cy='176' r='3.4' fill='{HUE}' fill-opacity='0.6'/>"
             f"<text x='38' y='180' font-size='11' fill='{MUTED}'>one query</text>"
             f"<line x1='112' y1='169' x2='112' y2='183' stroke='{INK}' stroke-width='2.4' stroke-linecap='round'/>"
             f"<text x='120' y='180' font-size='11' fill='{MUTED}'>family geometric mean (value at right)</text>")

    # axis grid
    for t, lab in ((1, "1 ms"), (10, "10 ms"), (100, "100 ms"), (1000, "1 s"), (10000, "10 s")):
        dash = " stroke-dasharray='5 4'" if t == 1000 else ""
        colour = MUTED if t == 1000 else GRID
        s.append(f"<line x1='{x(t):.1f}' y1='{MT - 8}' x2='{x(t):.1f}' y2='{MT + ph + 4}' stroke='{colour}' "
                 f"stroke-opacity='{0.7 if t == 1000 else 1}'{dash}/>")
        s.append(f"<text x='{x(t):.1f}' y='{MT + ph + 20}' font-size='10.5' fill='{MUTED}' text-anchor='middle'>{lab}</text>")
    s.append(f"<text x='{ML + pw / 2:.1f}' y='{MT + ph + 38}' font-size='11' fill='{INK}' text-anchor='middle'>"
             f"per-query median latency</text>")
    s.append(f"<text x='{W - MR + 16}' y='{MT - 12}' font-size='10.5' fill='{MUTED}'>geo mean</text>")

    y0 = MT
    for g, (glabel, fams) in enumerate(GROUPS):
        if g:
            y0 += GAP
        s.append(f"<text x='24' y='{y0 + RH / 2 + 4:.1f}' font-size='10.5' font-weight='700' fill='{MUTED}' "
                 f"letter-spacing='0.6'>{glabel.upper()}</text>")
        for f, shape in fams:
            cy = y0 + RH / 2
            qs = fam[f]
            assert len(qs) == 50, f
            s.append(f"<text x='108' y='{cy + 4:.1f}' font-size='11.5' font-weight='700' fill='{INK}'>{f}</text>")
            s.append(f"<text x='140' y='{cy + 4:.1f}' font-size='10.5' fill='{MUTED}'>{shape}</text>")
            xs = [x(v) for _, v in qs]
            offs = beeswarm(xs, 3.0, RH / 2 - 3.5)
            for (qid, v), px, oy in zip(qs, xs, offs):
                s.append(f"<circle cx='{px:.1f}' cy='{cy + oy:.1f}' r='3' fill='{HUE}' fill-opacity='0.55'>"
                         f"<title>{qid}: {ms(v)}</title></circle>")
            gm = geo([v for _, v in qs])
            s.append(f"<line x1='{x(gm):.1f}' y1='{cy - 9:.1f}' x2='{x(gm):.1f}' y2='{cy + 9:.1f}' stroke='{INK}' "
                     f"stroke-width='2.4' stroke-linecap='round'/>")
            s.append(f"<text x='{W - MR + 16}' y='{cy + 4:.1f}' font-size='11' fill='{INK}'>{ms(gm)}</text>")
            slow = max(qs, key=lambda t: t[1])
            if slow[1] > 5000:  # label the lone multi-second outlier
                s.append(f"<text x='{x(slow[1]) - 7:.1f}' y='{cy - 8:.1f}' font-size='10' fill='{MUTED}' "
                         f"text-anchor='end'>{slow[0]}: {ms(slow[1])}</text>")
            y0 += RH
    s.append(f"<text x='24' y='{H - 16}' font-size='11' fill='{MUTED}'>Fluree-only measurement on the Wikidata all-dump "
             f"of {meta['dataset']['version'].split(';')[0].replace('snapshot dated ', '')}: "
             f"{meta['dataset']['input_records']:,} input records, {triples:,} distinct triples. "
             f"No errors or timeouts.</text>")
    s.append("</svg>")
    out = os.path.join(ASSETS, "wgpb-latency-by-family.svg")
    open(out, "w").write("\n".join(s) + "\n")
    print("wrote", os.path.relpath(out))


def statistics_median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


if __name__ == "__main__":
    main()
