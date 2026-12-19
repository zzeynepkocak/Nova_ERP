#!/usr/bin/env bash
archive=$(realpath -- "${1:?Kullanım: scripts/restore.sh backups/nova-TARIH.tar.gz [workflow|system|all]}")
mode=${2:-workflow}
case "$mode" in workflow|system|all) ;; *) echo "Geçersiz doğrulama modu." >&2; exit 2 ;; esac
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
verify() {
    printf 'exec(compile(open("/opt/nova/%s", encoding="utf-8").read(), "/opt/nova/%s", "exec"), globals())\n' "$1" "$1" |
        "${compose[@]}" run --rm -T odoo odoo shell -d nova_mobilya --no-http --max-cron-threads=0
}
{
    if [[ "$mode" == system || "$mode" == all ]]; then
        verify verify_system.py
    fi
    if [[ "$mode" == workflow || "$mode" == all ]]; then
        verify verify_workflow.py
    fi
} 2>&1 | tee logs/restore.log
"${compose[@]}" stop db
printf 'PASS | İzole geri yükleme | %s\n' "$project" | tee -a logs/restore.log
