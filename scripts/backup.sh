#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
lock_project
umask 077
temp=$(mktemp -d backups/.backup.XXXXXXXX)
destination=backups/nova-$(date -u +%Y%m%dT%H%M%S%N).tar.gz
resume=0
cleanup() {
    local status=$?
    if (( resume )); then
        docker compose start odoo >&2 || status=1
    fi
    rm -f -- "$temp/database.dump" "$temp/filestore.tar" "$temp/SHA256SUMS" "$temp/archive.tar.gz"
    rmdir -- "$temp"
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
[[ -n $(docker compose ps --status running -q odoo) ]]
resume=1
docker compose stop odoo
docker compose exec -T db sh -ec 'PGPASSWORD="$PASSWORD" pg_dump -h 127.0.0.1 -U odoo -Fc nova_mobilya' > "$temp/database.dump"
docker compose exec -T db pg_restore --list < "$temp/database.dump" >/dev/null
docker compose run --rm --no-deps -T --entrypoint sh odoo -ec '
    cd /var/lib/odoo
    mkdir -p filestore/nova_mobilya
    tar -cf - filestore/nova_mobilya
' > "$temp/filestore.tar"
(
    cd "$temp"
    sha256sum database.dump filestore.tar > SHA256SUMS
    tar -czf archive.tar.gz database.dump filestore.tar SHA256SUMS
)
tar -tzf "$temp/archive.tar.gz" >/dev/null
docker compose up -d --wait odoo
resume=0
mv -- "$temp/archive.tar.gz" "$destination"
printf 'PASS | Yedek arşivi, döküm kataloğu ve servis dönüşü | %s\n' "$destination" | tee logs/backup.log
