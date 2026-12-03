# SPARQLoscope benchmark — Wikidata Truthy

> **Fluree v5.0.1 measured 2026-12-03 (queries on the ledger imported 2026-12-02); QLever, Virtuoso and MillenniumDB measured 2026-06-10..12; Apache Jena measured 2026-06-05 with whole-second timing precision (its ~32 h load made a re-run impractical). Each engine ran on its own AWS r7a.16xlarge of the same specification. Fluree v5.0.1: 105/105 completed with no timeouts -- the only engine to answer all 105. Passed: Fluree 105/105, QLever 91/105, Virtuoso 81/105 (cost-estimation gate disabled; loaded 8.168B with wktLiteral pre-filtered), MillenniumDB 67/105 (full load), Apache Jena 31/105 (whole-second timings). Blazegraph EXCLUDED (silently drops blank nodes; at its scale ceiling at 8B). 105 queries, 1 warmup + 3 runs, 300s timeout (early-abort), fractional-ms timings via curl %{time_total}. Engine-vs-engine on this hardware specification only; not comparable to the paper's 2025-04-18 snapshot.**

**Dataset:** 8,180,602,084 triples, 13,306 predicates (snapshot 2026-05-29 11:17:24 GMT (rolling latest; pinned as GitHub release wikidata-truthy-source-20260529). Paper used 'as of 2025-04-18', no longer on the live mirror.) · **Engines:** Fluree v5.0.1, QLever latest, Virtuoso 7.2.5.1 (Ubuntu apt, virtuoso-opensource-7), MillenniumDB v1.0.0, Apache Jena (TDB2/Fuseki) 6.1.0 · **Box:** AWS r7a.16xlarge (64c / 512 GB) · 1+3 runs, median, 300 s timeout

_Query results first; dataset/hardware/import detail in §3–§4._

## 1. Query benchmark

### 1a. Aggregates

| metric | Fluree | QLever | Virtuoso | MillenniumDB | Apache Jena (TDB2/Fuseki) |
|---|---|---|---|---|---|
| passed | 105/105 | 91/105 | 81/105 | 67/105 | 31/105 |
| geo mean (P=2) | **148.1 ms (1.0×)** | 3,833.3 ms (25.9×) | 12.9 s (87.1×) | 28.7 s (193.6×) | 151.5 s (1022.7×) |
| geo mean (P=10) | **148.1 ms (1.0×)** | 4,750.8 ms (32.1×) | 18.6 s (125.8×) | 51.4 s (346.7×) | 471.0 s (3179.6×) |
| geo mean (passed only) | **148.1 ms (1.0×)** | 1,761.8 ms (11.9×) | 4,134.7 ms (27.9×) | 5,112.1 ms (34.5×) | 5,668.9 ms (38.3×) |
| arith mean (passed only) | **4,228.8 ms (1.0×)** | 18.3 s (4.3×) | 51.1 s (12.1×) | 59.4 s (14.0×) | 75.3 s (17.8×) |
| median (passed only) | **373.9 ms (1.0×)** | 2,796.2 ms (7.5×) | 9,147.3 ms (24.5×) | 10.3 s (27.6×) | 118.3 s (316.5×) |

_geo mean (P=2/P=10) is the SPARQLoscope paper's official aggregate: a failed or timed-out query counts as 2× / 10× the 300 s timeout. The passed-only rows average each engine's completed queries only, so they flatter engines with many failures._

**Geo-mean slowdown vs the best engine on each query** (1.00× = leads every query):

| Fluree | QLever | Virtuoso | MillenniumDB | Apache Jena (TDB2/Fuseki) |
|---|---|---|---|---|
| 1.25× | 10.50× | 21.75× | 50.86× | 55.40× |

### 1b. By category (geo mean)

| category | n | Fluree | QLever | Virtuoso | MillenniumDB | Apache Jena (TDB2/Fuseki) | fastest |
|---|--:|---|---|---|---|---|---|
| Dataset statistics | 6 | **9.69 ms** | 12.7 ms | 2,177.9 ms | 208.4 s | — | Fluree |
| JOIN | 12 | 195.9 ms (2.0×) | 2,648.2 ms (27.6×) | 773.0 ms (8.1×) | **95.9 ms (1.0×)** | 496.6 ms (5.2×) | MillenniumDB |
| OPTIONAL | 10 | 374.8 ms (11.0×) | 11.0 s (323.4×) | 2,901.8 ms (85.3×) | 11.2 s (330.5×) | **34.0 ms (1.0×)** | Apache Jena (TDB2/Fuseki) |
| MINUS | 10 | **430.8 ms (1.0×)** | 10.1 s (23.5×) | 3,918.7 ms (9.1×) | 12.7 s (29.5×) | — | Fluree |
| EXISTS | 10 | 415.3 ms | 16.6 s | 530.2 ms | 14.6 s | **9.00 ms** | Apache Jena (TDB2/Fuseki) |
| UNION | 5 | **451.8 ms (1.0×)** | 9,543.0 ms (21.1×) | 14.8 s (32.7×) | 106.9 s (236.6×) | — | Fluree |
| GROUP BY / aggregate | 16 | **30.7 ms (1.0×)** | 835.7 ms (27.2×) | 3,912.3 ms (127.5×) | 5,090.8 ms (165.9×) | 43.4 s (1414.2×) | Fluree |
| FILTER | 3 | 2,006.8 ms (1.3×) | **1,546.5 ms (1.0×)** | 48.0 s (31.0×) | 107.6 s (69.6×) | — | QLever |
| Numeric functions | 10 | **2.20 ms** | 1,337.1 ms | 4,340.1 ms | 4,017.6 ms | 128.3 s | Fluree |
| Date functions | 3 | 3,751.1 ms (1.5×) | 3,386.2 ms (1.4×) | **2,461.5 ms (1.0×)** | 10.3 s (4.2×) | 119.2 s (48.4×) | Virtuoso |
| String / REGEX | 11 | 2,547.9 ms (47.1×) | **54.1 ms (1.0×)** | 221.3 s (4093.1×) | 246.8 s (4564.9×) | — | QLever |
| Transitive paths | 4 | **78.2 ms (1.0×)** | 99.2 ms (1.3×) | — | 329.9 ms (4.2×) | 1,087.9 ms (13.9×) | Fluree |
| Result size / export | 5 | 103.7 ms (1.2×) | 592.0 ms (7.1×) | 247.4 ms (3.0×) | **83.5 ms (1.0×)** | 312.2 ms (3.7×) | MillenniumDB |

### 1c. Per query

| query | category | Fluree | QLever | Virtuoso | MillenniumDB | Apache Jena (TDB2/Fuseki) |
|---|---|---|---|---|---|---|
| `number-of-blank-nodes` | Dataset statistics | **1.30 ms** | 17.3 ms | 6.41 ms | 180.0 s | — |
| `number-of-literals` | Dataset statistics | **9,487.1 ms (1.0×)** | 148.4 s (15.6×) | 71.7 s (7.6×) | 250.0 s (26.4×) | — |
| `number-of-objects` | Dataset statistics | 10.1 ms | **1.16 ms** | — | — | — |
| `number-of-predicates` | Dataset statistics | **1.04 ms** | 1.07 ms | — | — | — |
| `number-of-subjects` | Dataset statistics | 5.10 ms | **1.12 ms** | — | — | — |
| `number-of-triples` | Dataset statistics | 1.25 ms | **1.16 ms** | 22.5 s | 201.1 s | — |
| `join-2-large-large` | JOIN | **782.1 ms (1.0×)** | 23.8 s (30.4×) | 156.5 s (200.0×) | — | — |
| `join-2-large-large-with-large-result` | JOIN | **652.9 ms (1.0×)** | 12.6 s (19.4×) | 138.4 s (212.0×) | 163.0 s (249.6×) | — |
| `join-2-large-large-with-small-result` | JOIN | **60.8 ms (1.0×)** | 560.3 ms (9.2×) | 527.9 ms (8.7×) | 7,664.5 ms (126.2×) | 149.7 s (2463.9×) |
| `join-2-large-small` | JOIN | 5.81 ms | 55.3 ms | **4.36 ms** | 8.70 ms | — |
| `join-2-largest-result` | JOIN | **373.9 ms (1.0×)** | 16.6 s (44.3×) | 243.7 s (651.8×) | — | — |
| `join-2-small-large` | JOIN | 5.70 ms | 53.0 ms | **4.24 ms** | 16.8 ms | 30.0 ms |
| `join-3-chain-largest-sum-of-join-sizes` | JOIN | 24.0 s (1.3×) | **18.4 s (1.0×)** | — | — | — |
| `join-3-star-largest-sum-of-join-sizes` | JOIN | **1,820.6 ms (1.0×)** | 23.1 s (12.7×) | 22.8 s (12.5×) | — | — |
| `join-xlarge-chain-on-small-predicates` | JOIN | 1.40 ms | 841.4 ms | **0.76 ms** | 1.61 ms | 7.00 ms |
| `join-xlarge-star-on-small-predicates` | JOIN | 1.95 ms | 90.3 ms | **0.75 ms** | 1.40 ms | 10.0 ms |
| `multicolumn-join-large` | JOIN | **20.4 s (1.0×)** | 116.0 s (5.7×) | 52.5 s (2.6×) | — | — |
| `multicolumn-join-small` | JOIN | 3,426.8 ms (18.8×) | 3,865.1 ms (21.2×) | 1,677.3 ms (9.2×) | **182.4 ms (1.0×)** | 96.1 s (526.9×) |
| `optional-join-2-large-large-with-large-result` | OPTIONAL | **642.8 ms (1.0×)** | 64.8 s (100.8×) | — | — | — |
| `optional-join-2-large-large-with-small-join-result-1` | OPTIONAL | **106.3 ms (1.0×)** | 1,674.1 ms (15.8×) | 615.5 ms (5.8×) | 76.1 s (716.3×) | — |
| `optional-join-2-large-large-with-small-join-result-2` | OPTIONAL | **67.7 ms (1.0×)** | 1,654.4 ms (24.4×) | 861.9 ms (12.7×) | 75.4 s (1113.4×) | — |
| `optional-join-3-chain-1` | OPTIONAL | 25.4 s (1.3×) | **19.4 s (1.0×)** | — | — | — |
| `optional-join-3-chain-2` | OPTIONAL | **26.9 s (1.0×)** | — | — | — | — |
| `optional-join-3-star-1` | OPTIONAL | **1,708.9 ms (1.0×)** | 111.6 s (65.3×) | 49.6 s (29.0×) | — | — |
| `optional-join-3-star-2` | OPTIONAL | **1,756.8 ms (1.0×)** | 78.6 s (44.8×) | 70.4 s (40.1×) | 200.0 s (113.9×) | — |
| `optional-join-large-large` | OPTIONAL | **813.4 ms (1.0×)** | 79.5 s (97.7×) | — | — | — |
| `optional-join-large-small` | OPTIONAL | **1.26 ms** | 18.7 s | 64.1 s | — | — |
| `optional-join-small-large` | OPTIONAL | 5.62 ms | 51.7 ms | **5.03 ms** | 13.9 ms | 34.0 ms |
| `minus-join-2-large-large-with-large-result` | MINUS | **633.6 ms (1.0×)** | 28.0 s (44.1×) | — | — | — |
| `minus-join-2-large-large-with-small-join-result-1` | MINUS | **51.9 ms (1.0×)** | 614.4 ms (11.9×) | 587.2 ms (11.3×) | 75.8 s (1461.1×) | — |
| `minus-join-2-large-large-with-small-join-result-2` | MINUS | **53.2 ms (1.0×)** | 728.3 ms (13.7×) | 823.7 ms (15.5×) | 75.0 s (1411.1×) | — |
| `minus-join-3-chain-1` | MINUS | 17.3 s (1.1×) | **15.2 s (1.0×)** | 116.1 s (7.7×) | 108.1 s (7.1×) | — |
| `minus-join-3-chain-2` | MINUS | **20.3 s (1.0×)** | — | — | — | — |
| `minus-join-3-star-1` | MINUS | **11.8 s (1.0×)** | 85.6 s (7.2×) | 29.4 s (2.5×) | — | — |
| `minus-join-3-star-2` | MINUS | **1,350.3 ms (1.0×)** | 57.3 s (42.5×) | 23.7 s (17.5×) | 119.2 s (88.3×) | — |
| `minus-join-large-large` | MINUS | **751.1 ms (1.0×)** | 27.4 s (36.5×) | — | — | — |
| `minus-join-large-small` | MINUS | **5.59 ms** | 27.6 s | 63.2 s | — | — |
| `minus-join-small-large` | MINUS | 5.36 ms | 1,595.6 ms | 5.75 ms | **4.49 ms** | — |
| `exists-join-2-large-large-with-large-result` | EXISTS | **625.4 ms (1.0×)** | 48.5 s (77.5×) | — | — | — |
| `exists-join-2-large-large-with-small-join-result-1` | EXISTS | **50.8 ms (1.0×)** | 1,101.3 ms (21.7×) | 593.1 ms (11.7×) | 75.1 s (1477.0×) | — |
| `exists-join-2-large-large-with-small-join-result-2` | EXISTS | **53.5 ms (1.0×)** | 957.0 ms (17.9×) | 798.8 ms (14.9×) | 72.2 s (1349.6×) | — |
| `exists-join-3-chain-1` | EXISTS | **16.0 s (1.0×)** | 26.7 s (1.7×) | 116.3 s (7.3×) | 113.9 s (7.1×) | — |
| `exists-join-3-chain-2` | EXISTS | **20.2 s (1.0×)** | — | — | — | — |
| `exists-join-3-star-1` | EXISTS | **11.8 s (1.0×)** | 26.2 s (2.2×) | — | — | — |
| `exists-join-3-star-2` | EXISTS | **1,342.2 ms (1.0×)** | 94.6 s (70.5×) | 20.8 s (15.5×) | 130.5 s (97.2×) | — |
| `exists-join-large-large` | EXISTS | **756.6 ms (1.0×)** | 66.2 s (87.5×) | — | — | — |
| `exists-join-large-small` | EXISTS | **4.29 ms** | 26.7 s | 4.53 ms | — | — |
| `exists-join-small-large` | EXISTS | 5.39 ms | 16.3 s | **4.29 ms** | 8.16 ms | 9.00 ms |
| `union-constraint-filter-restrictive` | UNION | 29.8 s (7.3×) | 33.4 s (8.2×) | **4,074.9 ms (1.0×)** | 105.7 s (25.9×) | — |
| `union-constraint-from-star` | UNION | **1,813.0 ms (1.0×)** | 19.9 s (11.0×) | 31.3 s (17.3×) | 196.6 s (108.5×) | — |
| `union-constraint-large-join` | UNION | **863.6 ms (1.0×)** | 16.1 s (18.6×) | 146.9 s (170.1×) | 208.8 s (241.8×) | — |
| `union-constraint-small-join` | UNION | **328.7 ms (1.0×)** | 3,053.2 ms (9.3×) | 1,822.7 ms (5.5×) | 29.2 s (88.8×) | — |
| `union-no-constraint` | UNION | **1.23 ms** | 2,436.7 ms | 20.4 s | 110.2 s | — |
| `distinct-count-object-high-multiplicity` | GROUP BY / aggregate | **0.91 ms** | 26.5 ms | 97.0 ms | 86.4 ms | 216.0 ms |
| `distinct-count-object-low-multiplicity` | GROUP BY / aggregate | **1.61 ms** | — | — | — | — |
| `distinct-count-object-wrong-sort-order` | GROUP BY / aggregate | 14.5 s (1.9×) | **7,595.2 ms (1.0×)** | 10.1 s (1.3×) | 12.8 s (1.7×) | — |
| `group-by-complex-aggregate` | GROUP BY / aggregate | 18.1 s (1.6×) | **11.5 s (1.0×)** | 88.9 s (7.7×) | — | — |
| `group-by-count-object-high-multiplicity` | GROUP BY / aggregate | **0.94 ms** | 2.56 ms | 17.9 ms | 33.5 ms | — |
| `group-by-count-object-low-multiplicity` | GROUP BY / aggregate | **2,896.4 ms (1.0×)** | 52.6 s (18.1×) | — | — | — |
| `group-by-count-object-wrong-sort-order` | GROUP BY / aggregate | 18.2 s (20.8×) | 9,744.1 ms (11.1×) | **878.7 ms (1.0×)** | 13.3 s (15.2×) | — |
| `group-by-implicit-numeric-avg` | GROUP BY / aggregate | **0.88 ms** | 1,203.9 ms | 13.4 s | 3,673.5 ms | 126.6 s |
| `group-by-implicit-numeric-baseline` | GROUP BY / aggregate | **1.02 ms** | 2.46 ms | 891.8 ms | 3,294.2 ms | 121.9 s |
| `group-by-implicit-numeric-max` | GROUP BY / aggregate | **1.69 ms** | 1,106.9 ms | 4,519.0 ms | 3,740.4 ms | 127.4 s |
| `group-by-implicit-numeric-min` | GROUP BY / aggregate | **1.46 ms** | 1,134.2 ms | 2,892.7 ms | 3,810.4 ms | 125.9 s |
| `group-by-implicit-numeric-sum` | GROUP BY / aggregate | **0.84 ms** | 1,200.8 ms | 9,095.2 ms | 3,638.9 ms | 124.8 s |
| `group-by-implicit-string-baseline` | GROUP BY / aggregate | **1.19 ms** | 6.73 ms | 9,811.8 ms | 89.2 s | — |
| `group-by-implicit-string-max` | GROUP BY / aggregate | **89.6 ms (1.0×)** | 29.5 s (328.9×) | 62.1 s (693.5×) | 103.5 s (1155.2×) | — |
| `group-by-implicit-string-min` | GROUP BY / aggregate | **89.7 ms (1.0×)** | 30.1 s (335.0×) | 42.5 s (473.7×) | 105.6 s (1177.2×) | — |
| `group-by-string-groupconcat` | GROUP BY / aggregate | **1,829.2 ms (1.0×)** | — | — | — | — |
| `filter-few-results` | FILTER | **1,652.2 ms (1.0×)** | 27.5 s (16.6×) | 47.7 s (28.9×) | 87.1 s (52.7×) | — |
| `filter-language-en` | FILTER | 2,866.5 ms | **2.71 ms** | — | — | — |
| `filter-many-results` | FILTER | **1,706.6 ms (1.0×)** | 49.6 s (29.1×) | 48.3 s (28.3×) | 132.8 s (77.8×) | — |
| `numeric-abs` | Numeric functions | **1,212.3 ms (1.0×)** | 2,724.9 ms (2.2×) | 12.7 s (10.5×) | 4,236.6 ms (3.5×) | 127.2 s (105.0×) |
| `numeric-add` | Numeric functions | **0.98 ms** | 3,734.7 ms | 4,308.4 ms | 4,577.9 ms | 151.4 s |
| `numeric-baseline` | Numeric functions | **0.91 ms** | 1,201.7 ms | 9,147.3 ms | 3,614.9 ms | 122.6 s |
| `numeric-ceil` | Numeric functions | **1.01 ms** | 2,717.3 ms | 5,642.3 ms | 4,167.3 ms | 123.9 s |
| `numeric-filter-bin-search-fifty-fifty` | Numeric functions | **1.45 ms** | 426.0 ms | 2,807.3 ms | 4,225.9 ms | — |
| `numeric-filter-bin-search-ninetyfive-five` | Numeric functions | **1.46 ms** | 278.0 ms | 1,592.6 ms | 3,883.4 ms | — |
| `numeric-filter-bin-search-seventy-thirty` | Numeric functions | **1.36 ms** | 361.7 ms | 2,111.9 ms | 4,059.8 ms | — |
| `numeric-floor` | Numeric functions | **0.89 ms** | 2,722.8 ms | 5,577.2 ms | 4,202.9 ms | 124.1 s |
| `numeric-greater` | Numeric functions | **0.95 ms** | 1,733.9 ms | 2,832.9 ms | 3,133.3 ms | 125.8 s |
| `numeric-round` | Numeric functions | **0.99 ms** | 2,717.5 ms | 5,618.9 ms | 4,274.5 ms | 125.1 s |
| `date-day` | Date functions | 3,742.9 ms (1.8×) | 3,726.9 ms (1.8×) | **2,129.2 ms (1.0×)** | 10.3 s (4.8×) | 117.2 s (55.1×) |
| `date-month` | Date functions | 3,721.5 ms (1.1×) | 3,725.7 ms (1.1×) | **3,502.0 ms (1.0×)** | 10.3 s (2.9×) | 118.3 s (33.8×) |
| `date-year` | Date functions | 3,789.0 ms (1.9×) | 2,796.2 ms (1.4×) | **2,000.2 ms (1.0×)** | 10.4 s (5.2×) | 122.2 s (61.1×) |
| `regex-3` | String / REGEX | **32.1 s (1.0×)** | — | — | — | — |
| `regex-3-contains` | String / REGEX | **8,516.0 ms (1.0×)** | — | 193.7 s (22.7×) | 249.2 s (29.3×) | — |
| `regex-3-fixed` | String / REGEX | **29.8 s (1.0×)** | — | 222.3 s (7.5×) | — | — |
| `regex-prefix-1` | String / REGEX | 636.3 ms (2.8×) | **226.9 ms (1.0×)** | 225.3 s (993.1×) | — | — |
| `regex-prefix-2` | String / REGEX | 131.5 ms (2.7×) | **48.6 ms (1.0×)** | 219.2 s (4507.9×) | — | — |
| `regex-prefix-3` | String / REGEX | 63.7 ms (4.4×) | **14.3 ms (1.0×)** | 240.4 s (16786.5×) | — | — |
| `strafter` | String / REGEX | **9,053.8 ms (1.0×)** | — | 254.8 s (28.1×) | — | — |
| `strbefore` | String / REGEX | **9,006.1 ms (1.0×)** | — | 251.5 s (27.9×) | — | — |
| `strends` | String / REGEX | **7,852.4 ms (1.0×)** | — | 205.6 s (26.2×) | 247.2 s (31.5×) | — |
| `strlen` | String / REGEX | **7,729.0 ms (1.0×)** | — | 204.5 s (26.5×) | — | — |
| `strstarts` | String / REGEX | **136.7 ms (1.0×)** | — | 204.2 s (1493.8×) | 243.9 s (1784.4×) | — |
| `transitive-path-large-join-and-plus` | Transitive paths | **773.6 ms (1.0×)** | — | — | — | — |
| `transitive-path-plus` | Transitive paths | 4,235.8 ms (1.3×) | **3,382.1 ms (1.0×)** | — | 12.1 s (3.6×) | 64.3 s (19.0×) |
| `transitive-path-plus-fixed-subject` | Transitive paths | **1.83 ms** | 5.77 ms | — | 19.0 ms | 26.0 ms |
| `transitive-path-small-join-and-plus` | Transitive paths | **6.25 ms** | 49.9 ms | — | 156.4 ms | 770.0 ms |
| `result-size-large` | Result size / export | **493.3 ms (1.0×)** | 4,104.9 ms (8.3×) | 20.4 s (41.4×) | 1,393.5 ms (2.8×) | 11.6 s (23.5×) |
| `result-size-medium` | Result size / export | **96.1 ms (1.0×)** | 511.9 ms (5.3×) | 640.2 ms (6.7×) | 150.7 ms (1.6×) | 136.0 ms (1.4×) |
| `result-size-small` | Result size / export | 7.67 ms | 34.6 ms | 4.58 ms | **2.25 ms** | 5.00 ms |
| `result-size-tiny` | Result size / export | 7.30 ms | 25.5 ms | 0.72 ms | **0.55 ms** | 3.00 ms |
| `result-size-xlarge` | Result size / export | **4,513.1 ms (1.0×)** | 39.3 s (8.7×) | 21.6 s (4.8×) | 15.6 s (3.4×) | 125.4 s (27.8×) |

## 2. Result correctness

_No correctness check available for this run._

## 3. Import / indexing

| engine | import time | throughput | peak RAM | index size | notes |
|---|---|---|---|---|---|
| Fluree | 5,565 s (1:32:45) | 1.47 M input triples/s | 248.9 GiB peak RSS (includes memory the allocator had freed but not yet returned; available system memory stayed above 438 GiB during the import) | 181 GB | From the 2026-12-02 import of this store; the 2026-12-03 query run reused that ledger and did not re-import. Imported from the pinned dump (SHA-256 verified), re-split into 2,047 single-member gzip shards of 4,000,000 lines each: 8,186,371,175 input lines in 5,565 s (1.47 M/s), 2,047 commits, 180,680,492,727-byte ledger. Fluree stores distinct triples: 5,769,091 duplicate statements collapsed, and COUNT(*) after import = 8,180,602,084. Peak RSS is the import process's maximum resident set size (/usr/bin/time -v). |
| QLever | 8,653 s (2:24:13) | 0.95 M triples/s | n/a (mmap index) | 180 GB | Parallel-parsed the single N-Triples stream (no @prefix) at ~2.8M/s from pigz -dc. QLever indexed 8,180,599,054 triples (Fluree: 8,180,602,084 distinct triples, 3,030 more). First attempt failed merging 816 partial vocabularies on the default 1024 fd limit inside Docker; fixed with --ulimit nofile=1048576 and re-ran. |
| Virtuoso | ~108 min (40 min initial + 68 min geo-fix reload) | n/a | n/a | 367 GB (virtuoso.db; 434 GB db dir) | Loaded 8,174,845,462 triples. 629/1444 shards initially aborted on Wikidata geo:wktLiteral (RDFGE error; no INI flag to disable; known Virtuoso issue), fixed by filtering wktLiteral from the failed shards and reloading -> drops ~11.5M geo-coordinate triples (99.86% of dataset). 4 shards hit an RDF_LANGUAGE primary-key race on parallel load. |
| MillenniumDB | 5.05 h (18,193 s) | 0.45 M triples/s | n/a | 327 GB | Imported 8,180,602,084 triples (the same distinct-triple count as Fluree -- cleanest full load of the non-Fluree/QLever engines, no data loss). Server buffer total must stay below available RAM (288GB total failed to allocate right after the import). |
| Apache Jena (TDB2/Fuseki) | ~32 h (xloader) | n/a | n/a | 655 GB | Loaded the full 8,186,371,175 input triples. By far the slowest loader: xloader phases nodes -> ingest data -> build SPO/POS/OSP permutations (each a sort over 8.19B), ~32h total. Largest index of all engines (655 GB). |

- **QLever phases:** parse ~48min, then convert-to-global-ids + 6-permutation sort/build

- **Apache Jena (TDB2/Fuseki) phases:** node table -> data ingest -> 3 permutation index builds (SPO/POS/OSP)

## 4. Environment & dataset

- **Dataset:** Wikidata Truthy — Wikidata 'truthy' dump (latest-truthy.nt.gz): 8,186,371,175 N-Triples lines, 8,180,602,084 distinct triples
  - source: https://dumps.wikimedia.org/wikidatawiki/entities/latest-truthy.nt.gz
  - version: snapshot 2026-05-29 11:17:24 GMT (rolling latest; pinned as GitHub release wikidata-truthy-source-20260529). Paper used 'as of 2025-04-18', no longer on the live mirror. · SHA-256 `9fb5a16502ac05d9b9aad9f161bfe4e3e9ac514e142d7cf5ae4efd030b9f739a`
  - **8,180,602,084 triples**, 13,306 predicates, 250,814,143 subjects, 1,671,906,898 objects · on-disk 70,497,233,745 bytes (~70.5 GB compressed .nt.gz; ~700 GB+ uncompressed)
- **Hardware:** AWS r7a.16xlarge — AMD EPYC (Zen 4), no-SMT, 64 cores, 512 GB RAM, 3 TB gp3 (12000 IOPS / 600 MB/s), Ubuntu 24.04
- **Method:** 1 warmup + 3 timed runs, median reported, 300 s timeout, results as `text/tab-separated-values`
  - QLever result cache disabled + cleared per query. Reference engine: QLever.

| engine | version | config |
|---|---|---|
| Fluree | v5.0.1 | x86_64 Linux release build (`fluree --version` = `fluree 5.0.1`). Server: `fluree server run --listen-addr 127.0.0.1:8090`, default cache. Queries measured 2026-12-03 on the retained ledger from the 2026-12-02 import of the same store (no re-import; COUNT(*) re-checked = 8,180,602,084). That import: `fluree create wikidata --from <shards dir>` with default (automatic) settings -- memory budget 403,980 MB, parallelism 64, chunk size 768 MB; ulimit -n 1048576. |
| QLever | latest (`b802870 (adfreiburg/qlever:latest)`) | index -m 300G, num-triples-per-batch 10M, vocab on-disk-compressed; server MEMORY_FOR_QUERIES 200G, result cache disabled+cleared per query; docker --ulimit nofile=1048576 (required for vocab merge) |
| Virtuoso | 7.2.5.1 (Ubuntu apt, virtuoso-opensource-7) (`07.20.3229`) | NumberOfBuffers 32M / MaxDirtyBuffers 24M (~256GB), ServerThreads 200, MaxQueryExecutionTime 300s, ResultSetMaxRows 10M. Loaded via ld_dir of 1444 single-member .nt.gz shards into graph <https://www.wikidata.org/>, 32 parallel rdf_loader_run. Queries: form-POST (url-encoded query=) + default-graph-uri. No result cache (warm buffers, like Fluree). |
| MillenniumDB | v1.0.0 (`6118e08 (built from source)`) | cmake Release build (deps: libboost-all-dev, libicu-dev, libncurses-dev, libssl-dev). Import: pigz -dc | mdb import --format ttl --buffer-strings 100GB --buffer-tensors 100GB. Server: --versioned-buffer 120GB, strings 15/10GB, tensors 5/5GB, --threads 64 --timeout 300. Endpoint :1234/sparql (body POST). No result cache. |
| Apache Jena (TDB2/Fuseki) | 6.1.0 | TDB2 store built with tdb2.xloader (--loc ~/tdb2-wikidata). Served via Fuseki (JVM -Xmx64g, --timeout=300000 i.e. 300s, dataset /wikidata). Endpoint :3030/wikidata/sparql (body POST). No result cache. openjdk-21 (Temurin not needed). |

**Caveats**
- Wikidata Truthy is the second dataset with a published SPARQLoscope reference (alongside DBLP).
- NOT comparable to the published SPARQLoscope table / paper: that used the 2025-04-18 truthy snapshot (~7.94B, gone from the live mirror); this is the 2026-05-29 snapshot (~8.19B input lines). Engine-vs-engine on this hardware specification is valid; absolute per-query COUNTs will not match the paper's reference yaml.
- Fluree v5.0.1, measured 2026-12-03 with default settings on the ledger imported 2026-12-02: 105/105 completed, no timeouts. With zero failures the P=2/P=10 penalized means equal the plain means. Many SPARQLoscope queries are COUNT-dominated, which suits Fluree — weigh the aggregate lead accordingly. Fluree is not fastest everywhere: QLever leads the String / REGEX prefix queries, filter-language-en and the number-of-objects and number-of-subjects counts (number-of-objects: Fluree 10.1 ms vs QLever 1.2 ms), and Virtuoso, MillenniumDB or Jena lead a number of small-result joins (see §1b–§1c).
- Timings are recorded as fractional milliseconds from curl's %{time_total}. For QLever, Virtuoso and MillenniumDB every successful response body was saved (--save-outputs) and archived under s3://fluree-benchmark-data/runs/wikidata-truthy-20260610/<engine>/query-outputs/ as a debugging record. Jena's numbers carry whole-second rounding (benchmarked 2026-06-05; the ~32 h reload made re-benchmarking on the fractional-ms harness impractical).
- The engines were not measured at the same time: Fluree v5.0.1 ran on 2026-12-03, the other engines in June 2026, each on its own r7a.16xlarge with the same disk configuration, the same pinned dump and the same harness and query files. Full-sweep timings at this scale are also cache-state sensitive (the same query can measure tens of percent differently depending on what ran before it), so treat per-query differences under ~20% as within environmental noise.
- QLever result cache disabled + cleared per query (re-executes each run) to match Fluree's no-result-cache behavior; stricter than the paper's run-once-with-warm-cache protocol.
- Counting answers: Fluree stores distinct triples — COUNT(*) = 8,180,602,084 from 8,186,371,175 input lines (5,769,091 duplicate statements collapsed) — the same count MillenniumDB imported. QLever indexed 8,180,599,054 (3,030 fewer). Fluree and QLever agree exactly on 13,306 predicates and 250,814,143 subjects. Literal counts differ by the same 3,030 (Fluree 6,788,371,325 vs QLever 6,788,368,295) and distinct-object counts by 79,568 (Fluree 1,671,906,898 vs QLever 1,671,827,330, 0.005%); the cause of these differences was not investigated.
- Both Fluree and QLever were indexed with a raised open-file limit (nofile 1048576): Fluree's import ran with ulimit -n 1048576, and QLever's vocabulary merge failed on the default 1024 fd limit inside Docker until --ulimit was set.
- Result-equivalence (per-query correctness): no full multi-row result-equivalence diff was run. The counting answers above are the cross-engine check available for this run; all 105 Fluree responses returned HTTP 200.
- Virtuoso (benchmarked 2026-06-11) loaded 8,168,210,937 triples: Wikidata's geo:wktLiteral coordinates trigger Virtuoso's RDFGE error which aborts whole load shards (no INI flag to disable), so this run pre-filters wktLiteral from all shards uniformly (~11.5M geo-coordinate triples dropped, see common/engine-setup/virtuoso.md). To give Virtuoso its best result, the stock ini's MaxQueryCostEstimationTime=400 gate was disabled (=0) -- with it, Virtuoso rejects the big join queries with HTTP 500 'estimated execution time exceeds the limit' before executing (join-2-largest-result and others would not run at all); the 300s execution timeout still applies. 81/105 passed.
- MillenniumDB (benchmarked 2026-06-11) loaded the full 8,180,602,084 triples (matches QLever exactly). 67/105 passed, no HTTP errors -- slowest of the loaded engines on the heavy COUNT/join/string categories, but a clean complete load. COUNT(*) is not verifiable post-load on MDB (a full scan exceeds its own 300s timeout); load verified by import stats + the 327 GB index.
- Apache Jena loaded the full 8,186,371,175 triples but is the weakest at query time: 31/105 passed, 74 timeouts (no HTTP errors). Cold TDB2 page reads on the 655 GB index + no COUNT fastpath mean the COUNT-dominated SPARQLoscope queries overwhelmingly hit the 300s cap (geo-mean P=2 151.5 s; with 74 of 105 queries timing out, the median query hits the 300 s cap).
