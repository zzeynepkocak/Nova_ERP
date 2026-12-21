"""Run in Odoo shell with credentials supplied via stdin by provision_system.py."""
import json
import runpy
from pathlib import Path
from odoo import Command

definitions = runpy.run_path("/opt/nova/seed_data.py", init_globals={"env": env})
roles = json.loads(Path("/opt/nova/system_roles.json").read_text(encoding="utf-8"))
required = {"base.group_user"} | {group for row in roles for group in row["groups"]}
# Resolve all references before writing records (fail closed on incompatible Odoo versions).
groups = {xmlid: env.ref(xmlid) for xmlid in sorted(required)}
if set(credentials) != {row["login"] for row in roles}:
    raise ValueError("Kullanıcı parola listesi beklenen hesaplarla uyuşmuyor.")

company, departments, staff, admin = definitions["seed_company_hr"]()
staff_by_name = {employee.name: employee for employee in staff}
users = env["res.users"].with_context(
    active_test=False, no_reset_password=True, mail_create_nosubscribe=True,
    tracking_disable=True, default_create_employee=False,
)

for row in roles:
    employee = staff_by_name[row["employee"]]
    login = row["login"]
    user = users.search([("login", "=", login)])
    if len(user) > 1:
        raise ValueError(f"Mevcut kullanıcı çakışması: {login}. Yönetici incelemeli.")
    # Older installs may contain an employee-linked account with a short login.
    # Reconcile that account instead of creating or rejecting a duplicate.
    if not user and employee.user_id:
        user = employee.user_id
    if user and employee.user_id and employee.user_id != user:
        raise ValueError(f"Çalışanın farklı bir hesabı var: {employee.name}.")
    if user and employee.user_id and not employee.user_id.active:
        raise ValueError(f"Çalışanın hesabı pasif: {employee.name}.")
    # Odoo expands implied app groups. No Settings or Access Rights admin group is assigned.
    values = {
        "name": employee.name, "login": login, "email": login,
        "company_id": company.id, "company_ids": [Command.set([company.id])],
        "lang": "tr_TR", "tz": "Europe/Istanbul", "active": True,
        "groups_id": [Command.set([groups[key].id for key in ["base.group_user", *row["groups"]]])],
        "password": credentials[login],
    }
    if user:
        user.write(values)
    else:
        user = users.create(values)
    employee.write({"user_id": user.id, "work_email": login})
    print(f"HAZIR | {employee.name} | {row['role']}", flush=True)

# Commit all HR/user changes together; any exception above rolls back the transaction.
env.cr.commit()
print("Nova firma, organizasyon ve 10 kullanıcı hesabı kaydedildi.", flush=True)
