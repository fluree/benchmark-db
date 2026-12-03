# benchmark-db

**Fluree is a multi-modal database with an RDF foundation, supporting SPARQL, Cypher,
GraphQL, and Fluree JSON-LD query.**
This repository contains reproducible benchmarks for [Fluree](https://labs.flur.ee)
and other engines, with datasets, hardware, versions, raw timings and setup commands.

| RDF / SPARQL · [DBLP-core](benchmarks/sparqloscope/reports/dblp-core/REPORT.md) | Property graph / Cypher · [Pokec](benchmarks/benchgraph/reports/pokec/REPORT.md) |
|---|---|
| **12.6× faster than QLever · 18.6× faster than Virtuoso** | **3.32–5.75× faster reads · 1.94–2.63× faster durable writes** than FalkorDB, Memgraph and Neo4j |
| Fluree **v4.2.8** · 561 M triples · **105/105 queries complete** | Fluree **v4.2.8** · 1.6 M nodes / 30.6 M edges · **35/35 queries complete** |
| **16.1 ms** penalized geometric-mean latency (P=2) | **1.81 ms reads · 2.54 ms durable writes**, geometric means at large scale |

Each comparison uses its own workload and protocol; timings are comparable within a
benchmark. **The DBLP-core and Pokec charts show latency (lower is faster); the BSBM
charts show throughput (higher is faster).** Per-query results and
correctness notes accompany each report.

## RDF / SPARQL — DBLP-core: 7 engines, matched hardware

**Fluree v4.2.8 answers all 105 queries with a 16.1 ms geometric mean** on
561 million triples. QLever averages 202.4 ms and Virtuoso 299.7 ms—**12.6× and
18.6× Fluree's latency**, respectively. All seven engines use matching AWS
`m7a.4xlarge` hardware (16 cores / 64 GB).

![DBLP-core geometric-mean query time, all 7 engines on matched hardware; lower is faster](assets/dblp-core-geomean.svg)

| metric | **Fluree v4.2.8** | QLever | Virtuoso | MillenniumDB | Jena | Oxigraph | Blazegraph |
|---|---|---|---|---|---|---|---|
| **queries passed** | **105/105** | 105/105 | 103/105 | 103/105 | 34/105 | 39/105 | 3/105 |
| **geo mean (P=2)** | **16.1 ms (1.0×)** | 202.4 ms (12.6×) | 299.7 ms (18.6×) | 1,664.2 ms (103.4×) | 67.7 s (4204.2×) | 87.0 s (5408.7×) | 332.9 s (20684.6×) |

_Geometric mean uses all 105 queries; failures count as 2× the 180-second timeout
(SPARQLoscope P=2). Lower is faster. The full report includes P=10 and per-query results._

→ **[Full DBLP-core report](benchmarks/sparqloscope/reports/dblp-core/REPORT.md)** ·
[per-engine raw TSVs](benchmarks/sparqloscope/reports/dblp-core/engines/) ·
[run metadata & setup facts](benchmarks/sparqloscope/reports/dblp-core/meta.json)

Fluree: v4.2.8, measured November 19, 2026, on the ledger imported
November 12, 2026 (not re-imported). Other engines: June 11, 2026, on the same
instance class and dataset.
[Reproduce the Fluree v4.2.8 run](benchmarks/sparqloscope/reports/dblp-core/v428-release/REPORT.md).

## Property graph / Cypher — Pokec: reads and durable writes

> **Capacity matters: Fluree and Neo4j can store and query databases larger than RAM.**
> The Memgraph and FalkorDB configurations tested here keep the graph and indexes in RAM,
> so their capacity is bounded by available memory. Disk capacity and query memory still
> impose limits on disk-backed engines. See the [storage-mode comparison](benchmarks/benchgraph/README.md)
> for details, including Memgraph's separate on-disk mode, which was not tested.

**3.32–5.75× faster reads and 1.94–2.63× faster durable writes** on Pokec's
1.6 million nodes and 30.6 million edges, compared with FalkorDB, Memgraph and Neo4j.
Fluree has the lowest geometric-mean latency for both reads and writes at all three
measured scales. All four engines run on AWS `m7a.4xlarge` hardware (16 cores / 64 GB).

![Pokec reads across three graph sizes: Fluree v4.2.8 has the lowest geometric-mean latency at each scale; lower is faster](assets/pokec-reads-scaling.svg)

![Pokec durable writes across three graph sizes: Fluree v4.2.8 has the lowest geometric-mean latency at each scale; lower is faster](assets/pokec-writes-scaling.svg)

Geometric means of per-query medians: **27 reads and 8 writes**, measured separately
with persistent client connections. Every engine uses per-commit durable writes;
[syscall traces](benchmarks/benchgraph/reports/pokec/engines/durability/) document the
configured flush behavior. All 35 queries complete on every engine at every scale;
completion does not imply identical results. The
[report's correctness notes](benchmarks/benchgraph/reports/pokec/REPORT.md#5-methodology--caveats)
detail differences on two read queries at small/medium scale. Some individual queries
favor other engines; for example, FalkorDB's large-scale 100-row batch insert
(`unwind_range_vertex_write`) is 2.38× faster (3.53 vs 8.39 ms).

→ **[Full Pokec report](benchmarks/benchgraph/reports/pokec/REPORT.md)** ·
[results at all three scales & reproduction](benchmarks/benchgraph/README.md) ·
[raw timings](benchmarks/benchgraph/reports/pokec/engines/) ·
[run metadata](benchmarks/benchgraph/reports/pokec/meta.json)

Fluree: v4.2.8, measured November 19, 2026. Other engines:
September 11, 2026, on the same instance type.

## RDF / SPARQL throughput — BSBM: QLever and Virtuoso

**Fluree v5.0.1 has the highest validated throughput in every comparison** with QLever
0.6.0 and Virtuoso 7.2.17 on the Berlin SPARQL Benchmark, single-client cells included, at
1M, 100M and 200M triples. On the SELECT-only Explore mix, Fluree's peak is **13.2×
Virtuoso's and 100× QLever's at 1M triples**, and **6.5× and 28× at 100M**, where Fluree
reaches **1,134,362 query mixes per hour** with 64 clients. Every Fluree cell completed with zero
timeouts and zero driver errors, with fsync enabled.

BSBM measures **throughput** on an e-commerce workload: each client repeatedly runs a mix
of query templates re-instantiated with random parameters, and the driver reports query
mixes per hour (QMpH). All three engines ran the same pinned driver, datasets, seed and
query mixes on an AWS `m7a.4xlarge` database with a separate `m7a.2xlarge` driver; every
cell is the median of three repeats.

![BSBM Explore SELECT subset throughput vs clients at 1M, 100M and 200M triples for Fluree v5.0.1, QLever 0.6.0 and Virtuoso 7.2.17; higher is faster](assets/bsbm-select-scaling.svg)

![BSBM full Explore mix throughput vs clients at 1M, 100M and 200M triples for Fluree v5.0.1 and Virtuoso 7.2.17; higher is faster](assets/bsbm-explore-virtuoso-scaling.svg)

![BSBM Business Intelligence throughput vs clients at 1M triples for Fluree v5.0.1 and QLever 0.6.0; higher is faster](assets/bsbm-bi-1m-scaling.svg)

![BSBM Explore-and-Update throughput vs clients at 1M triples for Fluree v5.0.1 and Virtuoso 7.2.17; higher is faster](assets/bsbm-update-1m-scaling.svg)

Single-client results are closer, and Fluree still leads each one: its smallest lead is
**1.7× QLever** on single-client Business Intelligence at 200M triples (2.8× at 100M), and
on single-client SELECT and full Explore it is at least 2.5× Virtuoso (both at 200M). With
durable, fsync-before-acknowledgement writes, Fluree's Explore-and-Update throughput at 1M
is 5.2× Virtuoso's at one client and 8.4× at peak. Filled chart points passed every validation check; hollow points on dashed
segments have a median but failed a check; ✕ marks a cell where a repeat errored, so it
has no median. QLever 0.6.0 cannot return the RDF/XML the full Explore mix requires, and
Virtuoso's BI results at 1M are incorrect for one query, so not every engine appears in
every chart; the
[full report](benchmarks/bsbm/README.md#compared-with-qlever-and-virtuoso) lists the
coverage and caveats.

→ **[Full BSBM report](benchmarks/bsbm/README.md)** ·
[Fluree results at every scale and client count](benchmarks/bsbm/README.md#results--fluree-v501) ·
[cross-engine cells](benchmarks/bsbm/reports/v5.0.1/comparison.tsv) ·
[raw driver XML](benchmarks/bsbm/reports/v5.0.1/runs/)

Fluree: v5.0.1, measured December 3, 2026. QLever and Virtuoso:
measured September 2026, not re-run.

## Other benchmarks

These are separate measurements; each report records its own engine versions, hardware
and configuration. WGPB was measured November 14, 2026, using Fluree v4.2.7;
Wikidata-truthy was measured November 19, 2026, using Fluree v4.2.8 (the other engines
in that report were measured in June 2026).

| Benchmark | Dataset | Fluree completed | Fluree geometric mean | Comparison |
|---|---|---:|---:|---|
| [Wikidata-truthy / SPARQLoscope — Fluree v4.2.8](benchmarks/sparqloscope/reports/wikidata-truthy/REPORT.md) | 8.181 B distinct triples | 105/105 | 270.9 ms | QLever: 14.1× the latency |
| [Wikidata Graph Pattern Benchmark — Fluree v4.2.7](benchmarks/wgpb/reports/wikidata-all/REPORT.md) | 21.127 B distinct triples | 850/850 | 14.364 ms | Fluree only |

WGPB uses the full Wikidata all-dump: 21.512 billion input records reconcile to
21.127 billion distinct triples. The run used one warmup and three measured HTTP
requests per query on an AWS `r7a.8xlarge` (32 vCPU / 256 GiB); 99.3% of per-query
medians were under one second, with no errors or timeouts.
[Raw timings and validation evidence](benchmarks/wgpb/reports/wikidata-all/evidence/README.md)
accompany the report.

SPARQLoscope uses the penalized P=2 mean. The graph-pattern and Cypher benchmarks
use their own query sets and protocols; values are comparable within each benchmark.

## Reproduce DBLP-core

On Ubuntu 24.04 x86_64, with curl, pigz, Python 3, coreutils and xz-utils installed:

```bash
bash benchmarks/sparqloscope/reproduce-dblp-fluree.sh /path/to/new-run
```

The script installs the official Fluree v4.2.8 release binary, verifies the installer,
binary and dataset checksums, imports a fresh ledger, runs all 105 queries, and saves
timings and responses.
See the [run instructions](benchmarks/sparqloscope/reports/dblp-core/v428-release/REPORT.md)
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
- `benchmarks/bsbm/`: BSBM throughput harness, engine setup and results.
- `common/`: SPARQL runner, report/chart generators and engine setup.
- `assets/`: generated SVG charts.
