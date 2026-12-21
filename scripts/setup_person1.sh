#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
docker info --format '{{.ServerVersion}}' >/dev/null
if [[ ! -f .env ]]; then
    if [[ -n $(docker volume ls --filter label=com.docker.compose.project=nova-mobilya-erp --format '{{.Name}}') ]]; then
        echo "Mevcut Nova volume bulundu, ancak .env yok. Özgün proje klasöründeki .env dosyasını koruyup orada çalıştırın." >&2
        exit 1
    fi
    ./scripts/setup.sh
fi
lock_project
docker compose up -d --wait
# Reconciles employees, users, customers and CRM; maps the existing demo order without changing stock movements.
python3 scripts/provision_system.py
printf '%s\n' 'exec(compile(open("/opt/nova/configure_person1.py", encoding="utf-8").read(), "/opt/nova/configure_person1.py", "exec"), globals())' | odoo_shell
