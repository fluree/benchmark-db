# WGPB benchmark — Fluree v5.0.1 on Wikidata

**Fluree v5.0.1 completed all 850 queries with a 13.935 ms geometric mean** on
December 3, 2026. The Wikidata all-dump database, imported fresh from the verified
shards on December 2, 2026, contains **21,127,057,160 distinct triples** from
21,512,007,172 input records. Queries ran on one AWS `r7a.8xlarge` (32 vCPU /
256 GiB RAM), with one warmup and three measured requests per query. There were no errors or timeouts.

This is a Fluree-only measurement. The workload contains 17 graph-pattern families
with 50 predicate instantiations each: joins, paths, squares, stars and triangles.
Every query uses `SELECT * ... LIMIT 1000`. The exact
[850 queries](../../queries/) and their archived checksums define the workload.

## 1. Query results

All aggregates below use the 850 per-query medians. No failure penalty is needed.

| Metric | Fluree v5.0.1 |
|---|---:|
| Completed | **850 / 850** |
| Measured HTTP requests | 2,550 |
| Errors / timeouts | 0 / 0 |
| Geometric mean | **13.935 ms** |
| Median | **9.907 ms** |
| Arithmetic mean | 81.463 ms |
| Under 100 ms | 722 / 850 (84.9%) |
| Under 500 ms | 822 / 850 (96.7%) |
| Under 1 s | 844 / 850 (99.3%) |
| Slowest query | 12,855.185 ms (`S4-02`) |
| Peak server RSS | 144.2 GiB |

A second full pass on the same server, immediately after the first, gave a
14.90 ms geometric mean and the same slowest query; its samples are in the
[archive](evidence/artifacts.tar.gz). The figures above are the first pass.

[All measured samples](engines/fluree.tsv) ·
[All per-query medians, minima and maxima](engines/fluree_summary.tsv) ·
[Machine-readable metadata](meta.json)

### By family

Each family contains 50 queries. All latency columns are in **milliseconds**;
maximum means the largest per-query median within the family.

| Family | Shape | Geo mean | Median | Mean | Maximum | Under 1 s |
|---|---|---:|---:|---:|---:|---:|
| J3 | object-object join, 3 patterns | 12.434 | 9.763 | 24.458 | 232.017 | 50/50 |
| J4 | object-object join, 4 patterns | 17.277 | 12.976 | 41.143 | 245.521 | 50/50 |
| P2 | path, length 2 | 6.147 | 5.378 | 12.569 | 174.227 | 50/50 |
| P3 | path, length 3 | 7.073 | 6.826 | 11.741 | 71.002 | 50/50 |
| P4 | path, length 4 | 11.204 | 8.984 | 38.698 | 419.985 | 50/50 |
| S1 | directed 4-cycle (square) | 17.903 | 16.182 | 81.228 | 479.212 | 50/50 |
| S2 | bipartite square | 92.827 | 98.743 | 239.006 | 1798.028 | 48/50 |
| S3 | mixed-direction 4-cycle | 54.041 | 44.590 | 209.160 | 1733.298 | 48/50 |
| S4 | converging square | 45.819 | 27.493 | 433.904 | 12855.185 | 48/50 |
| T2 | subject out-star, 2 patterns | 4.021 | 3.204 | 6.882 | 92.292 | 50/50 |
| T3 | subject out-star, 3 patterns | 3.113 | 2.887 | 5.713 | 54.358 | 50/50 |
| T4 | subject out-star, 4 patterns | 3.737 | 3.218 | 5.928 | 48.554 | 50/50 |
| TI2 | object in-star, 2 patterns | 8.066 | 7.612 | 10.451 | 60.567 | 50/50 |
| TI3 | object in-star, 3 patterns | 11.296 | 10.947 | 19.425 | 163.772 | 50/50 |
| TI4 | object in-star, 4 patterns | 17.654 | 18.524 | 28.053 | 141.098 | 50/50 |
| Tr1 | triangle | 27.720 | 22.965 | 102.517 | 551.534 | 50/50 |
| Tr2 | triangle (variant) | 31.340 | 29.141 | 113.994 | 733.578 | 50/50 |

### Slowest 10 queries

| Query | Median (ms) |
|---|---:|
| `S4-02` | 12,855.185 |
| `S2-38` | 1,798.028 |
| `S3-05` | 1,733.298 |
| `S2-49` | 1,207.811 |
| `S3-26` | 1,078.011 |
| `S4-12` | 1,068.692 |
| `S4-26` | 912.787 |
| `S3-25` | 899.134 |
| `S2-29` | 873.224 |
| `Tr2-21` | 733.578 |

`S4-02` is the only query slower than 2 seconds. It returns a single solution, which
was checked triple by triple (section 4).

## 2. Dataset and retained store

| Field | Value |
|---|---|
| Dataset | Full Wikidata RDF all-dump, snapshot dated June 4, 2026 |
| Compressed source | 250,036,308,745 bytes |
| Input records | 21,512,007,172 |
| Distinct triples, verified by COUNT and index count | **21,127,057,160** |
| Duplicate input records | 384,950,012 |
| Import input | 5,379 verified gzip shards |
| Ledger size after import | 768,937,765,116 bytes (716.1 GiB) |

The [import reconciliation](evidence/import-reconciliation.json) accounts for every
input record: distinct triples plus duplicate records equals the input total.
The source is pinned at `s3://fluree-benchmark-data/wikidata-all/all-2026-06-04.nt.gz`;
the shard archive location and SHA-256 are recorded in [meta.json](meta.json).

This query run reused the database imported fresh from the verified shards on
December 2, 2026, without reimporting or rechunking. The import used the importer's
automatic settings (memory budget 201,853 MB, parallelism 32) and took 22,995 seconds
(about 6.4 hours) with a peak resident set of 236 GiB on this host. The ledger size is an import-time
measurement, not a measurement of query memory use.

## 3. Hardware, build and timing protocol

| Field | Value |
|---|---|
| Instance | AWS `r7a.8xlarge` |
| CPU | 32 vCPU, AMD EPYC 9R14, one thread per core |
| RAM | 256 GiB |
| Disk | 4,000 GB gp3, 16,000 IOPS / 1,000 MiB/s |
| OS | Ubuntu 24.04 |
| Engine | **Fluree v5.0.1** |
| Build | Official v5.0.1 release binary, `x86_64-unknown-linux-gnu` |
| Server | `fluree server run --listen-addr 127.0.0.1:8090 --log-level warn` |
| Cache | `FLUREE_CACHE_MAX_MB=88311`, calculated as 35% of detected RAM |
| Transport | Local HTTP SPARQL POST, `Accept: text/tab-separated-values` |
| Repetitions | One warmup, then three measured requests per query |
| Timeout | 120 seconds per request |

The [build record](evidence/build.json) lists the release archive and the SHA-256 of the archive and binary.

The runner executes queries sequentially in filename order. Latency is curl's
`time_total`, including HTTP response transfer and TSV serialization. Each query's
reported time is the median of its three measured requests. `result_size` in the
TSVs is **response bytes**, not rows.

A one-row startup query loaded the ledger before timing; a separate TI3-40 JSON
probe also preceded the suite. Caches were not cleared between requests or queries.
The full ledger exceeds RAM, but that alone does not establish whether a given
query's working set was cached. These are measurements from one full-suite pass,
not cold-cache timings or a concurrent throughput test.

J4-38 places `LIMIT 1000` after the closing `WHERE` brace. This syntax correction
preserves all predicates and triple patterns. Archived query hashes match the
published query files.

## 4. Completion and answer checks

Every query returned HTTP 200 for all three measured requests in both passes. All
2,550 measured TSV response bodies of the reported pass are retained in the
[verified archive](evidence/artifacts.tar.gz). HTTP completion alone is not an
independent correctness proof for all 850 queries.

The three measured responses of every query were byte-for-byte identical, and each
query's first measured response matched the second pass's byte for byte: 850 of 850
([comparison](evidence/answer-comparison.json)). This shows the answers are stable;
it does not show they are correct.

Fourteen queries were checked solution by solution: 11 whose solutions join on
`xsd:decimal` literal values (`S2-02`, `S2-03`, `S2-11`, `S2-13`, `S2-19`, `S2-24`,
`S2-25`, `S2-30`, `S2-33`, `S3-34`, `S4-02`) and three that reach the `LIMIT 1000`
cap (`S2-50`, `S3-13`, `TI3-32`). Each was re-run with JSON results on December 2,
2026, against the same ledger, and every triple of every solution was looked up by
subject alone
(`VALUES ?s { … } ?s <p> ?o`), comparing exact RDF terms and datatypes, with no
object-bound seek or multi-pattern join. All 14 passed
([summary](evidence/solution-validation.json)). The validated solutions are exactly
the rows of each query's timed TSV response in this run, which the verifier rechecks.

For TI3-40, a separate JSON probe returned **1,000 distinct solutions**. All three
source triples of every solution were checked through subject-bound lookups,
avoiding the object-bound join path exercised by the query. The lookup responses were
captured on November 14, 2026, from an earlier import of the same verified shards,
and every check passed. The [validation summary](evidence/ti3-validation.json),
diagnostic queries and responses are retained, and the verifier recomputes every
check against this run's probe response. This checks the returned solutions;
`LIMIT 1000` does not establish the total number of matching solutions. TI3-40's
full-suite median is **163.772 ms**.

## 5. Reproduction and evidence

See the [WGPB README](../../README.md#running) for the query command, cache setting
and retained-store requirements. Results apply to this retained store and configuration.

The [evidence guide](evidence/README.md) describes the archive contents and checks.
To verify the publication locally from the repository root:

```bash
python3 benchmarks/wgpb/reports/wikidata-all/verify_results.py
```

To regenerate the per-query summary from the raw samples:

```bash
python3 common/summarize.py benchmarks/wgpb/reports/wikidata-all/engines/fluree.tsv
```
