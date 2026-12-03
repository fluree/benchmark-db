# WGPB v5.0.1 evidence

These files accompany the December 3, 2026 [report](../REPORT.md).

| File | Contents |
|---|---|
| [artifacts.tar.gz](artifacts.tar.gz) | Verified archive: 850 queries, runner, summarizer, validators and run script, raw timings for the reported pass and the confirmation pass, all 2,550 measured TSV responses of the reported pass, TI3-40 probe and validation lookups, the 14 solution-validated JSON responses, answer comparison, import log, timing and memory, telemetry and server records |
| [archive-manifest.json](archive-manifest.json) | Archive size, SHA-256 and collection time |
| [build.json](build.json) | Official release version, release archive, and archive and binary SHA-256 |
| [ti3-validation.json](ti3-validation.json) | Validation of all three source triples for each of 1,000 distinct TI3-40 solutions |
| [answer-comparison.json](answer-comparison.json) | First measured response of each of the 850 queries compared with the confirmation pass's: all byte-for-byte identical |
| [solution-validation.json](solution-validation.json) | Subject-bound validation of every triple of every solution for 14 queries (11 `xsd:decimal` literal joins, 3 at the `LIMIT 1000` cap): all valid |
| [import-reconciliation.json](import-reconciliation.json) | COUNT, index count, duplicate input records and total input records |
| [chunks-verified.json](chunks-verified.json) | Input shard count and shard archive checksum |
| [ledger-size.txt](ledger-size.txt) | Ledger size recorded after import |

The answer comparison is a consistency check between the two passes, not a
correctness proof or an independent reference engine; the confirmation pass's
responses are not part of this archive. The publication verifier checks that the
three measured responses of every query are identical, independently rechecks the
TI3-40 source triples from the archived diagnostic responses, and checks that each of
the 14 validated JSON solution sets equals that query's timed TSV response. The
TI3-40 lookup responses were captured on November 14, 2026, from an earlier import
of the same verified shards; the solution-validation lookups ran on December 2, 2026,
against the same ledger, and only their summary is archived. Validation uses JSON
results; the timed suite uses TSV serialization.

From the repository root, verify the archive and published results without extraction:

```bash
python3 benchmarks/wgpb/reports/wikidata-all/verify_results.py
```

For manual inspection, extract the archive into a new scratch directory. It contains
`results/full.tsv`, `results/full_summary.tsv`, `results/full-outputs/`,
`results/confirm-sweep.tsv`, `results/target-json/`, `results/ti3-validation/`,
`results/solution-validation/`, `import/`, `queries/` and the run helpers.
`validate-ti3.py` and `validate-solutions.py` can repeat the subject-bound lookups
against a running database:

```bash
python3 validate-ti3.py \
  --endpoint http://127.0.0.1:8090/v1/fluree/query/wikidata:main \
  --response results/target-json/TI3-40-run0.json \
  --output ti3-validation-replay
python3 validate-solutions.py \
  http://127.0.0.1:8090/v1/fluree/query/wikidata:main queries solution-validation-replay \
  S2-02 S2-03 S2-11 S2-13 S2-19 S2-24 S2-25 S2-30 S2-33 S2-50 S3-13 S3-34 S4-02 TI3-32
```

The archived run script records the original run's absolute paths. Use the portable
query commands in the [WGPB README](../../../README.md#running) for a new run.
