#!/usr/bin/env bash
source "$(dirname "$0")/../scripts/common.sh"
lock_project
result=0
check() {
    local name=$1
    shift
    if "$@" >/dev/null; then
        printf 'PASS | %s\n' "$name"
    else
        printf 'FAIL | %s\n' "$name"
        result=1
    fi
}
{
    if ! docker info --format '{{.ServerVersion}}' >/dev/null; then
        echo 'DOĞRULANAMADI | Docker, HTTP, PostgreSQL, ERP kayıtları ve yedek'
        exit 1
    fi
    check 'Docker servis sağlık durumu' bash -o pipefail -c 'docker compose ps --format json | python3 -c '"'"'
import json, sys
raw = sys.stdin.read().strip()
rows = json.loads(raw) if raw.startswith("[") else list(map(json.loads, raw.splitlines()))
assert {row["Service"] for row in rows if row["Health"] == "healthy"} >= {"odoo", "db"}
'"'"''
    check 'Odoo HTTP' curl -fsS http://localhost:8069/web/login
    check 'PostgreSQL' docker compose exec -T db sh -ec 'PGPASSWORD="$PASSWORD" psql -h 127.0.0.1 -U odoo -d nova_mobilya -Atqc "SELECT 1"'
    printf '%s\n' 'exec(compile(open("/opt/nova/verify_workflow.py").read(), "/opt/nova/verify_workflow.py", "exec"), globals())' |
        odoo_shell || result=1
    if [[ -f logs/backup.log ]] && IFS= read -r status < logs/backup.log &&
       [[ $status == 'PASS | Yedek arşivi,'* ]] && tar -tzf "${status##* | }" >/dev/null; then
        printf '%s\n' "$status"
    else
        echo 'DOĞRULANAMADI | Yedek arşivi'
        result=1
    fi
    exit "$result"
} 2>&1 | tee logs/acceptance.log
