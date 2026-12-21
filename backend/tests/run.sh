#!/usr/bin/env bash
# Runs migrations + seed + rls_test.sql against a scratch Postgres DB. Needs a running local postgres and a superuser connection.
set -euo pipefail
cd "$(dirname "$0")"
PSQL="${PSQL:-psql -v ON_ERROR_STOP=1 -X -q}"
DB=mbot_test
$PSQL -d postgres -c "drop database if exists $DB" -c "create database $DB"
$PSQL -d $DB -f auth_stub.sql
for f in ../supabase/migrations/*.sql; do echo "migrate $f"; $PSQL -d $DB -f "$f"; done
node ../seed/seed_content.mjs | $PSQL -d $DB
$PSQL -d $DB -f rls_test.sql
