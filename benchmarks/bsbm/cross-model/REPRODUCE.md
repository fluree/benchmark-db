# Reproducing the BSBM cross-model results

This guide runs the published 100M Explore sweep on PostgreSQL, MySQL, Neo4j, Memgraph, FalkorDB, MongoDB, Virtuoso
and Oxigraph. To reproduce Fluree's cells, follow the [main BSBM report](../README.md) and its
[capacity protocol](../capacity/README.md) at the same scale. The results and method are described in
[README.md](README.md).

## Hosts

You need two Ubuntu 24.04 amd64 hosts in the same subnet: a database host and a driver host. The published tiers used:

| Tier | Database host | Driver host |
|---|---|---|
| 16 vCPU | AWS m7a.4xlarge (16 vCPU, 64 GiB), 500-GB gp3 at 6,000 IOPS and 500 MiB/s | m7a.2xlarge (8 vCPU, 32 GiB), 150-GB gp3 |
| 32 vCPU | the same host resized to m7a.8xlarge (32 vCPU, 128 GiB) | the same host resized to m7a.8xlarge |

The engine settings are fixed for a 64-GiB database host at both tiers. On a smaller host, lower the memory settings
first; [server.sh](server.sh) reads `NEO4J_HEAP`, `NEO4J_PAGECACHE`, `MONGO_CACHE_GB`, `MONGO_MEMORY` and
`VIRTUOSO_SETTINGS`, and [sql/](sql/) holds the PostgreSQL and MySQL settings.

The driver host must reach these ports on the database host:

| Engine | Port |
|---|---|
| PostgreSQL | 5432 |
| MySQL | 3306 |
| Neo4j and Memgraph (Bolt) | 7687 |
| FalkorDB | 6379 |
| MongoDB | 27017 |
| Virtuoso and Oxigraph (SPARQL over HTTP) | 8182 |

The driver host also needs SSH access to the database host, to restart the engine before each cell. None of the
engines has authentication enabled, so keep the database host on a private network.

## 1. Both hosts: tools and data

```bash
git clone https://github.com/fluree/benchmark-db.git && cd benchmark-db
sudo apt-get update
sudo apt-get install -y openjdk-21-jdk-headless unzip python3 python3-venv curl jq sysstat
bash benchmarks/bsbm/cross-model/generate.sh 100m
```

`generate.sh` downloads and verifies the BSBM toolkit (bsbmtools 0.2), then runs its generator at the 100M scale
(`-fc -pc 284826 -s sql`). It writes the SQL dump and the driver's parameter files to
`benchmarks/bsbm/cross-model/data/100m/` and checks the parameter files against [pins.json](pins.json). Use `1m`
instead of `100m` for a quick functional run.

For Virtuoso and Oxigraph, run `generate.sh 100m --rdf` on the database host. It also writes the same scale as
N-Triples (`-s nt`, 100,000,748 triples, about 25 GB) to `data/100m/rdf/dataset.nt` and checks it against its pinned
SHA-256. That is the file Fluree's published 100M cells loaded.

## 2. Database host: install and load each engine

```bash
X=benchmarks/bsbm/cross-model
for e in postgres mysql neo4j memgraph falkordb mongodb virtuoso oxigraph; do
  bash $X/server.sh install $e
  bash $X/server.sh load $e 100m
done
```

What each step does:

- **`install`**
  - PostgreSQL and MySQL: installs the Ubuntu package with the settings in [sql/](sql/). The published runs used
    PostgreSQL 16.15 and MySQL 8.0.46, as recorded in `pins.json`. Ubuntu may ship a newer patch release.
  - Neo4j, Memgraph, FalkorDB and MongoDB: pulls the Docker image by the digest in `pins.json`.
  - FalkorDB also gets `falkordb-bulk-loader` in a Python virtual environment.
  - Virtuoso: installs the Ubuntu package that provides the `isql` administration client. The server itself comes from
    the official 7.2.17 release, downloaded and checked by SHA-256 during `load`.
  - Oxigraph: downloads the official 0.5.13 Linux binary and checks its SHA-256.
- **`load`**
  - Converts the dump where an engine needs another format: property-graph CSVs for the three graph engines, JSON
    documents for MongoDB. Each conversion is checked against the pinned per-table row counts.
  - Loads the data and builds the indexes.
  - Virtuoso: creates a fresh database with [../engines/setup-virtuoso.sh](../engines/setup-virtuoso.sh) (the 64-GiB
    profile), applies `VIRTUOSO_SETTINGS`, then bulk-loads with [../engines/load-virtuoso.sh](../engines/load-virtuoso.sh)
    (16 parallel loaders) into the graph `http://bsbm.org/` and checks the triple count.
  - Oxigraph: bulk-loads 16 parts of the file in parallel with `oxigraph load`, then checks the triple count.
  - Persists the store and records load times and sizes in `~/bsbm-cross-model/records/`.

PostgreSQL and MySQL hold one scale at a time. If the driver host is in another subnet, set
`BSBM_CLIENT_CIDR=<its network>` before `server.sh install postgres` (the default, `samenet`, admits the database
host's own subnets).

**MongoDB ran on the 6.8 LTS kernel.** The published MongoDB cells were measured on Ubuntu's 6.8 AWS kernel, not the
7.0 kernel the Ubuntu 24.04 image boots by default (README.md explains why). To match them, boot 6.8 before
measuring MongoDB:

```bash
sudo apt-get install -y linux-image-aws-lts-24.04
K=$(ls /boot | sed -n 's/^vmlinuz-\(6\.8\.0-[0-9]*-aws\)$/\1/p' | sort -V | tail -1)
echo "GRUB_DEFAULT=\"Advanced options for Ubuntu>Ubuntu, with Linux $K\"" | sudo tee /etc/default/grub.d/99-bench-kernel.cfg
sudo update-grub && sudo reboot
```

`server.sh start` applies MongoDB's transparent-huge-page settings on every start, because they reset on reboot.

## 3. Driver host: build the driver

```bash
python3 benchmarks/bsbm/cross-model/prepare-driver.py
python3 benchmarks/bsbm/capacity/prepare-driver.py     # for Virtuoso and Oxigraph
```

The second command builds the SPARQL driver Fluree's published cells used: the stock driver with the capacity
protocol's HTTP keep-alive patch, compiled into `bsbmtools-0.2/capacity-classes`. `run-cell.py` uses it for the two
SPARQL engines, with exactly Fluree's command line plus the default graph for Virtuoso.

This builds the BSBM test driver with the Cypher and MongoDB transports. It takes the driver's two connection sites
from the verified toolkit ZIP and patches them to call [CrossModelConnections](driver/CrossModelConnections.java).
It compiles the result into `bsbmtools-0.2/cross-model-classes`, next to the untouched toolkit. It also downloads
the pinned client JARs (JDBC, Neo4j, FalkorDB and MongoDB drivers) and checks their SHA-256, and installs the Cypher
and MongoDB query sets. The build record, with class and JAR hashes, is `bsbmtools-0.2/cross-model-driver.json`, and
the patch is `bsbmtools-0.2/cross-model.patch`.

## 4. Driver host: run the sweep

For each engine:

```bash
DB=10.0.0.10   # the database host's private IP
X=benchmarks/bsbm/cross-model
python3 $X/run-sweep.py --engine neo4j --host $DB --data $X/data/100m --out my-results/16v/neo4j \
  --start-command "ssh $DB bash benchmark-db/$X/server.sh start neo4j 100m {label}"
```

For each client count (1, 4, 8, 16, 32 and 64 by default), the sweep does the following:

1. Restarts the engine through `--start-command`. `server.sh start` stops every engine, starts this one from its
   loaded store, waits until it answers and checks its row counts.
2. Runs a calibration pilot.
3. Runs three repeats sized to about 180 seconds each.

Every cell starts with 1,000 warm-up mixes. The repeat size is rounded down to 100 mixes, or up when rounding down would
leave a repeat under 150 seconds; that only happens for the slowest cells (Oxigraph at one client). The published
32-vCPU tier adds 128 clients:
`--clients 1,4,8,16,32,64,128`. A published sweep took 1.1 to 2.3 hours per engine and tier for the first six engines
and about 3 hours for Oxigraph. Slow engines take longest, because their 1,000 warm-up mixes are slow at low client
counts: at one client Oxigraph spends about 18 minutes warming up per cell.

Each cell writes the driver's XML report, its log, GC log, resource usage and a JSON record to `<out>/cells/`, and
appends the record to `<out>/cells.jsonl`. To summarise a results directory with the same layout as
[results/](results/) (`<tier>/<engine>/cells.jsonl`):

```bash
python3 $X/summarize.py --results my-results
```

To run a single cell, call `run-cell.py` directly. For example, to check result counts against the published
validation run (100 single-client mixes, compare with the `explore__c1__pilot` records in `results/`):

```bash
python3 $X/run-cell.py --engine postgres --host $DB --data $X/data/100m --clients 1 --runs 100 \
  --warmups 1000 --minimum-seconds 0 --output my-results/check/postgres-c1
```

## Telemetry

The published runs recorded CPU and memory on both hosts. To do the same, run `mpstat 10` on both hosts and
`pidstat -h -u -r 10` on the database host during a sweep.

## How these scripts relate to the published runs

The Virtuoso and Oxigraph cells were measured with these public scripts (December 2026), with two exceptions on the
Virtuoso host: its N-Triples file was generated with the same generator command outside `generate.sh` and checked
against the same SHA-256, and the load's final triple count stalled once (README.md, *Virtuoso restarts*), so it
was completed by hand after a restart. The other six engines' cells were measured with internal scripts from
November 2026. For those six, these public scripts use the same images,
settings, queries, driver classes and cell protocol. Two things differ:

- **PostgreSQL load.** The published PostgreSQL store was loaded from the MySQL tables
  (`SELECT ... INTO OUTFILE`, then `COPY`). `server.sh` streams the same dump straight into `COPY`. Both give
  identical rows, and both are checked against the same row counts.
- **One driver build.** The published runs built one driver per transport (SQL, Cypher, MongoDB) from the same
  connection classes. `prepare-driver.py` builds a single driver that chooses the transport from `-dbdriver`. The
  query path inside each transport is unchanged.
