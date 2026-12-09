#!/usr/bin/env python3
"""Run the published client-count sweep for one engine (run on the load generator).

For each client count: restart the engine (--start-command, which also checks row counts), run a calibration
pilot of max(100, 20 x clients) mixes, then three repeats of max(10 x clients, 100, the pilot's throughput over
180 s rounded down to 100) mixes, rounded up instead when rounding down would leave a repeat under 150 s (only very
slow cells; it changes none of the published cells). Every cell, pilot included, starts with
1,000 warm-up mixes after its restart.

  python3 run-sweep.py --engine neo4j --host 10.0.0.10 --data data/100m --out results/my-run/neo4j \\
      --start-command 'ssh 10.0.0.10 bash benchmark-db/benchmarks/bsbm/cross-model/server.sh start neo4j 100m {label}'

Results: <out>/cells/<label>.{xml,json,log,...} and one JSON line per cell in <out>/cells.jsonl.
Use --clients 1,4,8,16,32,64,128 to add 128 clients (the published 32-vCPU tier does).
"""
import argparse
import json
import math
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--engine', required=True)
    p.add_argument('--host', required=True)
    p.add_argument('--data', required=True)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--clients', default='1,4,8,16,32,64')
    p.add_argument('--warmups', type=int, default=1000)
    p.add_argument('--start-command', required=True,
                   help='shell command run before every cell to (re)start the engine; {label} is replaced by the cell label')
    a = p.parse_args()
    cells = a.out / 'cells'
    cells.mkdir(parents=True, exist_ok=True)

    def cell(label, clients, runs, minimum):
        start = a.start_command.replace('{label}', shlex.quote(label))
        print(f'== {a.engine} {label}: start engine', flush=True)
        subprocess.run(start, shell=True, check=True)
        print(f'== {a.engine} {label}: {runs} mixes, {clients} clients', flush=True)
        proc = subprocess.run([sys.executable, str(HERE / 'run-cell.py'), '--engine', a.engine, '--host', a.host,
                               '--data', a.data, '--clients', str(clients), '--runs', str(runs),
                               '--warmups', str(a.warmups), '--minimum-seconds', str(minimum),
                               '--output', str(cells / label)], text=True, capture_output=True)
        if proc.returncode not in (0, 2):
            sys.stderr.write(proc.stdout + proc.stderr)
            raise SystemExit(f'run-cell.py failed for {label}')
        rec = json.loads(Path(cells / f'{label}.json').read_text())
        rec.pop('driver', None)
        with (a.out / 'cells.jsonl').open('a') as f:
            f.write(json.dumps(rec) + '\n')
        print(f'   qmph {rec.get("qmph", 0):,.0f}  seconds {rec.get("seconds")}  valid {rec["valid"]}  '
              f'timeouts {rec.get("timeouts")}', flush=True)
        return rec

    for c in (int(x) for x in a.clients.split(',')):
        pilot = cell(f'explore__c{c}__pilot', c, max(100, 20 * c), 0)
        if not pilot.get('qmph'):
            print(f'pilot failed at {c} clients; skipping', flush=True)
            continue
        target = pilot['qmph'] * 180 / 3600
        runs = max(10 * c, int(target / 100) * 100, 100)
        if runs * 3600 / pilot['qmph'] < 150:
            runs = max(runs, math.ceil(target / 100) * 100)
        for k in (1, 2, 3):
            cell(f'explore__c{c}__r{k}', c, runs, 120)


if __name__ == '__main__':
    main()
