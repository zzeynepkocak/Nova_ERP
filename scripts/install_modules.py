#!/usr/bin/env python3
"""Install the official Community modules before publishing the HTTP service."""
import os
from pathlib import Path
import subprocess

MODULES = "crm,sale_management,sale_crm,sale_mrp,stock,mrp,purchase_stock,hr,contacts"
COMPOSE = ["docker", "compose"]
os.chdir(Path(__file__).resolve().parents[1])

subprocess.run(
    COMPOSE + ["run", "--rm", "-T", "odoo", "odoo", "-d", "nova_mobilya",
               "-i", MODULES, "--without-demo=all", "--load-language=tr_TR",
               "--no-http", "--stop-after-init", "--max-cron-threads=0"],
    check=True,
)
credentials = dict(line.split("=", 1) for line in Path(".env").read_text().splitlines()
                   if line.startswith("ODOO_ADMIN_PASSWORD="))
code = f"""
admin = env.ref('base.user_admin')
admin.write({{'password': {credentials['ODOO_ADMIN_PASSWORD']!r},
              'lang': 'tr_TR', 'tz': 'Europe/Istanbul'}})
env.ref('base.user_root').write({{'password': {os.urandom(32).hex()!r}}})
env.cr.commit()
"""
subprocess.run(
    COMPOSE + ["run", "--rm", "-T", "odoo", "odoo", "shell", "-d", "nova_mobilya",
               "--no-http", "--max-cron-threads=0"],
    input=code, text=True, check=True,
)
