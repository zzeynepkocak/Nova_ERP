#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/common.sh"

[[ -f .env ]] || { echo "Mevcut .env bulunamadı; yeni veritabanı oluşturmayın." >&2; exit 1; }
[[ -f .nova-users.json && ! -L .nova-users.json ]] || { echo "Mevcut 10 kullanıcı için güvenli parola kasası bulunamadı." >&2; exit 1; }
[[ "$(stat -c '%a' .nova-users.json)" == 600 ]] || { echo ".nova-users.json 0600 izinli olmalıdır." >&2; exit 1; }
docker compose ps --format json | python3 -c '
import json, sys
raw=sys.stdin.read().strip()
rows=json.loads(raw) if raw.startswith("[") else list(map(json.loads, raw.splitlines()))
assert {r["Service"] for r in rows if r.get("Health") == "healthy"} >= {"db", "odoo"}
'

# Establish the current password baseline before the additive UI/security install.
python3 tests/live_role_ui.py --auth-only

# Protect the existing database and filestore before installing the additive module.
./scripts/backup.sh
lock_project
mkdir -p logs
module_flag=$(printf '%s\n' 'print("-u" if env["ir.module.module"].sudo().search_count([("name", "=", "nova_role_dashboard"), ("state", "=", "installed")]) else "-i")' | docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya --no-http --max-cron-threads=0 2>/dev/null | tail -n 1)
[[ $module_flag == -i || $module_flag == -u ]]
stopped=0
resume() {
    status=$?
    if (( stopped )); then
        docker compose up -d --wait odoo >/dev/null || status=1
    fi
    exit "$status"
}
trap resume EXIT INT TERM

docker compose stop odoo
stopped=1
docker compose run --rm --no-deps -T --entrypoint /entrypoint.sh odoo \
    odoo -d nova_mobilya --no-http --stop-after-init \
    "$module_flag" nova_role_dashboard
docker compose up -d --wait odoo
stopped=0
flock -u 9
printf '%s\n' 'exec(compile(open("/opt/nova/configure_role_dashboard.py", encoding="utf-8").read(), "/opt/nova/configure_role_dashboard.py", "exec"), globals())' | docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya --no-http --max-cron-threads=0
printf '%s\n' 'PASS | Nova Role Dashboard eklentisi kuruldu; mevcut hesaplar/parolalar korundu.'
./tests/acceptance_person1.sh
printf '%s\n' 'exec(compile(open("/opt/nova/verify_role_security.py", encoding="utf-8").read(), "/opt/nova/verify_role_security.py", "exec"), globals())' | docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya --no-http
python3 tests/live_role_ui.py
