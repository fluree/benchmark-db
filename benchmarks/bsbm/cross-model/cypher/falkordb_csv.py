#!/usr/bin/env python3
"""Rewrite the converted BSBM CSVs (neo4j-admin headers) into falkordb-bulk-insert --enforce-schema headers and print
the loader arguments. Data rows are copied unchanged. FalkorDB's bulk loader has no temporal column type, so
date and localdatetime columns are loaded as ISO-8601 strings (they sort and compare chronologically).

  python3 falkordb_csv.py <csv dir> <out dir>   -> prints: --nodes-with-label L file ... --relations-with-type T file ...
"""
import shutil, sys
from pathlib import Path

TYPES = {'int': 'INT', 'double': 'DOUBLE', 'date': 'STRING', 'localdatetime': 'STRING', '': 'STRING'}

def head(h):
    name, _, typ = h.partition(':')
    if typ.startswith(('ID(', 'START_ID(', 'END_ID(')): return h
    return f'{name}:{TYPES[typ]}'

def main(src, out):
    src, out = Path(src), Path(out); out.mkdir(parents=True, exist_ok=True)
    args = []
    for f in sorted(src.glob('*.csv')):
        with f.open(encoding='utf-8') as i, (out / f.name).open('w', encoding='utf-8') as o:
            o.write(','.join(head(h) for h in i.readline().rstrip('\n').split(',')) + '\n')
            shutil.copyfileobj(i, o, 16 << 20)
        kind, name = f.stem.split('_', 1)
        args += ['--nodes-with-label' if kind == 'node' else '--relations-with-type', name, str(out / f.name)]
    print(' '.join(args))

if __name__ == '__main__':
    main(*sys.argv[1:])
