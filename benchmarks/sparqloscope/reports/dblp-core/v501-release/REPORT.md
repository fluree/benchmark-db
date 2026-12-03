# Reproduce DBLP-core with Fluree v5.0.1

**105/105 queries · 11.7 ms geometric mean · 19.2 ms median query latency.**
[Engine comparison](../REPORT.md) · [Measured requests](../engines/fluree.tsv) ·
[Per-query medians](../engines/fluree_summary.tsv)

Measured on December 3, 2026 with the official Fluree v5.0.1 release binary for
x86_64 Linux (`fluree --version` reports `fluree 5.0.1`). The script below installs
the same release binary with the release installer and checks its SHA-256.

| Setting | Value |
|---|---|
| Host | AWS m7a.4xlarge, 16 cores / 64 GB, Ubuntu 24.04 |
| Disk | 350 GB gp3, 6,000 IOPS / 500 MB/s |
| Dataset | DBLP DROPS 2026-06-01, 561,477,456 distinct triples |
| Import | Native import (`fluree create --from`), automatic memory/parallelism settings, Sync durability |
| Query protocol | Local HTTP, TSV responses, no result cache |
| Timing | One warmup + median of three requests per query; 180 s timeout |
| Triple count check | `COUNT(*)` = 561,477,456 |

The measured ledger was imported on the same host immediately before the query run
(833 s wall time, 24,655,741,014-byte ledger storage directory). The script likewise
imports a fresh ledger with v5.0.1.

On a dedicated host with at least 180 GB free disk space:

```bash
sudo apt-get update
sudo apt-get install -y curl pigz python3 coreutils xz-utils
bash benchmarks/sparqloscope/reproduce-dblp-fluree.sh /path/to/new-run
```

The script pins and verifies the installer, binary and dataset, imports a fresh
ledger, checks its triple count, then runs the committed 105-query harness. It
stops the server on exit and saves results under `/path/to/new-run/results/`.
Shut down any cloud instance you provision after collecting the results.

To regenerate this report and chart from the committed measurements:

```bash
python3 common/generate_report.py benchmarks/sparqloscope/reports/dblp-core
python3 -c 'from common.make_charts import make_dblp_chart; make_dblp_chart()'
```

[Binary manifest](binary-manifest.json) · [Harness SHA-256 hashes](harness-sha256.json) ·
[Dataset source and checksum](../../../datasets/dblp-core/DATASET.md)
