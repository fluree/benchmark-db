# benchmark-db

**Fluree is a multi-modal database with an RDF foundation, supporting SPARQL, Cypher,
GraphQL, and Fluree JSON-LD query.**
This repository contains reproducible benchmarks for [Fluree DB](https://github.com/fluree/db)
([docs](https://labs.flur.ee)) and other engines, with datasets, hardware, versions,
raw timings and setup commands.

| Across data models · [BSBM Explore](benchmarks/bsbm/cross-model/README.md) | RDF / SPARQL · [DBLP-core](benchmarks/sparqloscope/reports/dblp-core/REPORT.md) | Property graph / Cypher · [Pokec](benchmarks/benchgraph/reports/pokec/REPORT.md) |
|---|---|---|
| **1.58× Neo4j · 2.17× MongoDB · 5.89× MySQL · 6.19× PostgreSQL** peak throughput | **17.3× faster than QLever · 25.6× faster than Virtuoso** | **4.49–7.78× faster reads · 2.00–2.71× faster durable writes** than FalkorDB, Memgraph and Neo4j |
| Fluree **v5.0.1** · **9 databases, 4 data models** · same data, queries, driver and hardware | Fluree **v5.0.1** · 561 M triples · **105/105 queries complete** | Fluree **v5.0.1** · 1.6 M nodes / 30.6 M edges · **35/35 queries complete** |
| **2.08 M query mixes per hour** (14,424 queries/s) on 32 vCPU | **11.7 ms** penalized geometric-mean latency (P=2) | **1.34 ms reads · 2.47 ms durable writes**, geometric means at large scale |

Each comparison uses its own workload and protocol; timings are comparable within a
benchmark. **The DBLP-core and Pokec charts show latency (lower is faster); the BSBM
charts show throughput (higher is faster).** Per-query results and
correctness notes accompany each report.

## Across data models — BSBM Explore: 9 databases, same hardware

**Fluree v5.0.1 peaks at 2,077,040 query mixes per hour (14,424 queries/s) on a 32-vCPU
server**: 1.58× Neo4j's peak, 1.92× Memgraph's, 2.17× MongoDB's, 5.89× MySQL's, 6.19×
PostgreSQL's and 6.84× FalkorDB's. All nine databases ran the same Berlin SPARQL Benchmark
(BSBM) Explore workload at 100M scale, with the same data, the same query instances, the same
test driver and the same hardware, each in its own data model and query language: SPARQL,
Cypher, SQL or MongoDB's aggregation pipeline.

BSBM ships its workload both as SPARQL over RDF and as SQL over a relational schema, so
PostgreSQL and MySQL run the benchmark's own SQL queries. We ported the workload to Cypher
and to MongoDB's aggregation pipeline, and the ports, loaders and driver classes are
published with the results. In a validation run, all nine engines returned identical
per-query result counts on the eight queries whose results have the same shape in every
data model.

![BSBM 100M Explore throughput versus concurrent clients on a 32-vCPU database server for nine databases across four data models; Fluree v5.0.1 is highest at every client count; higher is faster](assets/bsbm-cross-model-clients-32v.svg)

Each point is the median of three repeats of about three minutes each, measured after a
restart and 1,000 warm-up mixes. Filled points passed every acceptance check; hollow points
on dashed segments missed one (repeats spread more than 5% or returned different result
counts). The database ran on an AWS `m7a.8xlarge` (32 vCPU / 128 GiB) with a separate
`m7a.8xlarge` driver host, one engine at a time. Explore is read-only; the full report also
covers a 16-vCPU server and lists every engine's settings. Virtuoso ran faster at high client
counts in our earlier BSBM run (below) than in this one; the full report has the details.

→ **[Full cross-model report](benchmarks/bsbm/cross-model/README.md)** ·
[reproduce with the published scripts](benchmarks/bsbm/cross-model/REPRODUCE.md) ·
[per-cell results](benchmarks/bsbm/cross-model/results/summary.tsv) ·
[raw driver XML](benchmarks/bsbm/cross-model/results/)

Fluree: v5.0.1, measured December 3, 2026. Other engines: November 14–20 and December 8,
2026, on the same hosts.

## Scale — Wikidata Graph Pattern Benchmark: 21.1 billion triples

**Fluree v5.0.1 answers all 850 queries over the full Wikidata dump, 21.1 billion
distinct triples, with a 13.9 ms geometric mean**, and 99.3% of queries finish in under
one second. The workload's 17 query families of 50 queries each cover stars, paths, joins,
triangles and squares (4-cycles), with every query a `SELECT * … LIMIT 1000`. This is a
Fluree-only measurement.

![WGPB on the full Wikidata dump: per-query median latency for all 850 queries, grouped by 17 graph-pattern families, Fluree v5.0.1; 13.9 ms geometric mean and 99.3% under one second; lower is faster](assets/wgpb-latency-by-family.svg)

The run used one warmup and three measured HTTP requests per query on an AWS
`r7a.8xlarge` (32 vCPU / 256 GiB), with no errors or timeouts. One query, `S4-02`, takes
12.9 s; it is the only one over 2 seconds, and its single solution was checked triple by
triple. The 21.512 billion input records reconcile to 21.127 billion distinct triples.

→ **[Full WGPB report](benchmarks/wgpb/reports/wikidata-all/REPORT.md)** ·
[raw timings and validation evidence](benchmarks/wgpb/reports/wikidata-all/evidence/README.md) ·
[the 850 queries](benchmarks/wgpb/queries/)

Fluree: v5.0.1, measured December 3, 2026, on a database imported fresh the day before.

## RDF / SPARQL — DBLP-core: 7 engines, matched hardware

**Fluree v5.0.1 answers all 105 queries with an 11.7 ms geometric mean** on
561 million triples. QLever averages 202.4 ms and Virtuoso 299.7 ms—**17.3× and
25.6× Fluree's latency**, respectively. All seven engines use matching AWS
`m7a.4xlarge` hardware (16 cores / 64 GB).

![DBLP-core geometric-mean query time, all 7 engines on matched hardware; lower is faster](assets/dblp-core-geomean.svg)

| metric | **Fluree v5.0.1** | QLever | Virtuoso | MillenniumDB | Jena | Oxigraph | Blazegraph |
|---|---|---|---|---|---|---|---|
| **queries passed** | **105/105** | 105/105 | 103/105 | 103/105 | 34/105 | 39/105 | 3/105 |
| **geo mean (P=2)** | **11.7 ms (1.0×)** | 202.4 ms (17.3×) | 299.7 ms (25.6×) | 1,664.2 ms (142.2×) | 67.7 s (5780.7×) | 87.0 s (7436.9×) | 332.9 s (28441.0×) |

_Geometric mean uses all 105 queries; failures count as 2× the 180-second timeout
(SPARQLoscope P=2). Lower is faster. The full report includes P=10 and per-query results._

→ **[Full DBLP-core report](benchmarks/sparqloscope/reports/dblp-core/REPORT.md)** ·
[per-engine raw TSVs](benchmarks/sparqloscope/reports/dblp-core/engines/) ·
[run metadata & setup facts](benchmarks/sparqloscope/reports/dblp-core/meta.json)

Fluree: v5.0.1, measured December 3, 2026, on a ledger freshly imported the same day.
Other engines: June 11, 2026, on the same instance class and dataset.
[Reproduce the Fluree v5.0.1 run](benchmarks/sparqloscope/reports/dblp-core/v501-release/REPORT.md).

## Property graph / Cypher — Pokec: reads and durable writes

> **Capacity matters: Fluree and Neo4j can store and query databases larger than RAM.**
> The Memgraph and FalkorDB configurations tested here keep the graph and indexes in RAM,
> so their capacity is bounded by available memory. Disk capacity and query memory still
> impose limits on disk-backed engines. See the [storage-mode comparison](benchmarks/benchgraph/README.md)
> for details, including Memgraph's separate on-disk mode, which was not tested.

**4.49–7.78× faster reads and 2.00–2.71× faster durable writes** on Pokec's
1.6 million nodes and 30.6 million edges, compared with FalkorDB, Memgraph and Neo4j.
Fluree has the lowest geometric-mean latency for both reads and writes at all three
measured scales. All four engines run on AWS `m7a.4xlarge` hardware (16 cores / 64 GB).

![Pokec reads across three graph sizes: Fluree v5.0.1 has the lowest geometric-mean latency at each scale; lower is faster](assets/pokec-reads-scaling.svg)

![Pokec durable writes across three graph sizes: Fluree v5.0.1 has the lowest geometric-mean latency at each scale; lower is faster](assets/pokec-writes-scaling.svg)

Geometric means of per-query medians: **27 reads and 8 writes**, measured separately
with persistent client connections. Every engine uses per-commit durable writes;
[syscall traces](benchmarks/benchgraph/reports/pokec/engines/durability/) document the
configured flush behavior. All 35 queries complete on every engine at every scale;
completion does not imply identical results. The
[report's correctness notes](benchmarks/benchgraph/reports/pokec/REPORT.md#5-methodology--caveats)
detail differences on two read queries at small/medium scale. Some individual queries
favor other engines; for example, FalkorDB's large-scale 100-row batch insert
(`unwind_range_vertex_write`) is 1.89× faster (3.53 vs 6.69 ms).

→ **[Full Pokec report](benchmarks/benchgraph/reports/pokec/REPORT.md)** ·
[results at all three scales & reproduction](benchmarks/benchgraph/README.md) ·
[raw timings](benchmarks/benchgraph/reports/pokec/engines/) ·
[run metadata](benchmarks/benchgraph/reports/pokec/meta.json)

Fluree: v5.0.1, measured December 3, 2026. Other engines:
September 11, 2026, on the same instance type.

## RDF / SPARQL throughput — BSBM: QLever and Virtuoso

**Fluree has the highest validated throughput in every comparison** with QLever
0.6.0 and Virtuoso 7.2.17 on the Berlin SPARQL Benchmark, single-client cells included, at
1M, 100M and 200M triples. On the SELECT-only Explore mix, Fluree's peak is **13.2×
Virtuoso's and 100× QLever's at 1M triples**, and **6.5× and 28× at 100M**, where Fluree
reaches **1,133,686 query mixes per hour** with 32 clients. Every Fluree cell completed with zero
timeouts and zero driver errors, with fsync enabled.

BSBM measures **throughput** on an e-commerce workload: each client repeatedly runs a mix
of query templates re-instantiated with random parameters, and the driver reports query
mixes per hour (QMpH). All three engines ran the same pinned driver, datasets, seed and
query mixes on an AWS `m7a.4xlarge` database with a separate `m7a.2xlarge` driver; every
cell is the median of three repeats. The full-Explore chart also shows Fluree alone at
**1B triples**, peaking at **149,576 QMpH** with 32 clients on an `r7a.4xlarge` (the same
16 vCPU with 128 GiB, because the 104 GB ledger is larger than 64 GiB); at 1B, durable
Explore-and-Update peaks at **9,041 QMpH** with 8 clients.

![BSBM full Explore mix throughput vs clients at 1M, 100M and 1B triples for Fluree v5.0.2 (diamonds: v5.0.1 cells) and Virtuoso 7.2.17 (Fluree only at 1B); higher is faster](assets/bsbm-explore-virtuoso-scaling.svg)

![BSBM Business Intelligence throughput vs clients at 1M triples for Fluree v5.0.2 (diamonds: v5.0.1 cells) and QLever 0.6.0; higher is faster](assets/bsbm-bi-1m-scaling.svg)

![BSBM Explore-and-Update throughput vs clients at 1M triples for Fluree v5.0.2 and Virtuoso 7.2.17; higher is faster](assets/bsbm-update-1m-scaling.svg)

Single-client results are closer, and Fluree still leads each one: its smallest lead is
**1.7× QLever** on single-client Business Intelligence at 200M triples (2.8× at 100M), and
on single-client SELECT and full Explore it is at least 2.6× Virtuoso (both at 200M). With
durable, fsync-before-acknowledgement writes, Fluree's Explore-and-Update throughput at 1M
is 5.7× Virtuoso's at one client and 9.4× at peak. Filled chart points passed every validation check; hollow points on dashed
segments have a median but failed a check; ✕ marks a cell where a repeat errored, so it
has no median. QLever 0.6.0 cannot return the RDF/XML the full Explore mix requires, and
Virtuoso's BI results at 1M are incorrect for one query, so not every engine appears in
every chart; the
[full report](benchmarks/bsbm/README.md#compared-with-qlever-and-virtuoso) lists the
coverage and caveats.

→ **[Full BSBM report](benchmarks/bsbm/README.md)** ·
[Fluree results at every scale and client count](benchmarks/bsbm/README.md#results--fluree-v502) ·
[cross-engine cells](benchmarks/bsbm/reports/v5.0.2/comparison.tsv) ·
[raw driver XML](benchmarks/bsbm/reports/v5.0.2/runs/)

Fluree: v5.0.2, measured December 7, 2026; read cells that keep their v5.0.1 figure
(measured December 3, 2026) are marked in the [report](benchmarks/bsbm/README.md#releases).
QLever and Virtuoso: measured September 2026, not re-run.

## Other benchmarks

These are separate measurements; each report records its own engine versions, hardware
and configuration. Wikidata-truthy was measured December 3, 2026, using Fluree v5.0.1
(the other engines in its report were measured in June 2026).

| Benchmark | Dataset | Fluree completed | Fluree geometric mean | Comparison |
|---|---|---:|---:|---|
| [Wikidata-truthy / SPARQLoscope — Fluree v5.0.1](benchmarks/sparqloscope/reports/wikidata-truthy/REPORT.md) | 8.181 B distinct triples | 105/105 | 148.1 ms | QLever: 25.9× the latency |

SPARQLoscope uses the penalized P=2 mean. The graph-pattern and Cypher benchmarks
use their own query sets and protocols; values are comparable within each benchmark.

## Reproduce DBLP-core

On Ubuntu 24.04 x86_64, with curl, pigz, Python 3, coreutils and xz-utils installed:

```bash
bash benchmarks/sparqloscope/reproduce-dblp-fluree.sh /path/to/new-run
```

The script installs the official Fluree v5.0.1 release binary, verifies the installer,
binary and dataset checksums, imports a fresh ledger, runs all 105 queries, and saves
timings and responses.
See the [run instructions](benchmarks/sparqloscope/reports/dblp-core/v501-release/REPORT.md)
for hardware requirements. Dataset sources are pinned under
[SPARQLoscope datasets](benchmarks/sparqloscope/datasets/), with copies in
`s3://fluree-benchmark-data/`.

To regenerate the DBLP report and SVG from the committed timing TSVs:

```bash
python3 common/generate_report.py benchmarks/sparqloscope/reports/dblp-core
python3 -c 'from common.make_charts import make_dblp_chart; make_dblp_chart()'
```

- [Native engine setup](common/engine-setup/)
- [SPARQL query runner](common/run_benchmark.sh): warmup, timed requests, timeout, saved responses.
- [Report generator](common/generate_report.py): aggregate, category and per-query comparisons.
- [DBLP chart generator](common/make_charts.py) and [Pokec line-chart generator](benchmarks/benchgraph/reports/pokec/make_scaling_charts.py): charts read the published TSVs and version metadata.

## Method

DBLP uses one warmup followed by the median of three measured requests per query,
with a 180-second timeout. HTTP timings include response transfer. Other engines'
protocol differences, including single-run or cold-cache measurements, are recorded
in the full report. Matched instance hardware does not eliminate host variation.

The DBLP and Wikidata query sets come from
[SPARQLoscope](https://github.com/ad-freiburg/sparqloscope). The property-graph suite
uses [benchgraph](https://memgraph.com/benchgraph) queries over Pokec, through
Fluree's HTTP Cypher endpoint and the other engines' native client protocols.

## Repository layout

- `benchmarks/sparqloscope/`: query sets, pinned datasets and multi-engine reports.
- `benchmarks/wgpb/`: 850 Wikidata graph-pattern queries and results.
- `benchmarks/benchgraph/`: Cypher/Pokec runner, queries and results.
- `benchmarks/bsbm/`: BSBM throughput harness, engine setup and results, including the
  [cross-model comparison](benchmarks/bsbm/cross-model/README.md).
- `common/`: SPARQL runner, report/chart generators and engine setup.
- `assets/`: generated SVG charts.
