#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
lock_project
python3 - <<'PY'
from pathlib import Path
from secrets import token_hex

path = Path(".env")
try:
    with open(path, "x", opener=lambda name, flags: __import__("os").open(name, flags, 0o600)) as file:
        for key in ("POSTGRES_PASSWORD", "ODOO_DB_PASSWORD", "ODOO_ADMIN_PASSWORD"):
            file.write(f"{key}={token_hex(32)}\n")
except FileExistsError:
    pass
PY
docker info --format '{{.ServerVersion}}'
docker compose config --quiet
docker compose up -d --wait db
./scripts/install_modules.py
docker compose up -d --wait odoo
curl --fail --silent --show-error -o /dev/null http://localhost:8069/web/login
docker compose exec -T db sh -ec 'PGPASSWORD="$PASSWORD" psql -h 127.0.0.1 -U odoo -d nova_mobilya -Atqc "SELECT current_database()"'
docker compose logs --no-color --tail=150 > logs/services.log
