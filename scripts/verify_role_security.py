#!/usr/bin/env python3
"""Read-only live ORM checks for the Nova role dashboard and assignment rules."""
import json
from pathlib import Path
import runpy

ROOT = Path("/opt/nova")
roles = json.loads((ROOT / "system_roles.json").read_text(encoding="utf-8"))
seed_data = runpy.run_path("/opt/nova/seed_data.py")
department_names = seed_data["DEPARTMENTS"]
employees = {row[0]: row for row in seed_data["EMPLOYEES"]}
results = []


def check(label, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {label}" + (f" | {detail}" if detail else ""), flush=True)


def user_environment(user):
    return env(user=user.id, su=False)


expected_dashboard_groups = {
    "ahmet.yilmaz@novamobilya.example": "nova_role_dashboard.group_nova_general_manager",
    "elif.kaya@novamobilya.example": "nova_role_dashboard.group_nova_hr_manager",
    "mehmet.demir@novamobilya.example": "nova_role_dashboard.group_nova_mrp_manager",
    "ayse.celik@novamobilya.example": "nova_role_dashboard.group_nova_sales_manager",
    "burak.sahin@novamobilya.example": "nova_role_dashboard.group_nova_stock_manager",
    "deniz.aydin@novamobilya.example": "nova_role_dashboard.group_nova_purchase_user",
    "can.arslan@novamobilya.example": "nova_role_dashboard.group_nova_mrp_operator",
    "ece.koc@novamobilya.example": "nova_role_dashboard.group_nova_mrp_operator",
    "mert.ozkan@novamobilya.example": "nova_role_dashboard.group_nova_stock_operator",
    "selin.yildiz@novamobilya.example": "nova_role_dashboard.group_nova_salesperson",
}
users = env["res.users"].sudo().with_context(active_test=False)
loaded = {}
for role in roles:
    login = role["login"]
    user = users.search([("login", "=", login)], limit=2)
    employee = env["hr.employee"].sudo().with_context(active_test=False).search([
        ("name", "=", role["employee"]),
        ("company_id", "=", env.ref("base.main_company").id),
    ], limit=2)
    identity_ok = (
        len(user) == 1 and user.active and not user.share
        and user.name == role["employee"] and user.email == login
        and user.company_id == env.ref("base.main_company")
        and env.ref("base.main_company") in user.company_ids
        and len(employee) == 1 and employee.active and employee.user_id == user
        and employee.work_email == login
    )
    check(f"Hesap/çalışan korunmuş ve bağlı | {role['employee']}", identity_ok)
    if not identity_ok:
        continue
    loaded[login] = user
    employee = employee[0]
    employee_definition = employees[role["employee"]]
    manager_name = seed_data["EMPLOYEES"][employee_definition[3]][0] if employee_definition[3] is not None else False
    hr_ok = (
        employee.department_id.name == department_names[employee_definition[2]]
        and employee.job_id.name == employee_definition[1]
        and employee.parent_id.name == manager_name
    )
    check(f"Bölüm/pozisyon/yönetici | {role['employee']}", hr_ok,
          f"{employee.department_id.name} / {employee.job_id.name} / {employee.parent_id.name or '—'}")

    user_env = user_environment(user)
    expected_group = expected_dashboard_groups[login]
    group_ok = user_env.user.has_group(expected_group)
    # Standard role groups remain, and Settings/ERP system groups remain absent.
    standard_ok = all(user_env.user.has_group(xmlid) for xmlid in role["groups"])
    no_admin = not user_env.user.has_group("base.group_system") and not user_env.user.has_group("base.group_erp_manager")
    home_ok = user.action_id.id == env.ref("nova_role_dashboard.action_nova_role_dashboard").id
    check(f"Odoo grupları ve teknik yönetici kısıtı | {role['employee']}", group_ok and standard_ok and no_admin)
    check(f"Göreve özel başlangıç ekranı | {role['employee']}", home_ok)

    data = user_env["nova.role.dashboard"].get_dashboard_data()
    expected_role = expected_group.rsplit("group_nova_", 1)[1]
    expected_role = {
        "mrp_operator": "mrp_operator", "stock_operator": "stock_operator",
        "salesperson": "salesperson", "purchase_user": "purchase_user",
        "general_manager": "general_manager", "hr_manager": "hr_manager",
        "mrp_manager": "mrp_manager", "sales_manager": "sales_manager",
        "stock_manager": "stock_manager",
    }[expected_role]
    check(f"Panel verisi | {role['employee']}", data.get("role") == expected_role and bool(data.get("cards")))

    if login in {"can.arslan@novamobilya.example", "ece.koc@novamobilya.example"}:
        orders = user_env["mrp.production"].search([])
        workorders = user_env["mrp.workorder"].search([])
        check(f"Yalnız atanmış iş emirleri | {role['employee']}", bool(workorders) and all(wo.nova_assigned_user_id == user for wo in workorders))
        denied_stock = not user_env["stock.picking"].check_access_rights("read", raise_exception=False)
        check(f"Depo transferi reddi | {role['employee']}", denied_stock)
    elif login == "mert.ozkan@novamobilya.example":
        assigned = user_env["stock.picking"].search([])
        check("Yalnız Mert'e atanmış depo işleri", bool(assigned) and all(picking.user_id == user for picking in assigned))
        denied_production = not user_env["mrp.production"].check_access_rights("read", raise_exception=False)
        check("Üretim yapılandırması reddi | Mert Özkan", denied_production)
    elif login == "selin.yildiz@novamobilya.example":
        partners = user_env["res.partner"].search([("is_company", "=", True), ("customer_rank", ">", 0)])
        check("Kendi müşterileriyle sınırlı liste | Selin Yıldız", all(
            partner.user_id == user or partner.parent_id.user_id == user for partner in partners
        ))

    # Verify a forbidden configuration write is blocked without changing data.
    if login == "can.arslan@novamobilya.example":
        order = user_env["mrp.production"].search([], limit=1)
        blocked = False
        if order:
            try:
                order.write({"product_qty": order.product_qty + 1})
            except Exception as error:
                blocked = error.__class__.__name__ == "AccessError"
        check("Üretim yapılandırmasını değiştirme reddi | Can Arslan", blocked)

# Validate assignment coverage of the existing work and delivery records.
assigned_workorders = env["mrp.workorder"].sudo().search([("nova_assigned_user_id", "!=", False)])
can_count = assigned_workorders.filtered(lambda row: row.nova_assigned_user_id.login == "can.arslan@novamobilya.example")
ece_count = assigned_workorders.filtered(lambda row: row.nova_assigned_user_id.login == "ece.koc@novamobilya.example")
check("Can ve Ece ayrı üretim işlerine atanmış", bool(can_count) and bool(ece_count), f"Can={len(can_count)}, Ece={len(ece_count)}")
mert = loaded.get("mert.ozkan@novamobilya.example")
outgoing = env["stock.picking"].sudo().search([
    ("company_id", "=", env.ref("base.main_company").id),
    ("picking_type_code", "=", "outgoing"),
])
check("Mevcut sevkiyat Mert'e atanmış", bool(mert and outgoing) and all(row.user_id == mert for row in outgoing))

print(f"SONUÇ | {sum(results)}/{len(results)} canlı rol/yetki kontrolü geçti", flush=True)
env.cr.rollback()
if not all(results):
    raise SystemExit(1)
