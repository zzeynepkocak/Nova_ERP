#!/usr/bin/env bash
archive=$(realpath -- "${1:?Kullanım: scripts/restore.sh backups/nova-TARIH.tar.gz}")
source "$(dirname "$0")/common.sh"
lock_project
umask 077
temp=$(mktemp -d /tmp/nova-restore.XXXXXXXX)
trap 'rm -f -- "$temp/database.dump" "$temp/filestore.tar" "$temp/SHA256SUMS"; rmdir -- "$temp"' EXIT
for item in database.dump filestore.tar SHA256SUMS; do
    tar -xOzf "$archive" "$item" > "$temp/$item"
done
(cd "$temp" && sha256sum --check SHA256SUMS)
project="nova-restore-$(date -u +%Y%m%d%H%M%S%N)"
compose=(docker compose -p "$project")
"${compose[@]}" up -d --wait db
"${compose[@]}" exec -T db sh -ec 'PGPASSWORD="$PASSWORD" pg_restore --exit-on-error --single-transaction -h 127.0.0.1 -U odoo -d nova_mobilya' < "$temp/database.dump"
"${compose[@]}" run --rm --no-deps -T --entrypoint tar odoo --no-same-owner -xf - -C /var/lib/odoo < "$temp/filestore.tar"
printf '%s\n' 'exec(compile(open("/opt/nova/verify_workflow.py").read(), "/opt/nova/verify_workflow.py", "exec"), globals())' |
    "${compose[@]}" run --rm -T odoo odoo shell -d nova_mobilya --no-http --max-cron-threads=0 |
    tee logs/restore.log
"${compose[@]}" stop db
printf 'PASS | İzole geri yükleme | %s\n' "$project" | tee -a logs/restore.log
