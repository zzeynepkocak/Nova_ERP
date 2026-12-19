"""Read-only Odoo ORM acceptance for Work Package 1 (no sales transactions required)."""
import json
import runpy
from pathlib import Path

data = runpy.run_path("/opt/nova/seed_data.py", init_globals={"env": env})
roles = json.loads(Path("/opt/nova/system_roles.json").read_text(encoding="utf-8"))
company = env.ref("base.main_company")
admin = env.ref("base.user_admin")
modules = set("crm sale_management sale_crm sale_mrp stock mrp purchase purchase_stock hr contacts".split())
checks = []


def check(label, condition):
    passed = bool(condition)
    checks.append(passed)
    print(f"{'PASS' if passed else 'FAIL'} | {label}", flush=True)


def exactly(model, domain):
    return env[model].with_context(active_test=False).search(domain)


check("Modüller", set(env["ir.module.module"].search([
    ("name", "in", sorted(modules)), ("state", "=", "installed")
]).mapped("name")) == modules)
check("Firma, ülke, TRY", company.name == data["COMPANY"] and
      company.currency_id.name == "TRY" and company.country_id.code == "TR")
departments = exactly("hr.department", [("company_id", "=", company.id)])
staff = exactly("hr.employee", [("company_id", "=", company.id), ("user_id", "!=", admin.id)])
by_department = {record.name: record for record in departments}
by_employee = {record.name: record for record in staff}
check("6 departman", len(departments) == 6 and set(by_department) == set(data["DEPARTMENTS"]))
check("10 çalışan", len(staff) == 10 and set(by_employee) == {row[0] for row in data["EMPLOYEES"]})

for name, title, dept_index, manager in data["EMPLOYEES"]:
    employee = by_employee.get(name)
    expected_manager = data["EMPLOYEES"][manager][0] if manager is not None else None
    check(f"Pozisyon ve hiyerarşi | {name}", employee and employee.active and
          employee.job_id.name == title and employee.department_id.name == data["DEPARTMENTS"][dept_index] and
          (employee.parent_id.name or None) == expected_manager)

for index, name in enumerate(data["DEPARTMENTS"]):
    department = by_department.get(name)
    check(f"Departman yönetimi | {name}", department and department.active and
          department.manager_id.name == data["EMPLOYEES"][index][0] and
          (department.parent_id.name or None) == (data["DEPARTMENTS"][0] if index else None))

managed = exactly("res.users", [("login", "in", [row["login"] for row in roles])])
check("10 farklı aktif iç kullanıcı", len(managed) == 10 and all(user.active and not user.share for user in managed))
for row in roles:
    user = managed.filtered(lambda record: record.login == row["login"])
    employee = by_employee.get(row["employee"])
    valid = len(user) == 1 and employee and employee.user_id == user and user.company_id == company and user.company_ids == company
    check(f"Çalışan-kullanıcı bağlantısı | {row['employee']}", valid)
    if not valid:
        continue
    user_env = env(user=user.id, su=False)
    def group(xmlid):
        return user_env.user.has_group(xmlid)
    check(f"Atanan gruplar | {row['employee']}", group("base.group_user") and all(group(x) for x in row["groups"]))
    check(f"Yönetici ayarları yok | {row['employee']}", not group("base.group_system") and not group("base.group_erp_manager"))
    # Model ACL under the user's environment, not a sudo view. No records are created.
    for model in row["allow"]:
        check(f"İzinli oluşturma | {row['employee']} | {model}",
              user_env["ir.model.access"].check(model, "create", raise_exception=False))
    for model in ["res.users", *row["deny"]]:
        check(f"Yasak oluşturma | {row['employee']} | {model}",
              not user_env["ir.model.access"].check(model, "create", raise_exception=False))

# Verify the installed model relationship graph without changing the other work packages.
links = {
    ("hr.employee", "user_id"): "res.users",
    ("hr.employee", "department_id"): "hr.department",
    ("hr.employee", "parent_id"): "hr.employee",
    ("sale.order", "opportunity_id"): "crm.lead",
    ("stock.picking", "sale_id"): "sale.order",
    ("stock.move", "production_id"): "mrp.production",
    ("purchase.order.line", "product_id"): "product.product",
}
for (model, field), target in links.items():
    relation = env[model]._fields.get(field)
    check(f"Model ilişkisi | {model}.{field}", relation and relation.comodel_name == target)

env.cr.rollback()
print(f"{sum(checks)}/{len(checks)} iş paketi 1 ORM kontrolü geçti.", flush=True)
if not all(checks):
    raise SystemExit(1)
