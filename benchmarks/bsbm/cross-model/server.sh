#!/usr/bin/env bash
#
# Database-host control for the BSBM cross-model comparison (Ubuntu 24.04, amd64).
#
#   server.sh install <engine>                 install the pinned engine (Ubuntu package or Docker image) and its tools
#   server.sh load <engine> <scale>            convert data/<scale> as needed, load it, build indexes, persist the store
#   server.sh start <engine> <scale> [label]   stop every engine, start <engine> from its loaded store with the benchmark
#                                              configuration, wait until it answers, check row counts; run before every cell
#   server.sh stop                             stop every engine
#
# Engines: postgres mysql neo4j memgraph falkordb mongodb virtuoso oxigraph. Scales: 1m 100m (generate.sh output, see
# pins.json). PostgreSQL and MySQL run as the Ubuntu 24.04 packages; Neo4j, Memgraph, FalkorDB and MongoDB as their
# official Docker images, pinned by digest, with host networking; Virtuoso and Oxigraph as their official release
# binaries, pinned by SHA-256, serving SPARQL on port 8182. The SPARQL engines load data/<scale>/rdf/dataset.nt
# (generate.sh <scale> --rdf). One engine runs at a time.
#
# Environment:
#   BSBM_XM_DATA       generated data (default: ./data next to this script)
#   BSBM_XM_HOME       stores, converted files and records (default: ~/bsbm-cross-model)
#   BSBM_CLIENT_CIDR   PostgreSQL client network for the bsbm user (default: samenet, the server's own subnets)
#   VIRTUOSO_SETTINGS  INI changes applied over ../engines/virtuoso-config.py's 64-GiB profile (default: see below)
# The published configuration assumes a 64-GiB host; see README.md for every setting.
#
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="${BSBM_XM_DATA:-$HERE/data}"
STATE="${BSBM_XM_HOME:-$HOME/bsbm-cross-model}"
REC="$STATE/records"
D="sudo docker"
ENGINES="postgres mysql neo4j memgraph falkordb mongodb virtuoso oxigraph"
BSBM="$(cd "$HERE/.." && pwd)"
is_rdf() { [[ $1 == virtuoso || $1 == oxigraph ]]; }
mkdir -p "$REC"

log() { echo "[$(date -u +%H:%M:%S)] $*" >&2; }
die() { log "ERROR: $*"; exit 1; }
pin() { python3 "$HERE/pins.py" get "$1"; }
now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
rows() { pin "scales.$1.rows.$2"; }
check_engine() { [[ " $ENGINES " == *" $1 "* ]] || die "unknown engine '$1' (one of: $ENGINES)"; }
check_scale() {  # check_scale <scale> <engine>
  pin "scales.$1.pc" >/dev/null 2>&1 || die "unknown scale '$1'"
  if is_rdf "$2"; then [[ -f "$DATA/$1/rdf/dataset.nt" ]] || die "no N-Triples for $1: run generate.sh $1 --rdf"
  else [[ -f "$DATA/$1/dataset/10Review.sql" ]] || die "no data for $1: run generate.sh $1"; fi
}
wait_for() {  # wait_for <seconds> <command...>
  local n=$1; shift
  for ((i = 0; i < n; i++)); do "$@" >/dev/null 2>&1 && return 0; sleep 1; done
  return 1
}

# ---------------------------------------------------------------------------------------------------- conversions
csv_dir() { echo "$STATE/csv-$1"; }
ensure_csv() {  # property-graph CSVs (neo4j-admin headers) shared by Neo4j, Memgraph and FalkorDB
  local out; out=$(csv_dir "$1")
  if [[ ! -f $out/counts.json ]]; then
    log "converting the $1 dump to property-graph CSVs"
    rm -rf "$out"; python3 "$HERE/cypher/convert_sql_dump.py" "$DATA/$1/dataset" "$out" > "$STATE/convert-csv-$1.log"
  fi
  python3 "$HERE/pins.py" check-counts "$1" "$out/counts.json" >&2
}
json_dir() { echo "$STATE/json-$1"; }
ensure_json() {  # MongoDB collections, one JSON document per line
  local out; out=$(json_dir "$1")
  if [[ ! -f $out/counts.json ]]; then
    log "converting the $1 dump to MongoDB documents"
    rm -rf "$out"; python3 "$HERE/mongodb/convert_mongo.py" "$DATA/$1/dataset" "$out" > "$STATE/convert-json-$1.log"
  fi
  python3 "$HERE/pins.py" check-counts "$1" "$out/counts.json" >&2
}

# ---------------------------------------------------------------------------------------------------- install
apt_install() { sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$@" >/dev/null; }
install_common() {
  sudo apt-get update -qq
  apt_install python3 python3-venv curl jq sysstat
}
install_docker() {
  command -v docker >/dev/null || apt_install docker.io
  sudo systemctl enable --now docker >/dev/null 2>&1
  local img; img=$(pin "images.$1")
  log "pulling $img ($(pin "image_tags.$1"))"; $D pull -q "$img" >/dev/null
}
cmd_install() {
  local e=$1; install_common
  case $e in
    postgres)
      apt_install postgresql
      local conf; conf=$(ls -d /etc/postgresql/*/main | head -1)
      sudo cp "$HERE/sql/postgres.conf" "$conf/conf.d/zz-bsbm.conf"
      local cidr=${BSBM_CLIENT_CIDR:-samenet}
      sudo grep -q '^host benchmark bsbm' "$conf/pg_hba.conf" || printf 'host benchmark bsbm %s scram-sha-256\nhost benchmark bsbm samehost scram-sha-256\n' "$cidr" | sudo tee -a "$conf/pg_hba.conf" >/dev/null
      sudo systemctl restart postgresql
      sudo -u postgres psql -At -c 'SELECT version()' ;;
    mysql)
      apt_install mysql-server
      sudo cp "$HERE/sql/mysql.cnf" /etc/mysql/mysql.conf.d/zz-bsbm.cnf
      sudo systemctl restart mysql
      mysqld --version ;;
    neo4j|memgraph|mongodb) install_docker "$e" ;;
    virtuoso)  # the administration client only; load fetches and verifies the server release (../engines/setup-virtuoso.sh)
      apt_install "$(pin rdf_releases.virtuoso.admin_client_apt)" ;;
    oxigraph)
      mkdir -p "$STATE/bin"
      curl -fsSL --retry 3 -o "$STATE/bin/oxigraph.download" "$(pin rdf_releases.oxigraph.url)"
      echo "$(pin rdf_releases.oxigraph.sha256)  $STATE/bin/oxigraph.download" | sha256sum -c - >&2
      chmod +x "$STATE/bin/oxigraph.download"; mv "$STATE/bin/oxigraph.download" "$STATE/bin/oxigraph"
      "$STATE/bin/oxigraph" --version ;;
    falkordb)
      install_docker falkordb
      [[ -x $STATE/venv/bin/falkordb-bulk-insert ]] || { python3 -m venv "$STATE/venv"; "$STATE/venv/bin/pip" install -q "falkordb-bulk-loader==$(pin falkordb_bulk_loader)"; }
      "$STATE/venv/bin/pip" show falkordb-bulk-loader | head -2 ;;
  esac
  echo "{\"engine\":\"$e\",\"installed_at\":\"$(now)\"}" > "$REC/install-$e.json"
}

# ---------------------------------------------------------------------------------------------------- run commands
NEO4J_HEAP=${NEO4J_HEAP:-16G}; NEO4J_PAGECACHE=${NEO4J_PAGECACHE:-24G}
MONGO_CACHE_GB=${MONGO_CACHE_GB:-24}; MONGO_MEMORY=${MONGO_MEMORY:-56g}
run_neo4j() {  # Neo4j 5.26 Community: heap 16G (initial = max), page cache 24G, Bolt 7687, no auth
  $D run -d --name bsbm-neo4j --network host -v "$STATE/neo4j-$1/data:/data" --env NEO4J_AUTH=none \
    --env NEO4J_server_memory_heap_initial__size="$NEO4J_HEAP" --env NEO4J_server_memory_heap_max__size="$NEO4J_HEAP" \
    --env NEO4J_server_memory_pagecache_size="$NEO4J_PAGECACHE" "$(pin images.neo4j)" >/dev/null
}
run_memgraph() {  # Memgraph 3.11.0: default settings, snapshot recovered on start, Bolt 7687
  $D run -d --name bsbm-memgraph --network host -v "bsbm-memgraph-$1:/var/lib/memgraph" "${@:2}" "$(pin images.memgraph)" \
    --telemetry-enabled=False --data-recovery-on-startup=true >/dev/null
}
run_falkordb() {  # FalkorDB 6.0.4: RESP 6379; the image's default 10,000-row result cap and 1-s query timeout lifted
  $D run -d --name bsbm-falkordb --network host -v "bsbm-falkordb-$1:/var/lib/falkordb/data" \
    -e FALKORDB_ARGS="RESULTSET_SIZE -1 TIMEOUT 0" "$(pin images.falkordb)" >/dev/null
}
mongo_host_settings() {  # MongoDB 8.0 production notes (reset on reboot): THP for tcmalloc's per-CPU caches
  echo always | sudo tee /sys/kernel/mm/transparent_hugepage/enabled >/dev/null
  echo defer+madvise | sudo tee /sys/kernel/mm/transparent_hugepage/defrag >/dev/null
  echo 0 | sudo tee /sys/kernel/mm/transparent_hugepage/khugepaged/max_ptes_none >/dev/null
}
run_mongodb() {  # MongoDB 8.0: WiredTiger cache 24 GB, container memory limit 56 GB (see README: SERVER-109273)
  mongo_host_settings
  $D run -d --name bsbm-mongodb --network host --ulimit nofile=64000:64000 --memory="$MONGO_MEMORY" \
    -v "bsbm-mongodb-$1:/data/db" "${@:2}" "$(pin images.mongodb)" --wiredTigerCacheSizeGB "$MONGO_CACHE_GB" >/dev/null
}
# Virtuoso: ../engines/virtuoso-config.py's 64-GiB profile (5,450,000 buffers, 256 HTTP threads, cost-estimate
# rejection off), plus these changes. MaxQueryExecutionTime=0 turns off the server-side limit, which otherwise runs every
# /sparql query in anytime mode; the driver's 300-s timeout applies, as for every engine. ThreadsPerQuery=1 (profile: 4)
# was faster at one client and equal at 32 (see README.md).
VIRTUOSO_SETTINGS=${VIRTUOSO_SETTINGS:-"SPARQL.MaxQueryExecutionTime=0 Parameters.ThreadsPerQuery=1"}
virtuoso_home() { echo "$STATE/virtuoso-$1"; }
virtuoso_ctl() { VIRTUOSO_HOME=$(virtuoso_home "$1") bash "$BSBM/engines/virtuoso-control.sh" "$2" >&2; }
virtuoso_settings() {  # virtuoso_settings <scale>: apply VIRTUOSO_SETTINGS (Section.Key=Value ...) to the INI
  # shellcheck disable=SC2086
  python3 - "$(virtuoso_home "$1")/data/virtuoso.ini" $VIRTUOSO_SETTINGS <<'PY'
import configparser, sys
f = sys.argv[1]; p = configparser.ConfigParser(strict=False, interpolation=None); p.optionxform = str; p.read(f)
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1); sec, k = k.split('.', 1); p.set(sec, k, v)
with open(f, 'w') as out:
    p.write(out)
PY
}
run_virtuoso() { virtuoso_ctl "$1" start; }
run_oxigraph() {  # Oxigraph 0.5.13: read-write server, default settings, SPARQL at /query
  setsid nohup "$STATE/bin/oxigraph" serve --location "$STATE/oxigraph-$1" --bind 0.0.0.0:8182 \
    >> "$REC/oxigraph-serve.log" 2>&1 < /dev/null &
  echo $! > "$STATE/oxigraph.pid"
}
sparql_url() { [[ $1 == virtuoso ]] && echo "http://127.0.0.1:8182/sparql" || echo "http://127.0.0.1:8182/query"; }
sparql() {  # sparql <engine> <query>: JSON results
  local g=(); [[ $1 == virtuoso ]] && g=(--data-urlencode default-graph-uri=http://bsbm.org/)
  curl -fsS -m 600 -G -H 'Accept: application/sparql-results+json' --data-urlencode "query=$2" "${g[@]}" "$(sparql_url "$1")"
}
cypher_neo4j() { $D exec bsbm-neo4j cypher-shell --format plain "$1"; }
cypher_memgraph() { echo "$1;" | $D exec -i bsbm-memgraph mgconsole --output-format=csv; }
cypher_falkordb() { $D exec bsbm-falkordb redis-cli GRAPH.RO_QUERY bsbm "$1"; }
mongo_eval() { $D exec bsbm-mongodb mongosh --quiet --eval "$1"; }
ready() {
  case $1 in
    postgres) sudo -u postgres psql -At benchmark -c 'SELECT 1' ;;
    mysql) sudo mysql -N benchmark -e 'SELECT 1' ;;
    neo4j) cypher_neo4j 'RETURN 1' ;;
    memgraph) cypher_memgraph 'RETURN 1' ;;
    falkordb) local r; r=$($D exec bsbm-falkordb redis-cli GRAPH.RO_QUERY bsbm 'RETURN 1' 2>&1); [[ $r != *ERR* && $r != *LOADING* ]] ;;
    mongodb) mongo_eval 'db.runCommand({ping: 1}).ok' | grep -q 1 ;;
    virtuoso|oxigraph) sparql "$1" 'ASK {}' | grep -q boolean ;;
  esac
}
count() {  # count <engine> <table>  (product offer review person)
  local e=$1 t=$2 L; L="$(tr '[:lower:]' '[:upper:]' <<< "${t:0:1}")${t:1}"
  case $e in
    postgres) sudo -u postgres psql -At benchmark -c "SELECT count(*) FROM $t" ;;
    mysql) sudo mysql -N benchmark -e "SELECT COUNT(*) FROM \`$t\`" ;;
    neo4j) cypher_neo4j "MATCH (n:$L) RETURN count(n)" | tail -1 ;;
    memgraph) cypher_memgraph "MATCH (n:$L) RETURN count(n)" | tail -1 | tr -d '"' ;;
    falkordb) cypher_falkordb "MATCH (n:$L) RETURN count(n)" | grep -E '^[0-9]+$' | head -1 ;;
    mongodb) mongo_eval "db.getSiblingDB('bsbm').${t}s.estimatedDocumentCount()" | tail -1 ;;
    virtuoso|oxigraph) sparql "$e" "SELECT (COUNT(*) AS ?n) WHERE { ?x a <$(pin "rdf_classes.$t")> }" | jq -r '.results.bindings[0].n.value' ;;
  esac
}
version() {
  case $1 in
    postgres) sudo -u postgres psql -At -c 'SELECT version()' ;;
    mysql) mysqld --version ;;
    neo4j) cypher_neo4j 'CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0], edition' | tail -1 ;;
    memgraph) cypher_memgraph 'SHOW VERSION' | tail -1 ;;
    falkordb) $D exec bsbm-falkordb redis-cli MODULE LIST | tr '\n' ' ' ;;
    mongodb) mongo_eval 'db.version()' ;;
    virtuoso) pin rdf_releases.virtuoso.version ;;
    oxigraph) "$STATE/bin/oxigraph" --version ;;
  esac | tr -d '"\r' | head -c 300
}
image() {  # what was run: image digest, Ubuntu package or release binary
  case $1 in postgres|mysql) echo "Ubuntu package" ;; virtuoso|oxigraph) pin "rdf_releases.$1.url" ;; *) pin "images.$1" ;; esac
}
check_counts() {  # check_counts <engine> <scale>: the four entity tables every query touches
  local e=$1 s=$2 t got want bad=0 out=""
  for t in product offer review person; do
    got=$(count "$e" "$t" | tr -d '[:space:]"'); want=$(rows "$s" "$t")
    out+="\"$t\":${got:-null},"; [[ $got == "$want" ]] || { log "$e $t count $got, expected $want"; bad=1; }
  done
  echo "{${out%,}}"; return $bad
}

# ---------------------------------------------------------------------------------------------------- stop / start
memuse() { $D stats --no-stream --format '{{.MemUsage}}' "$1" 2>/dev/null || true; }
cmd_stop() {
  local c
  for c in bsbm-neo4j bsbm-memgraph bsbm-falkordb bsbm-mongodb; do
    if command -v docker >/dev/null && [[ -n $($D ps -aq -f "name=^$c\$") ]]; then
      $D stop -t 600 "$c" >/dev/null 2>&1 || true; $D rm -f "$c" >/dev/null 2>&1 || true
    fi
  done
  for c in postgresql mysql; do systemctl list-unit-files "$c.service" >/dev/null 2>&1 && sudo systemctl stop "$c" 2>/dev/null || true; done
  local h; for h in "$STATE"/virtuoso-*/; do [[ -f $h/server.pid ]] && VIRTUOSO_HOME=${h%/} bash "$BSBM/engines/virtuoso-control.sh" stop >&2; done
  if [[ -f $STATE/oxigraph.pid ]]; then
    local pid; pid=$(cat "$STATE/oxigraph.pid")
    if kill -0 "$pid" 2>/dev/null; then kill "$pid"; for _ in $(seq 120); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done; fi
    kill -0 "$pid" 2>/dev/null && die "oxigraph did not stop"; rm -f "$STATE/oxigraph.pid"
  fi
  sync
}
cmd_start() {
  local e=$1 s=$2 label=${3:-} prev="" t0
  check_engine "$e"; check_scale "$s" "$e"
  [[ -f $STATE/loaded-$e-$s ]] || die "$e has no loaded $s store: run server.sh load $e $s"
  [[ $e == postgres || $e == mysql ]] && [[ $(cat "$STATE/loaded-$e") != "$s" ]] && die "$e holds the $(cat "$STATE/loaded-$e") store; reload for $s"
  command -v docker >/dev/null && [[ -n $($D ps -q -f "name=^bsbm-$e\$") ]] && prev=$(memuse "bsbm-$e")
  cmd_stop; t0=$SECONDS
  case $e in
    postgres) sudo systemctl start postgresql ;;
    mysql) sudo systemctl start mysql ;;
    *) "run_$e" "$s" ;;
  esac
  wait_for 3600 ready "$e" || die "$e did not become ready"
  local counts; counts=$(check_counts "$e" "$s") || die "$e row counts do not match pins.json: $counts"
  local rec; rec=$(jq -nc --arg label "$label" --arg engine "$e" --arg scale "$s" --arg version "$(version "$e")" \
    --arg image "$(image "$e")" --argjson counts "$counts" \
    --arg previous_mem "$prev" --arg kernel "$(uname -r)" --argjson start_seconds $((SECONDS - t0)) --arg at "$(now)" \
    '{label: $label, engine: $engine, scale: $scale, version: $version, image: $image, counts: $counts,
      start_seconds: $start_seconds, previous_mem: $previous_mem, kernel: $kernel, at: $at}')
  if [[ $e == mongodb ]]; then
    rec=$(jq -c --arg m "$($D exec bsbm-mongodb cat /sys/fs/cgroup/memory.max)" '. + {cgroup_memory_max: $m}' <<< "$rec")
  fi
  echo "$rec" | tee -a "$REC/starts.jsonl"
}

# ---------------------------------------------------------------------------------------------------- load
record_load() {  # record_load <engine> <scale> <json fields>
  echo "{\"engine\":\"$1\",\"scale\":\"$2\",$3,\"at\":\"$(now)\"}" | tee "$REC/load-$1-$2.json"
  touch "$STATE/loaded-$1-$2"
}
load_postgres() {
  local s=$1 t t0=$SECONDS
  sudo systemctl start postgresql; wait_for 120 sudo -u postgres psql -At -c 'SELECT 1' || die "postgresql not ready"
  sudo -u postgres psql -q -v ON_ERROR_STOP=1 <<'SQL'
DROP DATABASE IF EXISTS benchmark;
DROP USER IF EXISTS bsbm;
CREATE USER bsbm PASSWORD 'bsbm';
CREATE DATABASE benchmark TEMPLATE template0 ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C';
SQL
  sudo -u postgres psql -q -v ON_ERROR_STOP=1 benchmark < "$HERE/sql/postgres-schema.sql"
  for t in productfeature producttype producer product producttypeproduct productfeatureproduct vendor offer person review; do
    log "postgres: COPY $t"
    python3 "$HERE/sql/dump_to_copy.py" "$DATA/$s/dataset" "$t" | sudo -u postgres psql -q -v ON_ERROR_STOP=1 benchmark -c "COPY $t FROM STDIN"
  done
  local t1=$SECONDS; log "postgres: indexes"
  sudo -u postgres psql -q -v ON_ERROR_STOP=1 benchmark < "$HERE/sql/postgres-indexes.sql"
  sudo -u postgres vacuumdb -q --analyze --jobs 8 benchmark
  local t2=$SECONDS
  for t in $(python3 -c "import json,sys; print(' '.join(json.load(open('$HERE/pins.json'))['scales']['$s']['rows']))"); do
    [[ $(count postgres "$t") == $(rows "$s" "$t") ]] || die "postgres $t row count differs from pins.json"
  done
  echo "$s" > "$STATE/loaded-postgres"; rm -f "$STATE"/loaded-postgres-*
  record_load postgres "$s" "\"load_s\":$((t1 - t0)),\"index_analyze_s\":$((t2 - t1)),\"database_bytes\":$(sudo -u postgres psql -At -c "SELECT pg_database_size('benchmark')"),\"version\":\"$(version postgres)\""
}
load_mysql() {
  local s=$1 f t t0=$SECONDS
  sudo systemctl start mysql; wait_for 120 sudo mysql -N -e 'SELECT 1' || die "mysql not ready"
  sudo mysql -e "DROP DATABASE IF EXISTS benchmark; CREATE DATABASE benchmark; CREATE USER IF NOT EXISTS 'bsbm'@'%' IDENTIFIED BY 'bsbm'; GRANT SELECT ON benchmark.* TO 'bsbm'@'%';"
  for f in $(ls "$DATA/$s/dataset/"*.sql | sort); do log "mysql: $(basename "$f")"; sudo mysql benchmark < "$f"; done
  local t1=$SECONDS; log "mysql: indexes"
  sudo mysql benchmark < "$HERE/sql/mysql-indexes.sql"
  for t in $(sudo mysql benchmark -N -e 'SHOW TABLES'); do sudo mysql benchmark -N -e "ANALYZE TABLE \`$t\`" >/dev/null; done
  local t2=$SECONDS
  for t in $(sudo mysql benchmark -N -e 'SHOW TABLES'); do
    [[ $(count mysql "$t") == $(rows "$s" "$t") ]] || die "mysql $t row count differs from pins.json"
  done
  echo "$s" > "$STATE/loaded-mysql"; rm -f "$STATE"/loaded-mysql-*
  record_load mysql "$s" "\"load_s\":$((t1 - t0)),\"index_analyze_s\":$((t2 - t1)),\"datadir_bytes\":$(sudo du -sb /var/lib/mysql | cut -f1),\"version\":\"$(version mysql)\""
}
graph_import_args() {
  local csv=$1 f n; IMPORT_ARGS=()
  for f in "$csv"/node_*.csv; do n=$(basename "$f" .csv); IMPORT_ARGS+=("--nodes=${n#node_}=/import/$(basename "$f")"); done
  for f in "$csv"/rel_*.csv; do n=$(basename "$f" .csv); IMPORT_ARGS+=("--relationships=${n#rel_}=/import/$(basename "$f")"); done
}
load_neo4j() {  # neo4j-admin full import with integer ids, then the nr uniqueness constraints
  local s=$1 csv; ensure_csv "$s"; csv=$(csv_dir "$s"); cmd_stop
  sudo rm -rf "$STATE/neo4j-$s"; mkdir -p "$STATE/neo4j-$s/data"
  graph_import_args "$csv"; log "neo4j: import"; local t0=$SECONDS
  $D run --rm -v "$csv:/import:ro" -v "$STATE/neo4j-$s/data:/data" "$(pin images.neo4j)" \
    neo4j-admin database import full --id-type=integer "${IMPORT_ARGS[@]}" --overwrite-destination neo4j > "$STATE/neo4j-import-$s.log" 2>&1 \
    || { tail -20 "$STATE/neo4j-import-$s.log"; die "neo4j import failed"; }
  local t1=$SECONDS; run_neo4j "$s"; wait_for 1200 ready neo4j || die "neo4j not ready"
  log "neo4j: constraints"; $D exec -i bsbm-neo4j cypher-shell < "$HERE/cypher/schema-neo4j.cypher"
  local t2=$SECONDS; cmd_stop
  record_load neo4j "$s" "\"import_s\":$((t1 - t0)),\"index_s\":$((t2 - t1)),\"store_bytes\":$(sudo du -sb "$STATE/neo4j-$s/data" | cut -f1)"
}
load_memgraph() {  # LOAD CSV in IN_MEMORY_ANALYTICAL mode, back to IN_MEMORY_TRANSACTIONAL, snapshot
  local s=$1 csv; ensure_csv "$s"; csv=$(csv_dir "$s"); cmd_stop
  $D volume rm -f "bsbm-memgraph-$s" >/dev/null 2>&1 || true
  run_memgraph "$s" -v "$csv:/import:ro"; wait_for 300 ready memgraph || die "memgraph not ready"
  python3 "$HERE/cypher/load_memgraph.py" "$csv" /import > "$STATE/memgraph-load-$s.cypher"
  log "memgraph: LOAD CSV"; local t0=$SECONDS
  $D exec -i bsbm-memgraph mgconsole < "$STATE/memgraph-load-$s.cypher" > "$STATE/memgraph-load-$s.log" 2>&1 \
    || { tail -20 "$STATE/memgraph-load-$s.log"; die "memgraph load failed"; }
  local t1=$SECONDS; cypher_memgraph 'CREATE SNAPSHOT' >/dev/null; local t2=$SECONDS
  local mem; mem=$(cypher_memgraph 'SHOW STORAGE INFO' | grep -i '"memory_res"' | tr -d '"' | cut -d, -f2)
  cmd_stop
  record_load memgraph "$s" "\"load_s\":$((t1 - t0)),\"snapshot_s\":$((t2 - t1)),\"memory_res\":\"$mem\""
}
load_falkordb() {  # falkordb-bulk-insert (schema enforced, integer ids), nr indexes, SAVE
  local s=$1 csv l fargs; ensure_csv "$s"; csv=$(csv_dir "$s"); cmd_stop
  $D volume rm -f "bsbm-falkordb-$s" >/dev/null 2>&1 || true
  run_falkordb "$s"; wait_for 120 bash -c "sudo docker exec bsbm-falkordb redis-cli ping | grep -q PONG" || die "falkordb not ready"
  rm -rf "$STATE/csv-falkordb-$s"; fargs=$(python3 "$HERE/cypher/falkordb_csv.py" "$csv" "$STATE/csv-falkordb-$s")
  log "falkordb: bulk insert"; local t0=$SECONDS
  # shellcheck disable=SC2086
  "$STATE/venv/bin/falkordb-bulk-insert" bsbm --enforce-schema --id-type INTEGER $fargs > "$STATE/falkordb-load-$s.log" 2>&1 \
    || { tail -20 "$STATE/falkordb-load-$s.log"; die "falkordb load failed"; }
  local t1=$SECONDS; log "falkordb: indexes"
  for l in Offer Person Producer Product ProductFeature ProductType Review Vendor; do
    $D exec bsbm-falkordb redis-cli GRAPH.QUERY bsbm "CREATE INDEX FOR (n:$l) ON (n.nr)" >/dev/null
  done
  for l in Offer Person Producer Product ProductFeature ProductType Review Vendor; do  # until the planner uses each index
    wait_for 3600 bash -c "sudo docker exec bsbm-falkordb redis-cli GRAPH.EXPLAIN bsbm 'MATCH (n:$l {nr: 1}) RETURN n' | grep -q 'Index Scan'" \
      || die "falkordb index on $l not used"
  done
  local t2=$SECONDS; $D exec bsbm-falkordb redis-cli SAVE >/dev/null; local t3=$SECONDS
  local mem; mem=$($D exec bsbm-falkordb redis-cli INFO memory | grep used_memory_human | tr -d '\r' | cut -d: -f2)
  rm -rf "$STATE/csv-falkordb-$s"; cmd_stop
  record_load falkordb "$s" "\"load_s\":$((t1 - t0)),\"index_s\":$((t2 - t1)),\"save_s\":$((t3 - t2)),\"used_memory\":\"$mem\""
}
load_mongodb() {  # mongoimport (8 workers per collection), the indexes in mongodb/indexes.js
  local s=$1 j f c; ensure_json "$s"; j=$(json_dir "$s"); cmd_stop
  $D volume rm -f "bsbm-mongodb-$s" >/dev/null 2>&1 || true
  run_mongodb "$s" -v "$j:/import:ro"; wait_for 120 ready mongodb || die "mongodb not ready"
  log "mongodb: import"; local t0=$SECONDS
  for f in "$j"/*.json; do
    c=$(basename "$f" .json); [[ $c == counts ]] && continue
    $D exec bsbm-mongodb mongoimport --quiet --db bsbm --collection "$c" --file "/import/$c.json" --numInsertionWorkers 8
  done
  local t1=$SECONDS; log "mongodb: indexes"; $D exec -i bsbm-mongodb mongosh --quiet < "$HERE/mongodb/indexes.js" > "$STATE/mongodb-indexes-$s.log"
  local t2=$SECONDS
  local stats; stats=$(mongo_eval 'const s=db.getSiblingDB("bsbm").stats(); print(JSON.stringify({dataSize:s.dataSize, storageSize:s.storageSize, indexSize:s.indexSize}))')
  cmd_stop
  record_load mongodb "$s" "\"import_s\":$((t1 - t0)),\"index_s\":$((t2 - t1)),\"stats\":$stats"
}
load_virtuoso() {  # fresh database from the pinned release, the settings above, then ../engines/load-virtuoso.sh
  local s=$1 h; h=$(virtuoso_home "$s"); cmd_stop
  sudo rm -rf "$h"
  VIRTUOSO_HOME=$h bash "$BSBM/engines/setup-virtuoso.sh" "$DATA/$s/rdf" > "$STATE/virtuoso-setup-$s.log" 2>&1 \
    || { tail -20 "$STATE/virtuoso-setup-$s.log"; die "virtuoso setup failed"; }
  virtuoso_ctl "$s" stop; virtuoso_settings "$s"; virtuoso_ctl "$s" start
  rm -rf "$DATA/$s/rdf/virtuoso-chunks"  # left by an interrupted load
  log "virtuoso: bulk load"; local t0=$SECONDS
  VIRTUOSO_HOME=$h BSBM_DATA="$DATA/$s/rdf" BSBM_GRAPH=http://bsbm.org/ \
    BSBM_DATASET_SHA256=$(pin "scales.$s.ntriples.sha256") BSBM_DATASET_TRIPLES=$(pin "scales.$s.ntriples.triples") \
    bash "$BSBM/engines/load-virtuoso.sh" "$s" > "$STATE/virtuoso-load-$s.log" 2>&1 \
    || { tail -20 "$STATE/virtuoso-load-$s.log"; die "virtuoso load failed"; }
  local t1=$SECONDS; rm -rf "$DATA/$s/rdf/virtuoso-chunks"; cmd_stop
  cp "$h/data/virtuoso.ini" "$REC/virtuoso-$s.ini"
  record_load virtuoso "$s" "\"load_s\":$((t1 - t0)),\"database_bytes\":$(stat -c %s "$h/data/virtuoso.db"),\"settings\":\"$VIRTUOSO_SETTINGS\""
}
load_oxigraph() {  # oxigraph load of 16 line-split parts in parallel into a fresh store
  local s=$1 db="$STATE/oxigraph-$s" parts="$STATE/oxigraph-parts"; cmd_stop
  rm -rf "$db" "$parts"; mkdir -p "$parts"
  split -n l/16 -d --additional-suffix=.nt "$DATA/$s/rdf/dataset.nt" "$parts/part_"
  log "oxigraph: bulk load"; local t0=$SECONDS
  "$STATE/bin/oxigraph" load --location "$db" --file "$parts"/*.nt > "$STATE/oxigraph-load-$s.log" 2>&1 \
    || { tail -20 "$STATE/oxigraph-load-$s.log"; die "oxigraph load failed"; }
  local t1=$SECONDS; rm -rf "$parts"
  run_oxigraph "$s"; wait_for 600 ready oxigraph || die "oxigraph not ready"
  local n; n=$(sparql oxigraph 'SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }' | jq -r '.results.bindings[0].n.value')
  [[ $n == $(pin "scales.$s.ntriples.triples") ]] || die "oxigraph holds $n triples, expected $(pin "scales.$s.ntriples.triples")"
  cmd_stop
  record_load oxigraph "$s" "\"load_s\":$((t1 - t0)),\"triples\":$n,\"store_bytes\":$(du -sb "$db" | cut -f1)"
}
cmd_load() {
  local e=$1 s=$2; check_engine "$e"; check_scale "$s" "$e"
  if is_rdf "$e"; then python3 "$HERE/pins.py" check-nt "$s" "$DATA/$s/rdf/dataset.nt" >&2
  else python3 "$HERE/pins.py" check-data "$s" "$DATA/$s" >&2; fi
  "load_$e" "$s"
}

# ---------------------------------------------------------------------------------------------------- main
cmd=${1:-}; shift || true
case $cmd in
  install) [[ $# == 1 ]] || die "usage: server.sh install <engine>"; check_engine "$1"; cmd_install "$1" ;;
  load) [[ $# == 2 ]] || die "usage: server.sh load <engine> <scale>"; cmd_load "$1" "$2" ;;
  start) [[ $# -ge 2 ]] || die "usage: server.sh start <engine> <scale> [label]"; cmd_start "$@" ;;
  stop) cmd_stop ;;
  *) sed -n '3,20p' "$0"; exit 2 ;;
esac
