#!/usr/bin/env bash
source "$(dirname "$0")/../scripts/common.sh"
lock_project
mkdir -p logs
{
    docker info --format '{{.ServerVersion}}' >/dev/null
    docker compose ps --format json | python3 -c '
import json, sys
raw = sys.stdin.read().strip()
rows = json.loads(raw) if raw.startswith("[") else list(map(json.loads, raw.splitlines()))
assert {r["Service"] for r in rows if r.get("Health") == "healthy"} >= {"db", "odoo"}
print("PASS | Odoo ve PostgreSQL healthy")
'
    curl -fsS -o /dev/null http://127.0.0.1:8069/web/login
    echo "PASS | Odoo HTTP"
    result=$(docker compose exec -T db sh -ec 'PGPASSWORD="$PASSWORD" psql -h 127.0.0.1 -U odoo -d nova_mobilya -Atqc "SELECT current_database()"')
    [[ "$result" == nova_mobilya ]]
    echo "PASS | PostgreSQL bağlantısı"
    privileges=$(docker compose exec -T db sh -ec 'PGPASSWORD="$PASSWORD" psql -h 127.0.0.1 -U odoo -d nova_mobilya -Atqc "SELECT NOT rolsuper AND NOT rolcreaterole AND NOT rolcreatedb FROM pg_roles WHERE rolname = current_user"')
    [[ "$privileges" == t ]]
    echo "PASS | Odoo DB rolü küme yöneticisi değil"
    python3 tests/test_person1_static.py
    [[ "$(stat -c %a .env)" == 600 && "$(stat -c %a .nova-users.json)" == 600 ]]
    echo "PASS | Yerel gizli dosyalar 0600"
    printf '%s\n' 'exec(compile(open("/opt/nova/verify_system.py", encoding="utf-8").read(), "/opt/nova/verify_system.py", "exec"), globals())' | odoo_shell
} 2>&1 | tee logs/person1-acceptance.log
