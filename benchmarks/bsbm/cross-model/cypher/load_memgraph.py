#!/usr/bin/env python3
"""Print the Memgraph load script for the converted BSBM graph (same CSVs as the Neo4j import):
indexes on every label's nr, LOAD CSV per node file with typed conversions, then relationships matched by nr.
Loads in IN_MEMORY_ANALYTICAL mode (Memgraph's recommended bulk-import mode) and switches back to the default
IN_MEMORY_TRANSACTIONAL mode before any query is measured.

  python3 load_memgraph.py <csv dir> <path of that dir inside the container> | mgconsole
"""
import csv, sys
from pathlib import Path

CONV = {'int': 'toInteger({})', 'double': 'toFloat({})', 'date': 'date({})', 'localdatetime': 'localDateTime({})'}

def col(h):
    """'nr:ID(Product)' -> ('nr', 'int'); 'propertyNum1:int' -> ('propertyNum1', 'int'); 'label' -> ('label', None)."""
    name, _, typ = h.partition(':')
    if typ.startswith('ID('): typ = 'int'
    return name, (typ or None)

def main(src, mount):
    src = Path(src)
    out = ['STORAGE MODE IN_MEMORY_ANALYTICAL;']
    nodes = sorted(src.glob('node_*.csv'))
    for f in nodes:
        out.append(f'CREATE INDEX ON :{f.stem[5:]}(nr);')
    for f in nodes:
        label = f.stem[5:]
        header = next(csv.reader(f.open()))
        props = []
        for h in header:
            name, typ = col(h)
            v = f'row.`{h}`'
            props.append(f'{name}: ' + (CONV[typ].format(v) if typ else v))
        out.append(f'LOAD CSV FROM "{mount}/{f.name}" WITH HEADER NULLIF "" AS row CREATE (:{label} {{{", ".join(props)}}});')
    for f in sorted(src.glob('rel_*.csv')):
        rtype = f.stem[4:]
        s, e = next(csv.reader(f.open()))
        sl, el = s[s.index('(') + 1:-1], e[e.index('(') + 1:-1]
        out.append(f'LOAD CSV FROM "{mount}/{f.name}" WITH HEADER AS row '
                   f'MATCH (a:{sl} {{nr: toInteger(row.`{s}`)}}), (b:{el} {{nr: toInteger(row.`{e}`)}}) CREATE (a)-[:{rtype}]->(b);')
    out.append('STORAGE MODE IN_MEMORY_TRANSACTIONAL;')
    print('\n'.join(out))

if __name__ == '__main__':
    main(*sys.argv[1:])
