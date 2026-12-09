# BSBM Explore across data models

The [Berlin SPARQL Benchmark](http://wbsg.informatik.uni-mannheim.de/bizer/berlinsparqlbenchmark/) (BSBM) ships its
e-commerce Explore workload in two versions: SPARQL over RDF, and SQL over a relational schema. We ported the same
workload to Cypher and to MongoDB's aggregation pipeline. We then ran it on nine databases covering four data models,
with the same data, the same query instances, the same test driver and the same hardware.

All results are at BSBM's 100M scale: 284,826 products, 100,000,748 RDF triples or 16.0 million relational rows. They
cover two database server sizes, 16 and 32 vCPUs. Explore is read-only. This comparison does not include BSBM's
Business Intelligence or update workloads.

| Engine | Data model and query language |
|---|---|
| Fluree v5.0.1 | RDF, SPARQL |
| Virtuoso 7.2.17 Open Source | RDF, SPARQL |
| Oxigraph 0.5.13 | RDF, SPARQL |
| Neo4j® 5.26.33 Community | property graph, Cypher |
| Memgraph 3.11.0 | property graph, Cypher |
| FalkorDB 6.0.4 | property graph, Cypher |
| MongoDB® 8.0.38 Community | documents, aggregation pipeline |
| PostgreSQL 16.15 | relational, SQL |
| MySQL 8.0.46 Community | relational, SQL |

## Results

On the 32-vCPU server, **Fluree peaked at 2,077,040 query mixes per hour (14,424 queries/s) with 64 clients**:

- 1.58× Neo4j's peak (1,311,815)
- 1.92× Memgraph's (1,083,196)
- 2.17× MongoDB's (955,878)
- 5.89× MySQL's (352,419)
- 6.19× PostgreSQL's (335,724)
- 6.84× FalkorDB's (303,787)
- 22.0× Virtuoso's (94,274 †)
- 27.5× Oxigraph's (75,613)

On the 16-vCPU server, Fluree peaked at 1,077,360. That is 1.63× Neo4j (659,898), 1.90× MongoDB (567,102),
1.98× Memgraph (542,842 †), 3.00× PostgreSQL (358,754), 3.35× MySQL (322,023 †), 7.25× FalkorDB (148,677),
17.1× Virtuoso (63,104 †) and 25.7× Oxigraph (41,999). With one client, Fluree ran 67,047 mixes per hour on the
16-vCPU server; the next fastest engine, Neo4j, ran 42,480 †. Virtuoso ran faster at 16 and more clients in our
earlier BSBM run; see *Virtuoso in our earlier BSBM run* below.

![BSBM 100M Explore throughput at 64 concurrent clients on 16- and 32-vCPU database servers for the nine engines, coloured by data model; higher is faster](../../../assets/bsbm-cross-model-c64.svg)

![BSBM 100M Explore throughput versus concurrent clients on the 32-vCPU database server for the nine engines; higher is faster](../../../assets/bsbm-cross-model-clients-32v.svg)

![BSBM 100M Explore throughput versus concurrent clients on the 16-vCPU database server for the nine engines; higher is faster](../../../assets/bsbm-cross-model-clients-16v.svg)

Each value is the median of three repeats, in query mixes per hour (QMpH). One mix is 25 queries, so queries per
second = QMpH × 25 / 3,600. Columns are concurrent clients.

**32 vCPU** (database m7a.8xlarge, 128 GiB; driver m7a.8xlarge)

| Engine | 1 | 4 | 8 | 16 | 32 | 64 | 128 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Fluree v5.0.1** | **63,311** | **256,326** | **486,086** | **876,316** | **1,610,867** | **2,077,040** | **2,063,646** | **2,077,040 @64** |
| Neo4j 5.26.33 Community | 40,315 † | 152,938 † | 311,848 | 621,110 | 1,128,945 | 1,311,815 | 1,282,094 | 1,311,815 @64 |
| Memgraph 3.11.0 | 31,408 | 124,643 | 250,011 | 493,237 | 942,662 | 1,083,196 | 1,080,562 | 1,083,196 @64 |
| MongoDB 8.0.38 | 36,395 † | 132,952 | 272,628 | 539,276 | 886,260 | 955,878 | 932,738 | 955,878 @64 |
| PostgreSQL 16.15 | 34,728 | 120,755 | 232,855 | 321,832 | 335,724 | 331,707 | 333,355 | 335,724 @32 |
| MySQL 8.0.46 | 27,783 | 93,154 | 168,629 † | 266,867 | 350,130 † | 351,756 † | 352,419 | 352,419 @128 |
| FalkorDB 6.0.4 | 9,347 | 37,839 | 74,542 | 151,186 | 292,380 | 300,328 | 303,787 | 303,787 @128 |
| Virtuoso 7.2.17 | 15,181 | 27,394 † | 38,237 † | 55,553 † | 82,151 † | 94,274 † | error ✕ | 94,274 @64 |
| Oxigraph 0.5.13 | 3,495 † | 10,112 | 19,980 | 37,011 † | 64,745 | 69,794 | 75,613 | 75,613 @128 |

**16 vCPU** (database m7a.4xlarge, 64 GiB; driver m7a.2xlarge)

| Engine | 1 | 4 | 8 | 16 | 32 | 64 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Fluree v5.0.1** | **67,047** | **268,605** | **479,331** | **829,077** | **1,074,532** | **1,077,360** | **1,077,360 @64** |
| Neo4j 5.26.33 Community | 42,480 † | 160,085 † | 346,005 | 617,306 | 659,898 | 642,793 † | 659,898 @32 |
| Memgraph 3.11.0 | 33,984 | 133,796 † | 264,872 | 515,368 | 542,842 † | 537,667 | 542,842 @32 |
| MongoDB 8.0.38 | 36,749 | 141,893 | 284,507 | 516,795 † | 567,102 | 550,710 | 567,102 @32 |
| PostgreSQL 16.15 | 34,120 | 124,951 | 233,104 | 358,754 | 358,219 | 353,192 | 358,754 @16 |
| MySQL 8.0.46 | 27,389 | 99,509 | 184,429 | 310,552 | 322,023 † | 319,901 | 322,023 @32 |
| FalkorDB 6.0.4 | 9,472 | 37,544 | 74,729 | 143,352 | 148,434 | 148,677 | 148,677 @64 |
| Virtuoso 7.2.17 | 14,719 † | 26,116 † | 40,745 † | 56,841 † | 63,104 † | 62,033 † | 63,104 @32 |
| Oxigraph 0.5.13 | 3,494 | 10,459 † | 20,912 | 40,177 | 40,134 | 41,999 | 41,999 @64 |

† The cell missed an acceptance check; the table still shows its median. ✕ A repeat failed, so the cell has no median.
These cells were not re-run:

- **32 vCPU:**
  - Neo4j at 1 client spread 28.2%, and its fastest repeat ran 115 s, under the 120-s minimum. At 4 clients it spread 15.0%. In both cells the first repeat was the slow one.
  - MongoDB at 1 client spread 7.7%.
  - MySQL spread 5.2% at 8 clients, 9.0% at 32 and 7.6% at 64.
  - Virtuoso's repeats returned different result counts at 4, 16, 32 and 64 clients (see *Virtuoso incomplete
    results* below), and spread 9.4% at 4 clients, 5.6% at 8, 12.6% at 32 and 6.0% at 64. At 128 clients two of
    the three repeats stopped on an HTTP 500 response from Virtuoso's endpoint, one after 5 seconds and one after
    2.5 minutes; Virtuoso logged no error.
  - Oxigraph spread 9.5% at 1 client and 6.7% at 16.
- **16 vCPU:**
  - Neo4j spread 5.7% at 1 client, 9.6% at 4 and 5.9% at 64.
  - Memgraph spread 7.4% at 4 clients. At 32 clients one repeat returned a different Q3 result count (an average of
    5.31 rows instead of 5.32 over the same 25,800 executions).
  - MongoDB spread 5.0% at 16 clients.
  - MySQL spread 5.2% at 32 clients.
  - Virtuoso spread 6.0% at 1 client and 9.4% at 4, and its repeats returned different result counts at 8, 16, 32
    and 64 clients.
  - Oxigraph spread 9.9% at 4 clients.

Apart from Virtuoso's 128-client cell, every repeat of every cell completed all its mixes, with no errors or timeouts.

The data for every cell is in [results/](results/):

- [summary.tsv](results/summary.tsv): one row per cell, with median, range, spread, shortest repeat and acceptance.
- `<tier>/<engine>/cells.jsonl`: every cell's record, including calibration pilots, the driver command and per-query
  result counts.
- `<tier>/<engine>/xml/`: the BSBM driver's XML report for each measured repeat.

## What makes it the same test

- **Same data.** All engines start from BSBM's own generator (bsbmtools 0.2, `-fc -pc 284826`).
  - Fluree, Virtuoso and Oxigraph load its N-Triples output, the same pinned file.
  - The other six load its SQL output: one table per entity, ten tables. PostgreSQL and MySQL load the tables as
    they are. The graph and document engines load converted copies ([cypher/convert_sql_dump.py](cypher/convert_sql_dump.py),
    [mongodb/convert_mongo.py](mongodb/convert_mongo.py)).
  - Every load is checked against the same per-table row counts or triple count ([pins.json](pins.json)).
- **Same query instances.** The generator writes the driver's parameter files byte-identically for its RDF and SQL
  outputs, and every run uses seed 808080. Every engine therefore executes the same sequence of queries, about the
  same products, features, vendors and dates.
- **Same driver.** Every engine runs the stock BSBM test driver.
  - Fluree, Virtuoso and Oxigraph run it in SPARQL mode over HTTP, with the [capacity protocol's](../capacity/README.md)
    keep-alive patch and the same command line.
  - The others run it in SQL mode: JDBC for PostgreSQL and MySQL, and our [Cypher and MongoDB connection
    classes](driver/) for the rest. The patch to the driver itself changes four lines.
  - In every mode the driver reads and counts every result row, and records time per query and mix.
- **Same answers.** In 100 single-client mixes with the same seed, all nine engines returned identical per-query
  result counts (average, minimum and maximum) for the eight queries that return rows (Q1–Q5, Q7, Q8 and Q10). The
  three RDF engines also agree on Q11.
  - The other three queries return a different shape by design. Q9 asks for a reviewer's description: the graph and
    document engines return the reviewer as one node or document, SQL returns joined rows, and SPARQL returns
    triples. Q11 and Q12 return all of one offer's data, and Q12 is a CONSTRUCT in SPARQL. These have the same
    meaning but different row counts. For the SPARQL DESCRIBE and CONSTRUCT queries the driver counts bytes of RDF/XML,
    which differ between serializers.
  - The validation runs are the `explore__c1__pilot` cells, except Fluree's, which is `explore__c1__qualification`.
- **Same protocol.** Before every cell the database was restarted from its loaded store and its row counts checked.
  1,000 warm-up mixes then ran before measurement.
  - For each client count, a calibration pilot sized three measured repeats to about 180 seconds each (run-sweep.py).
  - A cell is accepted when all three repeats are valid, each ran at least 120 s, they agree within 5%, and they
    returned the same per-query result counts. The three repeats run the same query instances, so a correct engine
    returns identical counts.
  - Fluree's cells follow the same rules under the main report's [capacity protocol](../capacity/README.md), whose
    pilot is sized from a qualification run.
- **Same hardware.**
  - **16-vCPU tier:** the database ran on an AWS m7a.4xlarge (16 vCPU, 64 GiB) with a separate m7a.2xlarge (8 vCPU,
    32 GiB) driver host.
  - **32-vCPU tier:** both hosts were resized to m7a.8xlarge (32 vCPU, 128 GiB) and every engine was re-measured.
  - Both hosts were in the same availability zone (us-east-1b).
  - Database hosts used 500-GB gp3 volumes (6,000 IOPS, 500 MiB/s).
  - Every host ran Ubuntu 24.04, and only one engine ran at a time.
  - The 16-vCPU Fluree cells come from the same v5.0.1 run as the [main BSBM report's](../README.md) 100M Explore
    results.

Neo4j, Memgraph, FalkorDB, MongoDB, PostgreSQL and MySQL were measured on November 14–20, 2026, Fluree v5.0.1 on
December 3, 2026, and Virtuoso and Oxigraph on December 8, 2026.

## Engine settings

Every engine ran in its own default configuration except for the settings listed here, all of which are in
[server.sh](server.sh), [sql/](sql/) and, for Virtuoso's base profile, [../engines/](../engines/). Memory settings
target the 64-GiB host. We kept them unchanged on the 128-GiB host so that the second tier measures CPU scaling with
the same configuration.

| Engine | Installed as | Settings |
|---|---|---|
| Fluree v5.0.1 | Release binary | Durable commits (`FLUREE_STORAGE_FSYNC=1`) and background indexing at a 2-MiB novelty threshold, as in the main BSBM report ([capacity protocol](../capacity/README.md)). |
| Neo4j 5.26.33 Community | Docker `neo4j:5.26-community`, pinned by digest | Heap 16 GiB (initial = max), page cache 24 GiB. Uniqueness constraint (index) on `nr` for every label. Bolt, Neo4j Java driver 5.28.5. |
| Memgraph 3.11.0 | Docker `memgraph/memgraph:3.11.0`, pinned by digest | Defaults (in-memory transactional mode). Label-property index on `nr` for every label. Loaded in analytical mode, switched back to transactional and snapshotted before measuring. Bolt, Neo4j Java driver 5.28.5. |
| FalkorDB 6.0.4 | Docker `falkordb/falkordb`, pinned by digest | `RESULTSET_SIZE -1 TIMEOUT 0` lifts the image's default 10,000-row result cap and 1-s query timeout. Index on `nr` for every label. Loaded with `falkordb-bulk-loader` 1.2.0. RESP, FalkorDB Java client 0.17.0. |
| MongoDB 8.0.38 Community | Docker `mongo:8.0`, pinned by digest | WiredTiger cache 24 GB, container memory limit 56 GB (`--memory`), open-file limit 64,000, and the transparent-huge-page settings from MongoDB 8.0's production notes. Linux 6.8 kernel (see below). Indexes on the relational baseline's foreign-key and link-table columns. MongoDB Java driver 5.15.0. |
| PostgreSQL 16.15 | Ubuntu 24.04 package | `shared_buffers` 16 GB, `effective_cache_size` 48 GB, `work_mem` 32 MB, `random_page_cost` 1.1, `effective_io_concurrency` 200, `jit` off; C collation. JDBC 42.7.4. |
| MySQL 8.0.46 Community | Ubuntu 24.04 package | `innodb_buffer_pool_size` 40 GB, `innodb_redo_log_capacity` 8 GB, `O_DIRECT`, binary log off. JDBC (Connector/J) 8.4.0. |
| Virtuoso 7.2.17 Open Source | Official release binary, pinned by SHA-256 | OpenLink's 64-GiB profile: 5,450,000 buffers (about 44 GB), 4,000,000 dirty buffers, 256 server and HTTP threads; query cost-estimate rejection off. `ThreadsPerQuery` 1 (profile: 4) and `MaxQueryExecutionTime` 0 (see below). Data in the graph `http://bsbm.org/`, queried with `default-graph-uri`. Transaction-log fsync on, as in the main report. |
| Oxigraph 0.5.13 | Official release binary, pinned by SHA-256 | Defaults (`oxigraph serve`, read-write). |

Notes on settings we tried:

- **Virtuoso in our earlier BSBM run.** The [main BSBM report](../README.md#compared-with-qlever-and-virtuoso) measured
  the same Virtuoso 7.2.17 release in September 2026, with the same data, test driver and instance types, and
  Virtuoso ran faster there at higher client counts: 167,337 and 169,431 mixes per hour at 16 and 32 clients on the
  16-vCPU server, against 56,841 and 63,104 here. Both September cells were flagged because their repeats returned
  different result counts. At 1 and 8 clients the two runs were closer: 16,724 and 49,395 in September, 14,719 and
  40,745 here. In shorter checks on the 16-vCPU server we re-ran Virtuoso with September's exact configuration file,
  with `ThreadsPerQuery` 1 and 4, and on a freshly loaded database; each stayed near this run's figure at 32 clients.
  Q7 and Q10 had the same geometric-mean time as in September but occasional much slower instances (up to 2.2 s,
  against at most 0.4 s in September), and the server was busy in its own code rather than waiting on disk. We have
  not found the cause. Measured against September's highest figure, Fluree's 16-vCPU peak would be 6.4× Virtuoso's
  rather than 17.1×.
- **Virtuoso incomplete results.** Under concurrent load, Virtuoso 7.2.17 occasionally returns a correct but truncated
  result: HTTP 200, a complete SPARQL XML document, the first few rows of the right answer and no partial-result
  header. A probe that ran 600 Q2 and Q11 instances from many connections counted 4 to 16 short results per 100,000
  queries with 64 connections, depending on the settings below, and 0.2 with 8. None of these changed it: `ThreadsPerQuery` 1, `MaxQueryExecutionTime`
  0, read-uncommitted isolation, 8-GB `MaxQueryMem`, 16 or 32 HTTP threads, a new connection every 20 requests, or
  unique query text per request. Cells where it changed a repeat's result counts are marked.
- **Virtuoso time limit.** With `MaxQueryExecutionTime` set, Virtuoso's /sparql endpoint runs every query in its
  "anytime" partial-result mode, which can end a query early with an HTTP 500 when the client set no timeout. We set
  it to 0, so the driver's 300-s timeout applies, as for every engine. With it at 0, every cell up to 64 clients
  completed; the 128-client failures above still occurred.
- **Virtuoso restarts.** After concurrent load, Virtuoso sometimes kept running for minutes after the stop signal,
  writing to its transaction log. [../engines/virtuoso-control.sh](../engines/virtuoso-control.sh) waits 300 s, then
  kills it; the next start replays the log before it answers, and `server.sh start` checks the counts as usual. Once,
  right after the bulk load, the endpoint stopped answering HTTP requests until a restart.
- **Virtuoso parallelism.** In short checks, `ThreadsPerQuery` 1 was faster than the profile's 4 at one client and
  the same at 32 clients.
- **Cypher query parameters.** The Cypher driver sends every BSBM parameter as a query parameter, as Cypher
  applications do. The query text therefore stays constant per template and the engine can reuse its cached plan.
  Inlining the values as literals made every Neo4j query pay a fresh parse and plan.
- **MongoDB memory limit.** Without a container memory limit, the tcmalloc allocator bundled with mongod 8.0 reads the
  cgroup's unlimited memory setting (`max`) as zero and sizes every per-CPU cache to zero
  ([SERVER-109273](https://jira.mongodb.org/browse/SERVER-109273)). Throughput then collapsed under concurrency, with
  much of the CPU time spent in allocator locks. With the 56-GB limit, mongod uses its normal cache sizing, as a native
  install does.
- **MongoDB kernel.** We measured MongoDB on Ubuntu's 6.8 LTS kernel because tcmalloc's per-CPU mode is affected by a
  restartable-sequences change in Linux 6.19 and later. PostgreSQL, MySQL, Neo4j, Memgraph, FalkorDB, Virtuoso and
  Oxigraph ran on the image's default 7.0 kernel.
- **Indexes for PostgreSQL and MySQL.** BSBM's SQL schema defines only `(product, X)` keys on the two link tables, so
  both engines got secondary indexes on `productFeature` and `productType`
  ([sql/mysql-indexes.sql](sql/mysql-indexes.sql)). Q5 joins on the first, and Q1, Q3 and Q4 on the second.
  PostgreSQL otherwise gets the same indexes as BSBM's MySQL schema.

## How the queries were ported

- **SPARQL.** Fluree, Virtuoso and Oxigraph run BSBM's own SPARQL Explore queries from the toolkit, unchanged.
- **SQL.** PostgreSQL and MySQL run BSBM's own SQL Explore queries from the toolkit, unchanged. BSBM's SQL Q7 drops a
  product's offers when the product has no reviews; SPARQL, Cypher and MongoDB keep them. None of the products in the
  validation run hit that case.
- **Cypher.** There is no official BSBM Cypher version, so we wrote one ([cypher/queries/explore](cypher/queries/explore)).
  - The queries follow SPARQL's semantics, written in the shape of the SQL version (numeric ids instead of IRIs).
  - The graph has one node label per entity table and one relationship type per foreign key or link table. Its model
    is in [convert_sql_dump.py](cypher/convert_sql_dump.py).
  - Neo4j and Memgraph run the same text.
- **Cypher for FalkorDB.** Five queries have FalkorDB-specific versions with the same meaning and result counts
  ([cypher/queries-falkordb](cypher/queries-falkordb/README.md)).
  - FalkorDB lacks `EXISTS {}` subqueries and temporal types in its bulk loader, so two queries use pattern predicates
    and two compare ISO-8601 date strings.
  - Three queries are restructured so FalkorDB's planner starts from the indexed product instead of scanning all
    reviews, vendors or offers.
- **MongoDB.** Aggregation pipelines over a document model that follows MongoDB's schema guidance
  ([mongodb/queries/explore](mongodb/queries/explore), [convert_mongo.py](mongodb/convert_mongo.py)).
  - Products embed their type and feature ids, replacing the two link tables.
  - Offers, reviews, people, vendors, producers, types and features are separate collections referenced by id.
  - Indexes mirror the relational foreign-key and link-table indexes ([indexes.js](mongodb/indexes.js)).

## Reproduce

[REPRODUCE.md](REPRODUCE.md) walks through generating the data, installing and loading each engine, building the
driver, and running the sweep. Every engine version, Docker image digest, client JAR and dataset file is pinned in
[pins.json](pins.json). To reproduce Fluree's cells, follow the [main BSBM report](../README.md) and its
[capacity protocol](../capacity/README.md) at the same scale.

---

Neo4j is a registered trademark of Neo4j, Inc. MongoDB is a registered trademark of MongoDB, Inc. Virtuoso is a
trademark of OpenLink Software. Memgraph, FalkorDB and Oxigraph are trademarks of their respective owners. Postgres, PostgreSQL and the Slonik Logo are trademarks or
registered trademarks of the PostgreSQL Community Association of Canada, and used with their permission. Oracle,
Java and MySQL are registered trademarks of Oracle and/or its affiliates. Other names may be trademarks of their
respective owners.
