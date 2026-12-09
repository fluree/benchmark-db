#!/usr/bin/env python3
"""Read pins.json and check generated data against it (used by the shell scripts).

  pins.py get <dotted.key>                 print one pinned value (e.g. images.neo4j, scales.100m.pc)
  pins.py check-data <scale> <data dir>    verify the parameter files (and, where pinned, the SQL dump) by SHA-256
  pins.py check-counts <scale> <counts.json>   verify a converter's counts.json against the pinned table row counts
  pins.py check-nt <scale> <dataset.nt>    verify the N-Triples file the RDF engines load (generate.sh --rdf)
"""
import hashlib
import json
import sys
from pathlib import Path

PINS = json.loads((Path(__file__).resolve().parent / 'pins.json').read_text())


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def get(key):
    v = PINS
    for part in key.split('.'):
        v = v[part]
    return v


def check_data(scale, data):
    s, data, bad = PINS['scales'][scale], Path(data), []
    for name, want in s['parameter_sha256'].items():
        got = sha256(data / name) if (data / name).exists() else 'missing'
        if got != want:
            bad.append(f'{name}: {got}')
    for name, want in s.get('dump_sha256', {}).items():
        got = sha256(data / 'dataset' / name) if (data / 'dataset' / name).exists() else 'missing'
        if got != want:
            bad.append(f'dataset/{name}: {got}')
    if bad:
        raise SystemExit(f'{scale} data does not match pins.json:\n  ' + '\n  '.join(bad))
    print(f'{scale}: parameter files' + (' and SQL dump' if 'dump_sha256' in s else '') + ' match pins.json')


def check_nt(scale, path):
    want = PINS['scales'][scale]['ntriples']
    got = sha256(path)
    if got != want['sha256']:
        raise SystemExit(f'{path}: SHA-256 {got} does not match pins.json')
    print(f"{scale}: N-Triples ({want['triples']:,} triples) match pins.json")


def check_counts(scale, counts):
    c, want = json.loads(Path(counts).read_text()), PINS['scales'][scale]['rows']
    got = {t: c.get('rows:' + t) for t in want}
    if 'embedded:types' in c:  # MongoDB: the two link tables are embedded arrays in products
        got['producttypeproduct'], got['productfeatureproduct'] = c['embedded:types'], c['embedded:features']
    bad = {t: (got[t], n) for t, n in want.items() if got[t] != n}
    if bad:
        raise SystemExit(f'row counts differ from pins.json (got, expected): {bad}')
    print(f'{scale}: all {len(want)} table row counts match pins.json')


if __name__ == '__main__':
    cmd, *args = sys.argv[1:]
    if cmd == 'get':
        v = get(args[0])
        print(v if not isinstance(v, (dict, list)) else json.dumps(v))
    elif cmd == 'check-data':
        check_data(*args)
    elif cmd == 'check-counts':
        check_counts(*args)
    elif cmd == 'check-nt':
        check_nt(*args)
    else:
        raise SystemExit(__doc__)
