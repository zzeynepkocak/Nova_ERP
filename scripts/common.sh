#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
lock_project() {
    exec 9>.nova.lock
    flock 9
}
odoo_shell() {
    docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya --no-http "$@"
}
