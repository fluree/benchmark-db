# BSBM — Berlin SPARQL Benchmark

**Fluree v5.0.1 completed every BSBM cell — Explore, the SELECT-only Explore subset,
Business Intelligence and Explore-and-Update at 1M, 100M and 200M triples — with zero
timeouts and zero driver errors.** At 100M triples, single-client Explore ran at
**67,047 QMpH** and peaked at **1,077,360 QMpH (7,482 queries/s)** with 64 clients, on one
AWS `m7a.4xlarge` (16 vCPU / 64 GiB) with fsync enabled. Explore also ran at **1B
triples**: every cell completed with zero timeouts, peaking at **149,576 QMpH
(1,039 queries/s)** with 32 clients on one `r7a.4xlarge` (the same 16 vCPU, with
128 GiB). Measured December 3, 2026; every figure is the median of three repeats.

[Summary grid](reports/v5.0.1/summary.tsv) ·
[Per-query latencies](reports/v5.0.1/per_query.tsv) ·
[Raw driver XML](reports/v5.0.1/runs/) ·
[Capacity protocol](capacity/README.md)

The [Berlin SPARQL Benchmark](http://wbsg.informatik.uni-mannheim.de/bizer/berlinsparqlbenchmark/)
(Bizer & Schultz) runs an **e-commerce** workload — products, vendors, offers,
reviews, reviewers — driven by BSBM's own Java test driver. Unlike
[SPARQLoscope](../sparqloscope/), which times fixed queries, BSBM measures
**throughput**: each client repeatedly runs a query mix whose templates are
re-instantiated with random parameters, and the driver reports **QMpH** (query
mixes per hour). QpS = QMpH × operations per mix / 3600.

## Compared with QLever and Virtuoso

**Fluree v5.0.1 had the highest validated throughput in every comparison below,
single-client cells included.** On the SELECT-only Explore subset, Fluree's peak was
**13.2×** Virtuoso 7.2.17's and **100×** QLever 0.6.0's at 1M triples, and **6.5×** and
**28×** at 100M. Single-client results are closer: on the SELECT subset Fluree was 2.9×
Virtuoso at 100M and 2.5× at 200M, and on the full Explore mix 2.5× Virtuoso at 200M.
On single-client BI, Fluree was 2.8× QLever at 100M and 1.7× at 200M.

All three engines ran the same pinned driver, datasets, seed, timeout and query mixes on the
same host types: an `m7a.4xlarge` database and a separate `m7a.2xlarge` driver per scale,
every cell the median of three repeats. Fluree was measured December 3, 2026; QLever and
Virtuoso were measured in September 2026 and were not re-run.

![BSBM Explore SELECT subset throughput vs clients at 1M, 100M and 200M triples for Fluree v5.0.1, QLever 0.6.0 and Virtuoso 7.2.17; higher is faster](../../assets/bsbm-select-scaling.svg)

![BSBM full Explore mix throughput vs clients at 1M, 100M and 1B triples for Fluree v5.0.1 and Virtuoso 7.2.17 (Fluree only at 1B); higher is faster](../../assets/bsbm-explore-virtuoso-scaling.svg)

![BSBM Business Intelligence throughput vs clients at 1M triples for Fluree v5.0.1 and QLever 0.6.0; higher is faster](../../assets/bsbm-bi-1m-scaling.svg)

![BSBM Explore-and-Update throughput vs clients at 1M triples for Fluree v5.0.1 and Virtuoso 7.2.17; higher is faster](../../assets/bsbm-update-1m-scaling.svg)

Filled points passed every check: three repeats finished, per-query result counts were
identical across repeats, and the spread was 5% or less. Hollow points on dashed segments
have a median but failed a check; ✕ marks a cell where a repeat errored, so there is no
median. Every cell and its status are in [`comparison.tsv`](reports/v5.0.1/comparison.tsv).

QMpH; **bold = fastest in the row**; the client count of each peak is in parentheses.

**Explore SELECT subset**

| scale | cell | Fluree v5.0.1 | QLever 0.6.0 | Virtuoso 7.2.17 |
|---|---|--:|--:|--:|
| 1M | 1 client | **256,359** | 3,337 | 50,083 |
| 1M | peak | **5,830,306** (64) | 58,328 (32) | 443,024 (16) |
| 100M | 1 client | **69,785** | 2,831 | 24,161 |
| 100M | peak | **1,134,362** (64) | 40,022 (128) | 175,510 (64) |
| 200M | 1 client | **45,133** | 2,637 | 18,309 |
| 200M | peak | **736,800** (32) | 33,642 (128) | no validated cell above 1 client |

**Full Explore mix** (Virtuoso only; validated Virtuoso cells)

| scale | clients | Fluree v5.0.1 | Virtuoso 7.2.17 |
|---|--:|--:|--:|
| 1M | 1 | **227,481** | 45,245 |
| 1M | 8 | **1,665,573** | 314,279 |
| 100M | 1 | **67,047** | 16,724 |
| 100M | 8 | **479,331** | 49,395 |
| 200M | 1 | **43,053** | 17,515 |
| 200M | 8 | **325,547** | 34,659 |

**Business Intelligence**

| scale | clients | Fluree v5.0.1 | QLever 0.6.0 | Virtuoso 7.2.17 |
|---|--:|--:|--:|--:|
| 1M | 1 | **10,489** | 775 | incorrect results |
| 1M | 32 | **91,147** | 26,098 | incorrect results |
| 100M | 1 | **115.7** | 41.0 | failed |
| 200M | 1 | **58.7** | 33.8 | failed |

**Explore-and-Update, 1M** (every write fsynced before acknowledgement)

| cell | Fluree v5.0.1 | Virtuoso 7.2.17 |
|---|--:|--:|
| 1 client | **72,993** | 13,940 |
| peak | **214,387** (16) | 25,405 (8) |

Coverage and caveats:

- **Virtuoso.** Most Explore and SELECT cells at 16+ clients, and at 200M from 4 clients,
  returned different per-query result counts across repeats or spread more than 5%; the
  1M SELECT and 100M full-Explore 64-client cells had an errored repeat. Its BI Q5 returns
  an empty result for every product type at 1M, so its BI throughput is not equivalent
  work ([details](reports/engine-comparison/BI-Q5-CORRECTNESS.md)); BI at 100M and 200M
  did not complete (Q4 timeouts).
- **QLever.** The full Explore mix needs RDF/XML `DESCRIBE`/`CONSTRUCT` responses that
  QLever 0.6.0 does not return to the driver, so it runs only the SELECT subset. BI at
  100M and 200M completed only at 1 client; the 4–32 client cells failed repeatedly.
  Update was not run: durable fsync-before-acknowledgement updates have not been
  established for QLever 0.6.0. Its SELECT 200M 4-client cell spread 10.7%.
- **Fluree.** Every charted Fluree cell passed every check. The single-client Update runs
  at 100M and 200M spread 7.2% and 6.9% across repeats; they are flagged in
  `comparison.tsv` and not charted.
- **Client counts.** QLever's 100M and 200M SELECT sweeps and Fluree's 1M Explore and
  SELECT sweeps include 128 clients because their 64-client throughput beat 32 clients by
  more than 5%; Virtuoso's did not.
- **Reproduce.** Engine setup is pinned in [`engines/README.md`](engines/README.md).
  `python3 reports/v5.0.1/collect_comparison.py` rebuilds `comparison.tsv` from the run
  archives (QLever and Virtuoso rows are carried over when the archives are absent); `python3 reports/v5.0.1/make_comparison_charts.py` redraws the charts.

## Results — Fluree v5.0.1

### Explore — QMpH

The 25-query Explore mix (11 active templates) of product lookups, reviews and offers.

| clients | 1M | 100M | 200M | 1B † |
|--:|--:|--:|--:|--:|
| 1 | 227,481 | 67,047 | 43,053 | 10,396 |
| 4 | 897,272 | 268,605 | 173,942 | 40,098 |
| 8 | 1,665,573 | 479,331 | 325,547 | 77,373 |
| 16 | 2,680,025 | 829,077 | 553,530 | 139,851 |
| 32 | 4,694,992 | 1,074,532 | **704,602** | **149,576** |
| 64 | **5,163,052** | **1,077,360** | 682,011 | 147,587 |
| 128 | 5,048,404 | — | — | — |

At 100M, 200M and 1B, throughput plateaus at 32 clients: c64 is within 3.2% of c32. At 1M,
c64 was 10.0% above c32, so the sweep was extended to the protocol's 128-client point;
c128 came in 2.2% below c64, so the 1M peak is at 64 clients. Peak queries/s: 35,855 (1M), 7,482 (100M), 4,893 (200M), 1,039 (1B).

† 1B ran on an `r7a.4xlarge` (the same 16 vCPU AMD EPYC as `m7a.4xlarge`, with 128 GiB
instead of 64), because its 104 GB ledger is larger than 64 GiB. Only Explore was run at 1B.
With 5× the data of 200M, single-client throughput is 4.1× lower and the peak 4.7× lower.
Most of the added work is in Q5 and Q3, whose single-client times grew 6.0× and 4.9× from
200M; the lookup queries (Q2, Q7–Q12) grew 1.2–1.5×.

### Explore SELECT subset — QMpH

The Explore mix without its two RDF-returning templates (Q9 `DESCRIBE`, Q12 `CONSTRUCT`):
20 SELECT queries per mix. It is the common read mix for engines that cannot return the
RDF/XML the full Explore mix requires.

| clients | 1M | 100M | 200M |
|--:|--:|--:|--:|
| 1 | 256,359 | 69,785 | 45,133 |
| 4 | 1,028,032 | 281,526 | 181,440 |
| 8 | 1,908,039 | 511,762 | 337,877 |
| 16 | 3,067,762 | 878,894 | 589,980 |
| 32 | 5,373,841 | 1,133,686 | **736,800** |
| 64 | **5,830,306** | **1,134,362** | 717,018 |
| 128 | 5,712,014 | — | — |

At 100M and 200M, c64 is within 2.7% of c32. At 1M, c64 was 8.5% above c32, so the
sweep was extended to 128 clients; c128 came in 2.0% below c64, so the 1M peak is at 64 clients. Peak queries/s: 32,391 (1M),
6,302 (100M), 4,093 (200M).

### Business Intelligence — QMpH

The 15-query BI mix (8 analytic GROUP BY / aggregate templates). At 100M and 200M
several BI queries aggregate over most of the dataset, so absolute QMpH is low.

| clients | 1M | 100M | 200M |
|--:|--:|--:|--:|
| 1 | 10,489 | 115.7 | 58.7 |
| 4 | 37,635 | 399.8 | 131.3 |
| 8 | 66,885 | 742.4 | 280.0 |
| 16 | **91,823** | 1,353.0 | 471.3 |
| 32 | 91,147 | **1,451.2** | **666.9** |

At 200M, 32 clients run up to seven simultaneous copies of the heaviest BI query
(Q8 over `ProductType1`).

### Explore-and-Update

The 30-operation mix interleaves Explore reads with five SPARQL Updates. Mixed
operations/s counts every read and write in the mix; it is **not write TPS**.
Every write is fsynced before acknowledgement. Each figure is the median of three
complete runs, each starting from a fresh copy of the imported store.

| scale | clients | QMpH | mixed ops/s | range (ops/s) |
|---|--:|--:|--:|--:|
| 1M | 1 | 72,993 | 608.28 | 605.22–609.79 |
| 1M | 4 | 169,157 | 1,409.64 | 1,393.31–1,417.68 |
| 1M | 8 | 205,388 | 1,711.57 | 1,699.44–1,723.81 |
| 1M | 16 | **214,387** | **1,786.56** | 1,762.05–1,813.41 |
| 1M | 32 | 201,992 | 1,683.27 | 1,659.84–1,685.21 |
| 1M | 64 | 201,724 | 1,681.03 | 1,673.84–1,719.88 |
| 100M | 1 | 22,054 | 183.78 | 172.41–185.64 |
| 200M | 1 | 13,414 | 111.78 | 104.24–111.94 |

At 100M and 200M, Update ran **three full runs at one client** — 400 measured mixes
(12,000 operations) per run — with no multi-client sweep at those scales:

| scale | run 1 | run 2 | run 3 | median | measured seconds per run |
|---|--:|--:|--:|--:|--:|
| 100M | 172.41 | 183.78 | 185.64 | **183.78** | 70 / 65 / 65 |
| 200M | 104.24 | 111.78 | 111.94 | **111.78** | 115 / 107 / 107 |

Mixed ops/s. These runs vary more than the read cells (coefficient of variation
4.0% at both 100M and 200M); at both scales the first run was the slowest.

### Single-client per-query latency

Median of the three repeats' average query execution times (ms). All scales,
workloads and client counts are in [`per_query.tsv`](reports/v5.0.1/per_query.tsv).

| Explore query | Q1 | Q2 | Q3 | Q4 | Q5 | Q7 | Q8 | Q9 | Q10 | Q11 | Q12 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100M | 4.53 | 1.17 | 5.57 | 3.51 | 11.45 | 1.06 | 0.70 | 0.35 | 0.60 | 0.39 | 0.47 |
| 1B | 10.93 | 1.76 | 46.29 | 17.90 | 120.93 | 1.83 | 1.16 | 0.85 | 1.12 | 1.25 | 1.12 |

| BI query (100M) | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| ms | 2,318 | 55 | 2,263 | 2,970 | 1,967 | 81 | 2,099 | 13,122 |

## Validation

- **Completeness.** Every repeat of every cell finished with zero timeouts
  (300-second per-query cap) and no driver errors.
- **Repeatability.** Across three repeats, max − min is within 4.2% of the median for
  every Explore cell, 2.3% for the SELECT subset and 3.8% for BI. 1M Update spread
  0.8–2.9%; the single-client Update runs spread 7.2% at 100M and 6.9% at 200M. Every
  Explore, SELECT and BI cell returned identical per-query result-count summaries across
  its repeats.
- **BI Q7 row counts.** Q7 ranks products by offer count and keeps the top 1,000,
  with no tie-breaker, so correct executions can select different tied products and
  return different row counts. Row counts were identical across the three repeats of
  every BI cell here. Q7 responses from this release were not separately validated
  against an independently rebuilt answer set.
- **Update persistence.** After each Update run, the triple count was identical
  before and after a graceful restart (100M: 99,967,221; 200M: 199,998,114). These
  are graceful-restart checks, not power-loss tests.
- **Update triple counts.** The final counts equal the starting count plus the triples
  of the 800 measured insert payloads minus 10 triples for each effective offer delete.
  At 200M the count is exact with all 1,200 deletes effective (199,922,567 + 87,547 −
  12,000); at 100M one delete matched nothing (99,891,833 + 87,378 − 11,990). The insert
  payloads contain no duplicate triples and none already in the dataset. BSBM draws a
  delete's offer from a range that includes offers in payloads not yet inserted, and
  such a delete matches nothing. At 1M that is about 12% of deletes and depends on
  how clients interleave, so 1M final counts are identical across repeats at 1 and 4
  clients and differ by 10–20 triples (one or two offers) from 8 clients up.
- **Update result counts.** Per-query average result counts differed between some
  Update repeats (1M at 4+ clients).

## Method

Protocol details are in [`capacity/README.md`](capacity/README.md). In summary:

- **Hosts.** Database: AWS `m7a.4xlarge` (16 vCPU AMD EPYC, 64 GiB), gp3 at
  6,000 IOPS / 500 MiB/s (500 GB at 1M and 200M, 700 GB at 100M), Ubuntu 24.04. The driver runs on a **separate**
  `m7a.2xlarge` in the same availability zone, one database/generator pair per scale.
  Only one measured workload runs per pair at a time, and each read cell starts a fresh
  server process followed by a triple-count check. At 1B the database host was an
  `r7a.4xlarge` (16 vCPU AMD EPYC, 128 GiB), gp3 at 6,000 IOPS / 500 MiB/s (1,020 GB),
  with the same driver host type.
- **Driver.** bsbmtools v0.2 with a transport-only HTTP keep-alive patch
  (`capacity/prepare-driver.py`; query semantics unchanged), JDK 21, 24 GiB heap,
  seed 808080, 300-second query timeout.
- **Explore and SELECT subset.** A single-client qualification cell (1,000 warmup /
  100 measured mixes), then per client count 1,000 warmup mixes and a fixed mix count
  calibrated to about 180 seconds (minimum 120 s), three repeats at 1/4/8/16/32/64
  clients, plus 128 clients at 1M. Cells ran 154–188 seconds, except the 1B
  single-client cell, which ran 346–349 seconds because of the 1,000-mix minimum.
  At 1B only Explore was run.
- **BI.** Two warmup mixes, then a fixed count of at least 2 × clients mixes, three
  repeats at 1/4/8/16/32 clients. Cells ran 140–349 seconds.
- **Mix counts.** The fixed per-cell mix counts are in the `measured_mixes` column of
  [`summary.tsv`](reports/v5.0.1/summary.tsv); each was calibrated from that cell's own
  pilot with the formulas in the capacity protocol. Four cells were re-run: the 1M BI
  4-client cell ran 114 seconds (under the 120-second minimum) and was recalibrated to
  1,896 mixes; the 1M Update 16-client cell and the 200M BI 1- and 8-client cells spread
  more than 5% and were re-run with the same counts. The published figures are the
  re-runs.
- **Update.** Two mutating warmup mixes plus 400 measured mixes, three repeats. Each
  repeat restores an untouched store and runs a read preparation (1,000 warmup +
  100 measured SELECT mixes) first. Clients: 1/4/8/16/32/64 at 1M; 1 at 100M and 200M.
  The 100M/200M stores hold out 1,000 insert payloads (99,891,833 and 199,922,567
  starting triples).
- **Reindex threshold.** Update runs with `FLUREE_REINDEX_MIN_BYTES=2097152` (2 MiB) at
  100M and 200M and with the server default (variable unset) at 1M. At 1M an index
  build is cheap, so reindexing after nearly every commit keeps the unindexed tail
  small; at 100M and 200M each build costs more, and 2 MiB batches several commits per
  build. Read cells and imports do not write, so the setting does not affect them.

### Build and environment

| | |
|---|---|
| Release | **Fluree v5.0.1** (`x86_64-unknown-linux-gnu`) |
| Server | `fluree server run --listen-addr 0.0.0.0:8182 --log-level warn` |
| Environment | `FLUREE_STORAGE_FSYNC=1`, `FLUREE_INDEXING_ENABLED=true`, `FLUREE_REINDEX_MIN_BYTES=2097152` (import, read cells, and Update at 100M/200M; unset for Update at 1M) |

### Datasets

Generated deterministically by bsbmtools v0.2 with forward chaining (`-fc`), N-Triples:

| scale | `-pc` | triples | SHA256 |
|---|--:|--:|---|
| 1M | 2,785 | 724,101 | `0eca9f19829be6390700196c5de4fe6e3d0610e1cd09d7f780de6526a95a48c8` |
| 100M | 284,826 | 100,000,748 | `9f72d493f1a8040558afdeb5b719dae9037625bb4911b36387a44746097707ba` |
| 200M | 570,000 | 200,031,975 | `6ded674926fe39153d557f2a059526723901edcea7232a8924bd7b49881936f8` |
| 1B | 2,850,000 | 998,502,811 | `0964bb8fcb4c1a164b11e641a2449e3cde688a7cd7d4c505ca1d59bfc755abe2` |

At 1B the generator's Java heap was raised from 256 MiB to 16 GiB (`-Xmx16G` in the
toolkit's `generate` script); the heap does not change the generated data.

### Other engines

QLever 0.6.0 and Virtuoso 7.2.17 results under this protocol are in
[Compared with QLever and Virtuoso](#compared-with-qlever-and-virtuoso); their pinned
setup is in [`engines/README.md`](engines/README.md). The June 2026
[engine comparison](reports/engine-comparison/REPORT.md) used older releases and an
earlier short-run protocol; it is kept for history and documents Virtuoso's incorrect
BI Q5 results.

## Run it

On the database host, from the repository root:

```bash
bash benchmarks/bsbm/setup-bsbmtools.sh
# 1M: bash benchmarks/bsbm/datasets/bsbm-1m/fetch-data.sh (writes datasets/bsbm-1m/td/).
# 100M shown; use -pc 570000 for 200M, or -pc 2850000 for 1B after raising the
# generator heap: sed -i 's/-Xmx256M/-Xmx16G/' benchmarks/bsbm/bsbmtools-0.2/generate
TD="$PWD/benchmarks/bsbm/datasets/bsbm-100m/td" && mkdir -p "$TD"
(cd benchmarks/bsbm/bsbmtools-0.2 && ./generate -fc -pc 284826 -s nt -dir "$TD" -fn "$TD/dataset")
python3 benchmarks/bsbm/engines/check-dataset.py 100m "$TD/dataset.nt" --output dataset-100m.json

export FLUREE_STORAGE_FSYNC=1 FLUREE_INDEXING_ENABLED=true FLUREE_REINDEX_MIN_BYTES=2097152
fluree init && fluree create bsbm --from "$TD/dataset.nt"
# For 1M Explore-and-Update, start the server with FLUREE_REINDEX_MIN_BYTES unset.
ulimit -n 1048576 && fluree server run --listen-addr 0.0.0.0:8182 --log-level warn
```

On the separate generator (same dataset and `td/` directory), build the keep-alive
driver once, then run cells:

```bash
python3 benchmarks/bsbm/capacity/prepare-driver.py
export BSBM_DATA="$PWD/benchmarks/bsbm/datasets/bsbm-100m/td" DB=http://DB_PRIVATE_IP:8182

python3 benchmarks/bsbm/capacity/run-cell.py --engine fluree --data "$BSBM_DATA" \
  --endpoint "$DB/v1/fluree/query/bsbm:main" \
  --workload explore --clients 32 --warmups 1000 --runs 54700 \
  --output results/fluree-100m-explore-c32-r1

python3 benchmarks/bsbm/capacity/run-cell.py --engine fluree --data "$BSBM_DATA" \
  --endpoint "$DB/v1/fluree/query/bsbm:main" \
  --update-endpoint "$DB/v1/fluree/update/bsbm:main" \
  --workload update --clients 1 --warmups 2 --runs 400 --minimum-seconds 0 \
  --output results/fluree-100m-update-c1-r1
```

`--runs 54700` is the calibrated 100M c32 count; use `--workload select` for the SELECT
subset. Calibrate other cells with the pilot formulas in the
[capacity protocol](capacity/README.md), which also covers BI, store snapshots for
Update and telemetry. The ledger-scoped query endpoint returns
`application/sparql-results+xml`, and the update endpoint accepts form-encoded
`update=…`; the driver talks to Fluree directly, with no adapter.

## Layout

```
setup-bsbmtools.sh       fetch + verify the pinned BSBM toolkit (generator + driver)
datasets/<scale>/        DATASET.md + fetch-data.sh (deterministic generator)
capacity/                sustained-throughput protocol, keep-alive driver, run-cell.py
engines/                 pinned Virtuoso / QLever setup for cross-engine runs
parse_bsbm_xml.py        benchmark_result.xml -> querymix_summary.tsv + per_query.tsv
run-*matrix.sh           earlier short-run sweeps (superseded by capacity/)
reports/v5.0.1/          summary.tsv, per_query.tsv, runs/<scale>/<workload>__c<N>__r<R>.xml
                         comparison.tsv (+ collect_comparison.py, make_comparison_charts.py)
reports/engine-comparison/  June 2026 cross-engine comparison (older releases)
```

## Provenance

- BSBM: <http://wbsg.informatik.uni-mannheim.de/bizer/berlinsparqlbenchmark/>
- Toolkit: bsbmtools v0.2 (Freie Universität Berlin), pinned in `setup-bsbmtools.sh`
  (SourceForge `bsbmtools-v0.2.zip`, sha256 `40f5e59b…`). Ships a prebuilt
  `lib/bsbm.jar` that runs on a modern JRE — no rebuild (its `build.xml` targets
  `-source 6`, which JDK 9+ rejects).
