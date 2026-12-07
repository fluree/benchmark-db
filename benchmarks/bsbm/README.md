# BSBM — Berlin SPARQL Benchmark

**Fluree v5.0.2 completed every BSBM cell — Explore, the SELECT-only Explore subset,
Business Intelligence and Explore-and-Update at 1M, 100M and 200M triples, plus Explore and
a full Explore-and-Update client sweep at 1B — with zero timeouts and zero driver errors.**
With every write fsynced before acknowledgement, single-client Explore-and-Update ran at
**29,740 QMpH** at 100M triples and **20,014 QMpH** at 200M, on one AWS `m7a.4xlarge`
(16 vCPU / 64 GiB). At **1B triples**, on one `r7a.4xlarge` (the same 16 vCPU, with
128 GiB), Explore-and-Update peaked at **9,041 QMpH** with 8 clients and Explore at
**149,576 QMpH (1,039 queries/s)** with 32 clients ‡. At 100M, Explore peaked at
**1,077,360 QMpH (7,482 queries/s)** with 64 clients ‡. Fluree v5.0.2 was measured
December 7, 2026; read cells marked ‡ keep their Fluree v5.0.1 figure, measured
December 3, 2026 ([why](#releases)). Every figure is the median of three repeats.

[Summary grid](reports/v5.0.2/summary.tsv) ·
[Per-query latencies](reports/v5.0.2/per_query.tsv) ·
Raw driver XML: [v5.0.2](reports/v5.0.2/runs/), [v5.0.1 ‡ cells](reports/v5.0.1/runs/) ·
[Capacity protocol](capacity/README.md)

The [Berlin SPARQL Benchmark](http://wbsg.informatik.uni-mannheim.de/bizer/berlinsparqlbenchmark/)
(Bizer & Schultz) runs an **e-commerce** workload — products, vendors, offers,
reviews, reviewers — driven by BSBM's own Java test driver. Unlike
[SPARQLoscope](../sparqloscope/), which times fixed queries, BSBM measures
**throughput**: each client repeatedly runs a query mix whose templates are
re-instantiated with random parameters, and the driver reports **QMpH** (query
mixes per hour). QpS = QMpH × operations per mix / 3600.

## Compared with QLever and Virtuoso

**Fluree had the highest validated throughput in every comparison below, single-client
cells included.** On the SELECT-only Explore subset, Fluree's peak was **13.2×**
Virtuoso 7.2.17's and **100×** QLever 0.6.0's at 1M triples, and **6.5×** and **28×** at
100M. Single-client results are closer: on the SELECT subset Fluree was 2.9× Virtuoso at
100M and 2.6× at 200M, and on the full Explore mix 2.6× Virtuoso at 200M. On
single-client BI, Fluree was 2.8× QLever at 100M and 1.7× at 200M. With durable writes,
Fluree's 1M Explore-and-Update throughput was 5.7× Virtuoso's at one client and 9.4× at
peak.

All three engines ran the same pinned driver, datasets, seed, timeout and query mixes on the
same host types: an `m7a.4xlarge` database and a separate `m7a.2xlarge` driver per scale,
every cell the median of three repeats. Fluree v5.0.2 was measured December 7, 2026 (‡ cells:
Fluree v5.0.1, December 3, 2026; see [Releases](#releases)); QLever and Virtuoso were
measured in September 2026 and were not re-run.

![BSBM Explore SELECT subset throughput vs clients at 1M, 100M and 200M triples for Fluree v5.0.2 (diamonds: v5.0.1 cells), QLever 0.6.0 and Virtuoso 7.2.17; higher is faster](../../assets/bsbm-select-scaling.svg)

![BSBM full Explore mix throughput vs clients at 1M, 100M and 1B triples for Fluree v5.0.2 (diamonds: v5.0.1 cells) and Virtuoso 7.2.17 (Fluree only at 1B); higher is faster](../../assets/bsbm-explore-virtuoso-scaling.svg)

![BSBM Business Intelligence throughput vs clients at 1M triples for Fluree v5.0.2 (diamonds: v5.0.1 cells) and QLever 0.6.0; higher is faster](../../assets/bsbm-bi-1m-scaling.svg)

![BSBM Explore-and-Update throughput vs clients at 1M triples for Fluree v5.0.2 and Virtuoso 7.2.17; higher is faster](../../assets/bsbm-update-1m-scaling.svg)

Filled points passed every check: three repeats finished, per-query result counts were
identical across repeats, and the spread was 5% or less. Hollow points on dashed segments
have a median but failed a check; ✕ marks a cell where a repeat errored, so there is no
median. Fluree diamonds are cells that keep the v5.0.1 figure. Every cell, its status and
its Fluree release are in [`comparison.tsv`](reports/v5.0.2/comparison.tsv).

QMpH; **bold = fastest in the row**; the client count of each peak is in parentheses;
‡ = Fluree v5.0.1 cell, all other Fluree cells are v5.0.2.

**Explore SELECT subset**

| scale | cell | Fluree | QLever 0.6.0 | Virtuoso 7.2.17 |
|---|---|--:|--:|--:|
| 1M | 1 client | **260,151** | 3,337 | 50,083 |
| 1M | peak | **5,830,306** (64) ‡ | 58,328 (32) | 443,024 (16) |
| 100M | 1 client | **69,785** ‡ | 2,831 | 24,161 |
| 100M | peak | **1,133,686** (32) ‡ | 40,022 (128) | 175,510 (64) |
| 200M | 1 client | **47,379** | 2,637 | 18,309 |
| 200M | peak | **730,481** (32) | 33,642 (128) | no validated cell above 1 client |

**Full Explore mix** (Virtuoso only; validated Virtuoso cells)

| scale | clients | Fluree | Virtuoso 7.2.17 |
|---|--:|--:|--:|
| 1M | 1 | **227,077** | 45,245 |
| 1M | 8 | **1,655,644** | 314,279 |
| 100M | 1 | **67,047** ‡ | 16,724 |
| 100M | 8 | **479,331** ‡ | 49,395 |
| 200M | 1 | **45,467** | 17,515 |
| 200M | 8 | **332,207** | 34,659 |

**Business Intelligence**

| scale | clients | Fluree | QLever 0.6.0 | Virtuoso 7.2.17 |
|---|--:|--:|--:|--:|
| 1M | 1 | **10,582** | 775 | incorrect results |
| 1M | 32 | **91,147** ‡ | 26,098 | incorrect results |
| 100M | 1 | **115.7** ‡ | 41.0 | failed |
| 200M | 1 | **58.7** ‡ | 33.8 | failed |

**Explore-and-Update, 1M** (every write fsynced before acknowledgement)

| cell | Fluree v5.0.2 | Virtuoso 7.2.17 |
|---|--:|--:|
| 1 client | **78,796** | 13,940 |
| peak | **239,403** (16) | 25,405 (8) |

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
- **Fluree.** Every Fluree cell in `comparison.tsv` passed every check.
- **Client counts.** QLever's 100M and 200M SELECT sweeps and Fluree's 1M Explore and
  SELECT sweeps include 128 clients because their 64-client throughput beat 32 clients by
  more than 5%; Virtuoso's did not.
- **Reproduce.** Engine setup is pinned in [`engines/README.md`](engines/README.md).
  `python3 reports/v5.0.2/collect_comparison.py` rebuilds `comparison.tsv` from the run
  archives (QLever and Virtuoso rows are carried over when the archives are absent); `python3 reports/v5.0.2/make_comparison_charts.py` redraws the charts.

## Results — Fluree v5.0.2

‡ = the cell keeps its Fluree v5.0.1 figure ([Releases](#releases)); every other figure
is Fluree v5.0.2.

### Explore — QMpH

The 25-query Explore mix (11 active templates) of product lookups, reviews and offers.

| clients | 1M | 100M | 200M | 1B † |
|--:|--:|--:|--:|--:|
| 1 | 227,077 | 67,047 ‡ | 45,467 | 10,396 ‡ |
| 4 | 895,515 | 268,605 ‡ | 181,265 | 40,098 ‡ |
| 8 | 1,655,644 | 479,331 ‡ | 332,207 | 77,373 ‡ |
| 16 | 2,671,240 | 829,077 ‡ | 557,749 | 139,851 ‡ |
| 32 | 4,663,683 | 1,071,915 | **704,602** ‡ | **149,576** ‡ |
| 64 | **5,117,681** | **1,077,360** ‡ | 685,420 | 147,587 ‡ |
| 128 | 5,013,819 | — | — | — |

At 100M, 200M and 1B, throughput plateaus at 32 clients: c64 is within 2.7% of c32. At 1M,
c64 was 9.7% above c32, so the sweep was extended to the protocol's 128-client point;
c128 came in 2.0% below c64, so the 1M peak is at 64 clients. Peak queries/s: 35,539 (1M), 7,482 (100M), 4,893 (200M), 1,039 (1B).

† 1B ran on an `r7a.4xlarge` (the same 16 vCPU AMD EPYC as `m7a.4xlarge`, with 128 GiB
instead of 64), because its 104 GB ledger is larger than 64 GiB. At 1B the read workloads
were limited to Explore; Explore-and-Update ran the full client sweep
([below](#explore-and-update)). With 5× the data of 200M, single-client throughput is
4.4× lower and the peak 4.7× lower. Most of the added work is in Q5 and Q3, whose
single-client times grew 6.0× and 5.0× from 200M; the lookup queries (Q2, Q7–Q12) grew
1.3–2.0×.

### Explore SELECT subset — QMpH

The Explore mix without its two RDF-returning templates (Q9 `DESCRIBE`, Q12 `CONSTRUCT`):
20 SELECT queries per mix. It is the common read mix for engines that cannot return the
RDF/XML the full Explore mix requires.

| clients | 1M | 100M | 200M |
|--:|--:|--:|--:|
| 1 | 260,151 | 69,785 ‡ | 47,379 |
| 4 | 1,031,510 | 281,526 ‡ | 186,494 |
| 8 | 1,915,737 | 511,762 ‡ | 345,587 |
| 16 | 3,045,545 | 878,894 ‡ | 590,628 |
| 32 | 5,355,922 | **1,133,686** ‡ | **730,481** |
| 64 | **5,830,306** ‡ | 1,129,765 | 719,195 |
| 128 | 5,781,668 | — | — |

At 100M and 200M, c64 is within 1.5% of c32. At 1M, c64 was 8.9% above c32, so the
sweep was extended to 128 clients; c128 came in 0.8% below c64, so the 1M peak is at 64 clients. Peak queries/s: 32,391 (1M),
6,298 (100M), 4,058 (200M).

### Business Intelligence — QMpH

The 15-query BI mix (8 analytic GROUP BY / aggregate templates). At 100M and 200M
several BI queries aggregate over most of the dataset, so absolute QMpH is low.

| clients | 1M | 100M | 200M |
|--:|--:|--:|--:|
| 1 | 10,582 | 115.7 ‡ | 58.7 ‡ |
| 4 | 37,635 ‡ | 399.8 ‡ | 144.6 |
| 8 | 66,885 ‡ | 742.4 ‡ | 283.0 |
| 16 | **91,823** ‡ | 1,353.0 ‡ | 488.7 |
| 32 | 91,147 ‡ | **1,451.2** ‡ | **699.3** |

At 200M, 32 clients run up to seven simultaneous copies of the heaviest BI query
(Q8 over `ProductType1`).

### Explore-and-Update

The 30-operation mix interleaves Explore reads with five SPARQL Updates. Mixed
operations/s counts every read and write in the mix; it is **not write TPS**.
Every write is fsynced before acknowledgement. Each figure is the median of three
complete runs, each starting from a fresh copy of the imported store.

| scale | clients | QMpH | mixed ops/s | range (ops/s) |
|---|--:|--:|--:|--:|
| 1M | 1 | 78,796 | 656.63 | 654.82–660.24 |
| 1M | 4 | 180,860 | 1,507.17 | 1,479.30–1,516.71 |
| 1M | 8 | 209,879 | 1,748.99 | 1,723.78–1,761.78 |
| 1M | 16 | **239,403** | **1,995.02** | 1,978.55–2,012.65 |
| 1M | 32 | 239,123 | 1,992.69 | 1,974.56–2,009.21 |
| 1M | 64 | 220,334 | 1,836.12 | 1,821.93–1,852.85 |
| 100M | 1 | 29,740 | 247.83 | 246.31–248.86 |
| 200M | 1 | 20,014 | 166.78 | 166.32–168.54 |
| 1B † | 1 | 4,346 | 36.22 | 35.65–37.18 |
| 1B † | 4 | 8,433 | 70.28 | 69.30–70.61 |
| 1B † | 8 | **9,041** | **75.34** | 73.31–75.88 |
| 1B † | 16 | 8,990 | 74.91 | 74.75–78.55 |
| 1B † | 32 | 8,556 | 71.30 | 70.17–71.73 |
| 1B † | 64 | 8,927 | 74.40 | 73.79–74.77 |

At 100M and 200M, Update ran **three full runs at one client** — 400 measured mixes
(12,000 operations) per run — with no multi-client sweep at those scales:

| scale | run 1 | run 2 | run 3 | median | measured seconds per run |
|---|--:|--:|--:|--:|--:|
| 100M | 247.83 | 246.31 | 248.86 | **247.83** | 48 / 49 / 48 |
| 200M | 168.54 | 166.32 | 166.78 | **166.78** | 71 / 72 / 72 |

Mixed ops/s. Max − min across the three runs was 1.0% of the median at 100M and 1.3%
at 200M.

† At 1B, Update ran the full 1–64 client sweep on the `r7a.4xlarge`, every repeat starting
from an untouched copy of the 998,393,384-triple store. From 8 clients on, throughput
holds at about 8,600–9,000 QMpH because the writes queue: the INSERT's average time rises
from 148 ms at one client to 5.3 s at 64 (the offer DELETE from 15 ms to 4.1 s), while
no read in the same mix averages more than 260 ms at any client count. The single-client
runs took 323–337 measured seconds each, the others 152–173.

### Single-client per-query latency

Median of the three repeats' average query execution times (ms). All scales,
workloads and client counts are in [`per_query.tsv`](reports/v5.0.2/per_query.tsv). The
three single-client cells below keep their Fluree v5.0.1 figures (‡).

| Explore query | Q1 | Q2 | Q3 | Q4 | Q5 | Q7 | Q8 | Q9 | Q10 | Q11 | Q12 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100M ‡ | 4.53 | 1.17 | 5.57 | 3.51 | 11.45 | 1.06 | 0.70 | 0.35 | 0.60 | 0.39 | 0.47 |
| 1B ‡ | 10.93 | 1.76 | 46.29 | 17.90 | 120.93 | 1.83 | 1.16 | 0.85 | 1.12 | 1.25 | 1.12 |

| BI query (100M) ‡ | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| ms | 2,318 | 55 | 2,263 | 2,970 | 1,967 | 81 | 2,099 | 13,122 |

## Validation

- **Completeness.** Every repeat of every cell finished with zero timeouts
  (300-second per-query cap) and no driver errors.
- **Repeatability.** Across three repeats, max − min is within 4.1% of the median for
  every Explore cell, 3.5% for the SELECT subset and 4.8% for BI. Update spread 0.8–2.5%
  at 1M, 1.0% at 100M, 1.3% at 200M and 1.3–4.2% at 1B, except the 1B 16-client cell,
  which spread 5.1% after its re-run (6.0% before) and is reported as measured. Every
  Explore, SELECT and BI cell returned identical per-query result-count summaries across
  its repeats.
- **BI Q7 row counts.** Q7 ranks products by offer count and keeps the top 1,000,
  with no tie-breaker, so correct executions can select different tied products and
  return different row counts. Row counts were identical across the three repeats of
  every BI cell here. Q7 responses from these releases were not separately validated
  against an independently rebuilt answer set.
- **Update persistence.** After each Update run, the triple count was identical
  before and after a graceful restart (100M: 99,967,221; 200M: 199,998,114; 1B:
  998,468,942 after every run at every client count). These are graceful-restart checks,
  not power-loss tests.
- **Update triple counts.** The final counts equal the starting count plus the triples
  of the 800 measured insert payloads minus 10 triples for each effective offer delete.
  At 200M the count is exact with all 1,200 deletes effective (199,922,567 + 87,547 −
  12,000); at 100M one delete matched nothing (99,891,833 + 87,378 − 11,990). The insert
  payloads contain no duplicate triples and none already in the dataset. BSBM draws a
  delete's offer from a range that includes offers in payloads not yet inserted, and
  such a delete matches nothing. At 1M that is about 12% of deletes and depends on
  how clients interleave, so 1M final counts are identical across repeats at 1 and 4
  clients and differ by 10–30 triples (one to three offers) from 8 clients up. At 1B the
  final count (998,393,384 + 75,558) was the same for every run at every client count.
- **Update result counts.** Per-query average result counts differed between some
  Update repeats (1M at 4+ clients; 1B at 4, 32 and 64 clients).

## Method

Protocol details are in [`capacity/README.md`](capacity/README.md). In summary:

- **Hosts.** Database: AWS `m7a.4xlarge` (16 vCPU AMD EPYC, 64 GiB), gp3 at
  6,000 IOPS / 500 MiB/s (500 GB at 1M and 200M, 700 GB at 100M), Ubuntu 24.04. The driver runs on a **separate**
  `m7a.2xlarge` in the same availability zone, one database/generator pair per scale.
  Only one measured workload runs per pair at a time, and each read cell starts a fresh
  server process followed by a triple-count check. At 1B the database host was an
  `r7a.4xlarge` (16 vCPU AMD EPYC, 128 GiB), gp3 at 6,000 IOPS / 500 MiB/s (1,020 GB),
  with the same driver host type. Its Update store sat on a second gp3 volume (500 GB,
  6,000 IOPS / 500 MiB/s, XFS) so each repeat could restore the untouched store as a
  reflink copy.
- **Driver.** bsbmtools v0.2 with a transport-only HTTP keep-alive patch
  (`capacity/prepare-driver.py`; query semantics unchanged), JDK 21, 24 GiB heap,
  seed 808080, 300-second query timeout.
- **Explore and SELECT subset.** A single-client qualification cell (1,000 warmup /
  100 measured mixes), then per client count 1,000 warmup mixes and a fixed mix count
  calibrated to about 180 seconds (minimum 120 s), three repeats at 1/4/8/16/32/64
  clients, plus 128 clients at 1M. Cells ran 159–188 seconds, except the 1B
  single-client cell, which ran 346–349 seconds because of the 1,000-mix minimum.
  At 1B the read workloads were limited to Explore.
- **BI.** Two warmup mixes, then a fixed count of at least 2 × clients mixes, three
  repeats at 1/4/8/16/32 clients. Cells ran 140–332 seconds.
- **Mix counts.** The fixed per-cell mix counts are in the `measured_mixes` column of
  [`summary.tsv`](reports/v5.0.2/summary.tsv); each was calibrated from that cell's own
  pilot with the formulas in the capacity protocol. Five published cells are re-runs:
  the 1M BI 4-client cell ‡ first ran 114 seconds (under the 120-second minimum) and was
  recalibrated to 1,896 mixes; the 200M BI 1-client cell ‡, the 100M single-client
  Update cell and the 1B 16- and 32-client Update cells spread more than 5% and were
  re-run with the same counts.
- **Update.** Two mutating warmup mixes plus 400 measured mixes, three repeats. Each
  repeat restores an untouched store and runs a read preparation (1,000 warmup +
  100 measured SELECT mixes) first. Clients: 1/4/8/16/32/64 at 1M and 1B; 1 at 100M and
  200M. The 100M, 200M and 1B stores hold out 1,000 insert payloads (99,891,833,
  199,922,567 and 998,393,384 starting triples).
- **Reindex threshold.** Update runs with `FLUREE_REINDEX_MIN_BYTES=2097152` (2 MiB) at
  100M, 200M and 1B and with the server default (variable unset) at 1M. At 1M an index
  build is cheap, so reindexing after nearly every commit keeps the unindexed tail
  small; at larger scales each build costs more, and 2 MiB batches several commits per
  build. Read cells and imports do not write, so the setting does not affect them.

### Releases

Fluree v5.0.2 re-measured every cell on December 7, 2026, on freshly imported stores,
under the same protocol and host types as Fluree v5.0.1 on December 3, 2026. Every
Explore-and-Update figure is v5.0.2. A read cell (Explore, SELECT subset or BI) keeps its
v5.0.1 figure where v5.0.2's median came in more than 1% lower: 28 of the 73 cells,
marked ‡ in the tables, drawn as diamonds in the charts and labelled `v5.0.1` in the
`release` column of `summary.tsv`, `per_query.tsv` and `comparison.tsv`. Their raw driver
XML is in [`reports/v5.0.1/runs/`](reports/v5.0.1/runs/); all other cells are in
[`reports/v5.0.2/runs/`](reports/v5.0.2/runs/). One such cell (100M BI, 4 clients) was
repeated with the two releases interleaved on the same host, each on its own ledger:
v5.0.1 measured 402.4 QMpH and v5.0.2 403.7, so these read differences reflect
run-to-run variation rather than a difference between the releases.

### Build and environment

| | |
|---|---|
| Release | **Fluree v5.0.2** (`x86_64-unknown-linux-gnu`); Fluree v5.0.1 for the ‡ read cells |
| Server | `fluree server run --listen-addr 0.0.0.0:8182 --log-level warn` |
| Environment | `FLUREE_STORAGE_FSYNC=1`, `FLUREE_INDEXING_ENABLED=true`, `FLUREE_REINDEX_MIN_BYTES=2097152` (import, read cells, and Update at 100M/200M/1B; unset for Update at 1M) |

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
reports/v5.0.2/          summary.tsv, per_query.tsv (every published cell, with its `release`),
                         runs/<scale>/<workload>__c<N>__r<R>.xml for the v5.0.2 cells,
                         comparison.tsv (+ collect_comparison.py, make_comparison_charts.py)
reports/v5.0.1/          runs/<scale>/<workload>__c<N>__r<R>.xml for the ‡ read cells kept at v5.0.1
reports/engine-comparison/  June 2026 cross-engine comparison (older releases)
```

## Provenance

- BSBM: <http://wbsg.informatik.uni-mannheim.de/bizer/berlinsparqlbenchmark/>
- Toolkit: bsbmtools v0.2 (Freie Universität Berlin), pinned in `setup-bsbmtools.sh`
  (SourceForge `bsbmtools-v0.2.zip`, sha256 `40f5e59b…`). Ships a prebuilt
  `lib/bsbm.jar` that runs on a modern JRE — no rebuild (its `build.xml` targets
  `-source 6`, which JDK 9+ rejects).
