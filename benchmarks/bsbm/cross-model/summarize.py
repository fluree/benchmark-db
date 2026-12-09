#!/usr/bin/env python3
"""Summarise the cross-model results: one row per server size, engine and client count.

Reads results/<tier>/<engine>/cells.jsonl (the three repeats explore__c<N>__r1..r3 of every client count) and
writes results/summary.tsv. Throughput is the median of the three repeats. A cell is accepted when all three
repeats are valid (all mixes completed, no driver errors or timeouts), each ran at least 120 seconds, the repeats
are within 5% of each other ((max - min) / median), and they returned the same per-query result counts. The three
repeats run the same query instances (same seed, warm-up and mix count), so a correct engine returns identical
counts; Q9 and Q12 are excluded because the SPARQL driver counts their RDF/XML bytes. Cells that miss a check keep their median and are
marked in the report; the column `check` says which check they missed.

  python3 summarize.py [--results results]
"""
import argparse
import json
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIERS = {'16v': 'm7a.4xlarge (16 vCPU, 64 GiB)', '32v': 'm7a.8xlarge (32 vCPU, 128 GiB)'}
ENGINES = {  # results directory -> label (release measured)
    'fluree': 'Fluree v5.0.1',
    'neo4j': 'Neo4j 5.26.33 Community',
    'memgraph': 'Memgraph 3.11.0',
    'falkordb': 'FalkorDB 6.0.4',
    'mongodb': 'MongoDB 8.0.38',
    'postgres': 'PostgreSQL 16.15',
    'mysql': 'MySQL 8.0.46',
    'virtuoso': 'Virtuoso 7.2.17',
    'oxigraph': 'Oxigraph 0.5.13',
}
LABEL = re.compile(r'^explore__c(\d+)__(r[123])$')
COUNT_FIELDS = ('executecount', 'avgresults', 'minresults', 'maxresults')  # not aqet, a timing


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--results', type=Path, default=HERE / 'results')
    a = p.parse_args()
    rows = []
    for tier in TIERS:
        for eng, name in ENGINES.items():
            f = a.results / tier / eng / 'cells.jsonl'
            if not f.exists():
                continue
            reps = {}
            for line in f.open():
                r = json.loads(line)
                m = LABEL.match(r['label'])
                if m:
                    reps.setdefault(int(m[1]), {})[m[2]] = r
            for c in sorted(reps):
                rs = [reps[c][k] for k in ('r1', 'r2', 'r3') if k in reps[c]]
                check = []
                if any(not r.get('qmph') for r in rs):  # a repeat errored before the driver wrote its report
                    rows.append([tier, TIERS[tier], eng, name, c, len(rs), '', '', '', '', '', '', rs[0].get('runs'), 'no',
                                 'a repeat errored; no median'])
                    continue
                q = [r['qmph'] for r in rs]
                med = statistics.median(q)
                spread = (max(q) - min(q)) / med * 100 if med else float('nan')
                secs = min(r.get('seconds') or 0.0 for r in rs)
                if len(rs) < 3:
                    check.append('fewer than 3 repeats')
                if any(not r.get('valid') or r.get('timeouts') or r.get('driver_errors') for r in rs):
                    check.append('invalid repeat')
                if secs < 120:
                    check.append(f'repeat {secs:.0f} s < 120 s')
                if spread > 5:
                    check.append(f'spread {spread:.1f}% > 5%')
                counts = [{q: {k: v.get(k) for k in COUNT_FIELDS} for q, v in (r.get('result_counts') or {}).items()
                           if q not in ('9', '12')} for r in rs]
                if any(x != counts[0] for x in counts[1:]):
                    check.append('result counts differ between repeats')
                rows.append([tier, TIERS[tier], eng, name, c, len(rs), f'{med:.2f}', f'{min(q):.2f}', f'{max(q):.2f}',
                             f'{spread:.1f}', f'{med * 25 / 3600:.1f}', f'{secs:.0f}', rs[0].get('runs'),
                             'yes' if not check else 'no', '; '.join(check)])
    head = ['tier', 'server', 'engine', 'release', 'clients', 'repeats', 'qmph_median', 'qmph_min', 'qmph_max',
            'spread_pct', 'qps_median', 'min_repeat_seconds', 'mixes_per_repeat', 'accepted', 'check']
    out = a.results / 'summary.tsv'
    out.write_text('\n'.join('\t'.join(map(str, r)) for r in [head] + rows) + '\n')
    print(f'{out}: {len(rows)} cells, {sum(r[13] == "no" for r in rows)} not accepted')
    for r in rows:
        if r[13] == 'no':
            print('  ', r[0], r[2], 'c' + str(r[4]), r[14])


if __name__ == '__main__':
    main()
