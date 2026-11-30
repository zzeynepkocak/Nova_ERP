#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
lock_project
run_script() {
    printf 'exec(compile(open("/opt/nova/%s", encoding="utf-8").read(), "/opt/nova/%s", "exec"), {**globals(), "__name__": "__main__", "phase": "%s"})\n' "$1" "$1" "${2:-}" | odoo_shell
}
{
    run_script seed_data.py
    for phase in quote confirm produce ship; do
        run_script simulate_workflow.py "$phase"
        if [[ ${NOVA_PAUSE:-0} == 1 ]]; then
            read -r -p "$phase aşaması kaydedildi. Ekran görüntüsünü aldıktan sonra Enter tuşuna basın. " </dev/tty
        fi
    done
    run_script verify_workflow.py
} 2>&1 | tee logs/workflow.log
