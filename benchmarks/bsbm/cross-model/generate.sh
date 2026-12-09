#!/usr/bin/env bash
#
# Generate BSBM's relational dump for one scale with the pinned toolkit, on both the database host and the
# load generator. The dump (`-s sql`, one MySQL file per table) is what every SQL, Cypher and MongoDB engine in this
# comparison loads, converted where the engine needs another format. The generator also writes the test driver's
# parameter files (*.dat). They are byte-identical to the ones the RDF (`-s nt`) run writes for the same scale, so
# with the same seed every engine gets the same query instances.
#
# With --rdf, also generate the same scale as N-Triples (`-s nt`) for the SPARQL engines (Virtuoso, Oxigraph) into
# data/<scale>/rdf/dataset.nt, and check that its parameter files match too. At 100M this is the file Fluree's published
# cells loaded (same SHA-256).
#
# Usage:  generate.sh <1m|100m> [--rdf] [--force]
# Result: data/<scale>/dataset/01ProductFeature.sql ... 10Review.sql, data/<scale>/*.dat
#         (--rdf) data/<scale>/rdf/dataset.nt and data/<scale>/rdf/*.dat
#
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BSBM="$(cd "$HERE/.." && pwd)"
scale=${1:?usage: generate.sh <1m|100m> [--rdf] [--force]}
shift; force=""; rdf=""
for arg in "$@"; do
  case $arg in --force) force=--force ;; --rdf) rdf=1 ;; *) echo "unknown option: $arg" >&2; exit 2 ;; esac
done
pc=$(python3 "$HERE/pins.py" get "scales.$scale.pc")
out="${BSBM_XM_DATA:-$HERE/data}/$scale"

bash "$BSBM/setup-bsbmtools.sh"
if [[ -f "$out/dataset/10Review.sql" && "$force" != --force ]]; then
  echo "Already generated: $out (use --force to regenerate)."
else
  rm -rf "$out"; mkdir -p "$out"
  echo "Generating BSBM pc=$pc as SQL into $out ..."
  # Same flags as the RDF datasets (-fc, no update dataset), serialised as SQL. The toolkit must run from its root.
  ( cd "$BSBM/bsbmtools-0.2" && ./generate -fc -pc "$pc" -s sql -dir "$out" -fn "$out/dataset" ) > "$out.generate.log" 2>&1 \
    || { tail -20 "$out.generate.log"; exit 1; }
  mv "$out.generate.log" "$out/generate.log"
fi
python3 "$HERE/pins.py" check-data "$scale" "$out"
if [[ -n $rdf ]]; then
  nt="$out/rdf"
  if [[ -f $nt/dataset.nt && "$force" != --force ]]; then
    echo "Already generated: $nt/dataset.nt (use --force to regenerate)."
  else
    rm -rf "$nt"; mkdir -p "$nt"
    echo "Generating BSBM pc=$pc as N-Triples into $nt ..."
    ( cd "$BSBM/bsbmtools-0.2" && ./generate -fc -pc "$pc" -s nt -dir "$nt" -fn "$nt/dataset" ) > "$out/rdf.generate.log" 2>&1 \
      || { tail -20 "$out/rdf.generate.log"; exit 1; }
    mv "$out/rdf.generate.log" "$nt/generate.log"
  fi
  python3 "$HERE/pins.py" check-data "$scale" "$nt"
  python3 "$HERE/pins.py" check-nt "$scale" "$nt/dataset.nt"
fi
du -sh "$out"
