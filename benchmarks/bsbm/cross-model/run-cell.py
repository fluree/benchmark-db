#!/usr/bin/env python3
"""One measured cell of BSBM Explore against one of the cross-model engines (run on the load generator, Linux).

The stock BSBM test driver: same parameter files, seed (808080), 300-s query timeout, 24-GiB driver heap and result
accounting for every engine. SQL, Cypher and MongoDB engines use its SQL mode, built by prepare-driver.py; only the
transport differs. SPARQL engines (Virtuoso, Oxigraph) use its SPARQL mode over HTTP with the keep-alive patch built by
../capacity/prepare-driver.py, the exact command of the published Fluree cells. Every client count, one included, uses
-mt and the driver's measured wall time.

  python3 run-cell.py --engine neo4j --host 10.0.0.10 --data data/100m --clients 16 --runs 20000 \\
      --warmups 1000 --output results/my-run/neo4j/explore__c16__r1

Writes <output>.xml (driver result), .log, .gc.log, .time and .json (command, counts, validation) and prints
the JSON. Exit 0 = valid and long enough; 2 = invalid (errors, timeouts, missing mixes) or under --minimum-seconds.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as E
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINES = {  # engine -> (driver name for -dbdriver, URL template, use-case file)
    'postgres': ('org.postgresql.Driver', 'jdbc:postgresql://{host}:5432/benchmark?user=bsbm&password=bsbm', 'usecases/explore/sql.txt'),
    'mysql': ('com.mysql.cj.jdbc.Driver', 'jdbc:mysql://{host}:3306/benchmark?user=bsbm&password=bsbm&useSSL=false&allowPublicKeyRetrieval=true', 'usecases/explore/sql.txt'),
    'neo4j': ('cypher-bolt', 'bolt://{host}:7687', 'usecases/explore/cypher.txt'),
    'memgraph': ('cypher-bolt', 'bolt://{host}:7687', 'usecases/explore/cypher.txt'),
    'falkordb': ('cypher-falkordb', 'redis://{host}:6379/bsbm', 'usecases/explore/cypher-falkordb.txt'),
    'mongodb': ('mongo', 'mongodb://{host}:27017/bsbm', 'usecases/explore/mongodb.txt'),
}
SPARQL = {  # engine -> (endpoint URL template, default graph or None)
    'virtuoso': ('http://{host}:8182/sparql', 'http://bsbm.org/'),
    'oxigraph': ('http://{host}:8182/query', None),
}
MIX = 25  # Explore: 25 query executions per mix (11 active templates; the supplied mix does not run Q6)
ERRORS = re.compile(r'Exception|Error for Query|OutOfMemoryError|Could not connect|Communications link failure|Connection refused|'
                    r'SAX Error|Query execution error|Could not read result|Received error code')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--engine', required=True, choices=list(ENGINES) + list(SPARQL))
    p.add_argument('--host', required=True, help='database host (private IP)')
    p.add_argument('--data', required=True, type=Path, help='generate.sh output for the loaded scale (holds the *.dat files)')
    p.add_argument('--clients', required=True, type=int)
    p.add_argument('--runs', required=True, type=int)
    p.add_argument('--warmups', required=True, type=int)
    p.add_argument('--output', required=True, type=Path, help='unique output prefix, no extension')
    p.add_argument('--minimum-seconds', type=float, default=120, help='0 for calibration pilots')
    p.add_argument('--tools', type=Path, default=HERE.parent / 'bsbmtools-0.2')
    a = p.parse_args()
    if a.clients < 1 or a.runs < 1 or a.warmups < 0:
        p.error('clients and runs must be positive; warmups cannot be negative')
    tools, data, out = a.tools.resolve(), a.data.resolve(), a.output.resolve()
    sparql = a.engine in SPARQL
    build = 'capacity-driver.json' if sparql else 'cross-model-driver.json'
    if not (tools / build).exists():
        p.error('run ../capacity/prepare-driver.py first' if sparql else 'run prepare-driver.py first')
    if Path(f'{out}.json').exists() or Path(f'{out}.xml').exists():
        p.error('output already exists; use a new prefix for each cell')
    out.parent.mkdir(parents=True, exist_ok=True)
    log4j = '-Dlog4j.configuration=file:' + str(HERE.parent / 'capacity/log4j-warn.xml')
    common = ['benchmark.testdriver.TestDriver', '-idir', str(data), '-runs', str(a.runs), '-w', str(a.warmups),
              '-seed', '808080', '-t', '300000', '-o', f'{out}.xml', '-mt', str(a.clients)]
    if sparql:  # the published Fluree command (../capacity/run-cell.py), plus the default graph where one is needed
        url, graph = SPARQL[a.engine]
        cmd = (['java', '-cp', 'capacity-classes:.:lib/*', '-Xmx24G', '-Dbsbm.keepAlive=true', '-Dhttp.maxConnections=256',
                log4j, f'-Xlog:gc:file={out}.gc.log'] + common[:3] + ['-ucf', 'usecases/explore/sparql.txt'] + common[3:]
               + (['-dg', graph] if graph else []) + [url.format(host=a.host)])
    else:
        driver, url, usecase = ENGINES[a.engine]
        cmd = (['java', '-cp', 'cross-model-classes:.:lib/*:cross-model-lib/*', '-Xmx24G', log4j, f'-Xlog:gc:file={out}.gc.log']
               + common[:3] + ['-ucf', usecase] + common[3:] + ['-sql', '-dbdriver', driver, url.format(host=a.host)])
    rec = dict(label=out.name, engine=a.engine, workload='explore', clients=a.clients, runs=a.runs, warmups=a.warmups,
               operations_per_mix=MIX, minimum_seconds=a.minimum_seconds, command=cmd,
               driver=json.loads((tools / build).read_text()),
               started_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    Path(f'{out}.json').write_text(json.dumps(rec, indent=2) + '\n')
    with Path(f'{out}.log').open('w') as log:
        proc = subprocess.run(['/usr/bin/time', '-v', '-o', f'{out}.time', 'timeout', '--kill-after=30', '10800'] + cmd,
                              cwd=tools, stdout=log, stderr=subprocess.STDOUT)
    rec.update(process_exit=proc.returncode, valid=False, ended_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    rec['driver_errors'] = bool(ERRORS.search(Path(f'{out}.log').read_text(errors='replace')))
    try:
        root = E.parse(f'{out}.xml').getroot()
        mix = root.find('querymix')
        qs = [q for q in root.findall('queries/query') if int(q.findtext('executecount') or 0) > 0]
        rec.update(qmph=float(mix.findtext('qmph')), seconds=float(mix.findtext('actualtotalruntime')),
                   completed_mixes=int(mix.findtext('querymixruns')),
                   executions=sum(int(q.findtext('executecount')) for q in qs),
                   timeouts=sum(int(q.findtext('timeoutcount')) for q in qs),
                   result_counts={q.attrib['nr']: {k: q.findtext(k) for k in
                                  ('executecount', 'avgresults', 'minresults', 'maxresults', 'aqet')} for q in qs})
        rec['qps'] = rec['qmph'] * MIX / 3600
        rec['valid'] = (proc.returncode == 0 and not rec['driver_errors'] and rec['completed_mixes'] == a.runs
                        and rec['executions'] == MIX * a.runs and rec['timeouts'] == 0)
        rec['duration_passed'] = rec['seconds'] >= a.minimum_seconds
    except Exception as e:  # no or unreadable XML: the run failed
        rec['parse_error'] = str(e)
    Path(f'{out}.json').write_text(json.dumps(rec, indent=2) + '\n')
    print(json.dumps({k: v for k, v in rec.items() if k not in ('command', 'driver', 'result_counts')}))
    sys.exit(0 if rec['valid'] and rec.get('duration_passed') else 2)


if __name__ == '__main__':
    main()
