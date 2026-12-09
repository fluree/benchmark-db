#!/usr/bin/env python3
"""Build the cross-model test driver on the load generator; the distributed toolkit stays intact.

The BSBM test driver (bsbmtools 0.2) already runs the Explore mix over JDBC in its SQL mode. This adds Cypher
(Neo4j, Memgraph, FalkorDB) and MongoDB transports to that same mode, so every engine gets the same parameter pool,
seed, warm-up, timing and result counting. The two source files that construct the SQL connection are taken from
the verified toolkit ZIP, patched to call CrossModelConnections.open() (see driver/), and compiled with the three
connection classes into bsbmtools-0.2/cross-model-classes. The pinned client JARs (JDBC, Neo4j, FalkorDB, MongoDB)
go to bsbmtools-0.2/cross-model-lib after a SHA-256 check. The Cypher and MongoDB Explore query sets and their
use-case files are installed next to the toolkit's own SQL ones.

  python3 benchmarks/bsbm/cross-model/prepare-driver.py
Result: bsbmtools-0.2/cross-model-driver.json (toolkit, javac, class and JAR hashes) and cross-model.patch.
"""
import argparse
import difflib
import hashlib
import json
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'pins.json').read_text())
p = argparse.ArgumentParser()
p.add_argument('--tools', type=Path, default=HERE.parent / 'bsbmtools-0.2')
tools = p.parse_args().tools.resolve()
archive = tools.parent / 'bsbmtools-v0.2.zip'


def sha(b):
    return hashlib.sha256(b).hexdigest()


if not archive.exists() or sha(archive.read_bytes()) != PINS['toolkit_zip_sha256']:
    raise SystemExit('Toolkit ZIP missing or not the pinned distribution: run benchmarks/bsbm/setup-bsbmtools.sh')
javac = subprocess.check_output(['javac', '-version'], text=True, stderr=subprocess.STDOUT).strip()
if not javac.startswith('javac 21.'):
    raise SystemExit(f'Use JDK 21; found {javac}')

prefix = 'bsbmtools-0.2/'
with zipfile.ZipFile(archive) as z:
    # The driver runs the distributed JARs and the toolkit's own SQL queries: check they are unmodified.
    for name in z.namelist():
        rel = name[len(prefix):]
        if not name.endswith('/') and rel.startswith(('lib/', 'queries/sql/', 'usecases/')):
            f = tools / rel
            if not f.exists() or sha(f.read_bytes()) != sha(z.read(name)):
                raise SystemExit(f'Toolkit file differs from the pinned distribution: {f}')
    original = {n: z.read(f'{prefix}src/benchmark/testdriver/{n}').decode() for n in ('TestDriver.java', 'ClientManager.java')}

# Single-line replacements (the sources have CRLF line endings).
PATCHES = {
    'ClientManager.java': [
        ('sConn = new SQLConnection(parent.sparqlEndpoint, parent.timeout, parent.driverClassName);',
         'sConn = CrossModelConnections.open(parent.sparqlEndpoint, parent.timeout, parent.driverClassName);', 1)],
    'TestDriver.java': [
        ('server = new SQLConnection(sparqlEndpoint, timeout,', 'server = CrossModelConnections.open(sparqlEndpoint, timeout,', 1),
        ('System.out.println("\\n" + testDriver.printResults(true));',
         'System.out.println("\\n" + testDriver.printResults(true)); CrossModelConnections.exitIfNotJdbc(testDriver.driverClassName);', 2)],
}
src = tools / 'cross-model-src/benchmark/testdriver'
shutil.rmtree(tools / 'cross-model-src', ignore_errors=True); src.mkdir(parents=True)
diff = []
for name, edits in PATCHES.items():
    text = original[name]
    for old, new, n in edits:
        if text.count(old) != n:
            raise SystemExit(f'{name}: expected {n} occurrence(s) of the patch site, found {text.count(old)}')
        text = text.replace(old, new)
    (src / name).write_text(text)
    diff += difflib.unified_diff(original[name].splitlines(True), text.splitlines(True), f'original/{name}', f'cross-model/{name}')
for f in sorted((HERE / 'driver').glob('*.java')):
    shutil.copy(f, src / f.name)
(tools / 'cross-model.patch').write_text(''.join(diff).replace('\r\n', '\n'))

lib = tools / 'cross-model-lib'; lib.mkdir(exist_ok=True)
jars = {}
for url, want in PINS['driver_jars'].items():
    jar = lib / url.rsplit('/', 1)[1]
    if not jar.exists() or sha(jar.read_bytes()) != want:
        urllib.request.urlretrieve(url, jar)
    if sha(jar.read_bytes()) != want:
        raise SystemExit(f'{jar.name}: SHA-256 does not match pins.json')
    jars[jar.name] = want

classes = tools / 'cross-model-classes'
shutil.rmtree(classes, ignore_errors=True); classes.mkdir()
subprocess.run(['javac', '-nowarn', '-encoding', 'UTF-8', '-cp', 'lib/*:cross-model-lib/*', '-d', str(classes)]
               + [str(f) for f in sorted(src.glob('*.java'))], cwd=tools, check=True)

# Query sets: Cypher (portable), Cypher for FalkorDB (portable + the files in cypher/queries-falkordb), MongoDB.
def install(dest, base, overrides=None):
    d = tools / dest
    shutil.rmtree(d, ignore_errors=True); shutil.copytree(base, d)
    for f in (sorted(overrides.glob('query*.txt')) if overrides else []):
        shutil.copy(f, d / f.name)
install('queries/cypher/explore', HERE / 'cypher/queries/explore')
install('queries/cypher/explore-falkordb', HERE / 'cypher/queries/explore', HERE / 'cypher/queries-falkordb')
install('queries/mongodb/explore', HERE / 'mongodb/queries/explore')
for name, qdir in (('cypher', 'queries/cypher/explore'), ('cypher-falkordb', 'queries/cypher/explore-falkordb'),
                   ('mongodb', 'queries/mongodb/explore')):
    (tools / f'usecases/explore/{name}.txt').write_text(f'querymix={qdir}\n')

record = dict(toolkit_sha256=PINS['toolkit_zip_sha256'], javac=javac, jars=jars,
              patch_sha256=sha((tools / 'cross-model.patch').read_bytes()),
              classes={str(c.relative_to(classes)): sha(c.read_bytes()) for c in sorted(classes.rglob('*.class'))})
(tools / 'cross-model-driver.json').write_text(json.dumps(record, indent=2) + '\n')
print(f'cross-model driver ready: {classes} ({len(record["classes"])} classes, {len(jars)} JARs, javac {javac[6:]})')
