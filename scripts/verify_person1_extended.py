"""Live Odoo ORM verification for users, employees, customers and CRM."""
import sys

company = env.ref("base.main_company")
results = []

def check(label, ok, detail=""):
    results.append(ok)
    print(("PASS" if ok else "FAIL") + " | " + label + (" | " + detail if detail else ""), flush=True)

role_logins = {
    "Ahmet Yılmaz": "ahmet.yilmaz@novamobilya.example",
    "Elif Kaya": "elif.kaya@novamobilya.example",
    "Mehmet Demir": "mehmet.demir@novamobilya.example",
    "Ayşe Çelik": "ayse.celik@novamobilya.example",
    "Burak Şahin": "burak.sahin@novamobilya.example",
    "Deniz Aydın": "deniz.aydin@novamobilya.example",
    "Can Arslan": "can.arslan@novamobilya.example",
    "Ece Koç": "ece.koc@novamobilya.example",
    "Mert Özkan": "mert.ozkan@novamobilya.example",
    "Selin Yıldız": "selin.yildiz@novamobilya.example",
}

users = env["res.users"].with_context(active_test=False)
missing_users = []
for name, login in role_logins.items():
    user = users.search([("login", "=", login)], limit=2)
    employee = env["hr.employee"].with_context(active_test=False).search([("name", "=", name)], limit=2)
    ok = len(user) == 1 and user.active and len(employee) == 1 and employee.user_id == user
    if not ok:
        missing_users.append(name)
check("10 kullanıcı ve çalışan eşleşmesi", not missing_users, "Eksik: " + ", ".join(missing_users) if missing_users else "10/10")

company_ok = all(users.search([("login", "=", login)], limit=1).company_id == company
                 for login in role_logins.values())
check("Kullanıcılar doğru şirkette", company_ok, company.name)

employee_names = set(env["hr.employee"].with_context(active_test=False).search([]).mapped("name"))
check("10 çalışan mevcut", all(name in employee_names for name in role_logins), str(len(role_logins)))

manager_names = {
    "Elif Kaya": "Ahmet Yılmaz", "Mehmet Demir": "Ahmet Yılmaz",
    "Ayşe Çelik": "Ahmet Yılmaz", "Burak Şahin": "Ahmet Yılmaz",
    "Deniz Aydın": "Ahmet Yılmaz", "Can Arslan": "Mehmet Demir",
    "Ece Koç": "Mehmet Demir", "Mert Özkan": "Burak Şahin",
    "Selin Yıldız": "Ayşe Çelik",
}
hr_ok = True
for name, manager_name in manager_names.items():
    employee = env["hr.employee"].search([("name", "=", name)], limit=1)
    manager = env["hr.employee"].search([("name", "=", manager_name)], limit=1)
    hr_ok = hr_ok and bool(employee.department_id) and bool(employee.job_id) and employee.parent_id == manager
check("Departman, pozisyon ve yönetici ilişkileri", hr_ok)

roles = {
    "Ahmet Yılmaz": ("hr.group_hr_manager", "mrp.group_mrp_manager", "stock.group_stock_manager", "purchase.group_purchase_manager", "sales_team.group_sale_manager"),
    "Elif Kaya": ("hr.group_hr_manager",),
    "Mehmet Demir": ("mrp.group_mrp_manager",),
    "Ayşe Çelik": ("sales_team.group_sale_manager",),
    "Burak Şahin": ("stock.group_stock_manager",),
    "Deniz Aydın": ("purchase.group_purchase_user",),
    "Can Arslan": ("mrp.group_mrp_user",),
    "Ece Koç": ("mrp.group_mrp_user",),
    "Mert Özkan": ("stock.group_stock_user",),
    "Selin Yıldız": ("sales_team.group_sale_salesman",),
}
role_ok = True
for name, xmlids in roles.items():
    user = users.search([("login", "=", role_logins[name])], limit=1)
    role_ok = role_ok and all(env.ref(xmlid) in user.groups_id for xmlid in xmlids)
normal_names = set(role_logins) - {"Ahmet Yılmaz"}
settings_ok = True
system_group = env.ref("base.group_system")
for name in normal_names:
    user = users.search([("login", "=", role_logins[name])], limit=1)
    settings_ok = settings_ok and system_group not in user.groups_id
check("Görev grupları uyumlu", role_ok)
check("Normal kullanıcılar sistem ayarlarına erişemiyor", settings_ok)

customer_names = [
    "Atlas Teknoloji A.Ş.",
    "Mavi Ofis Tasarım Ltd. Şti.",
    "Kent Mimarlık A.Ş.",
    "Ada Eğitim Kurumları",
    "Eksen Yazılım ve Danışmanlık Ltd. Şti.",
]
customers = env["res.partner"].with_context(active_test=False).search([
    ("name", "in", customer_names), ("is_company", "=", True), ("customer_rank", ">", 0)
])
check("Beş demo müşteri kaydı", len(customers) == 5, str(len(customers)) + "/5")

atlas = env["res.partner"].search([("name", "=", "Atlas Teknoloji A.Ş."), ("is_company", "=", True)], limit=2)
lead = env["crm.lead"].search([("name", "=", "10 Adet Nova Ahşap Çalışma Masası Siparişi")], limit=2)
check("Atlas ana müşteri ve fırsat bağlantısı", len(atlas) == 1 and len(lead) == 1 and lead.partner_id == atlas,
      "Atlas ve fırsat")

order = env["sale.order"].search([("client_order_ref", "=", "NOVA-DEMO-001")], limit=2)
order_ok = (len(order) == 1 and order.partner_id == atlas and len(order.order_line) == 1
            and order.order_line.product_id.default_code == "NOVA-MASA-001"
            and order.order_line.product_uom_qty == 10
            and order.order_line.price_unit == 4500
            and order.opportunity_id == lead)
check("Satış siparişi ve fırsat doğru bağlantılı", order_ok,
      f"{order.name if len(order) == 1 else 'bulunamadı'}")

productions = env["mrp.production"].search([("origin", "=", order.name)]) if len(order) == 1 else env["mrp.production"]
deliveries = order.picking_ids.filtered(lambda p: p.picking_type_code == "outgoing") if len(order) == 1 else env["stock.picking"]
workflow_ok = bool(productions) and all(p.state == "done" for p in productions) and bool(deliveries) and all(p.state == "done" for p in deliveries)
check("Mevcut üretim/sevkiyat korunuyor", workflow_ok)

sys.exit(0 if all(results) else 1)
