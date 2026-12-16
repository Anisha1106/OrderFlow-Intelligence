#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SQL_DIR="$ROOT/sql"
export PGHOST="${PGHOST:-localhost}"
export PGPORT="${PGPORT:-5432}"
export PGUSER="${PGUSER:-$(id -un)}"
export PGDATABASE="${PGDATABASE:-orderflow_intelligence}"
export PROCESSED_DIR="${PROCESSED_DIR:-$ROOT/data/processed}"

psql -X -v ON_ERROR_STOP=1 -d postgres -v database_name="$PGDATABASE" -f "$SQL_DIR/01_create_database.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/02_create_schemas.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/03_create_staging.sql"
"$SQL_DIR/04_load_staging.sh"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/05_create_dimensions.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/06_create_fact.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/07_load_dimensions.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/08_load_fact.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/09_data_quality_checks.sql"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -f "$SQL_DIR/10_findings_queries.sql"
