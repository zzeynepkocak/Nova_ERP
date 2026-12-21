"""Idempotent user/employee/customer/CRM reconciliation for Nova Person 1 scope.

This script changes only existing demo users and CRM/Contact records. It never
changes passwords, the database, opening stock, or completed workflow records.
"""
from odoo import Command

company = env.ref("base.main_company")
country = env.ref("base.tr")

ROLE_DATA = (
    ("Ahmet Yılmaz", "ahmet.yilmaz@novamobilya.example", "0216 555 0101", "Yönetim", "Genel Müdür", None),
    ("Elif Kaya", "elif.kaya@novamobilya.example", "0216 555 0102", "İnsan Kaynakları", "İnsan Kaynakları Yöneticisi", "Ahmet Yılmaz"),
    ("Mehmet Demir", "mehmet.demir@novamobilya.example", "0216 555 0103", "Üretim", "Üretim Müdürü", "Ahmet Yılmaz"),
    ("Ayşe Çelik", "ayse.celik@novamobilya.example", "0216 555 0104", "Satış ve Pazarlama", "Satış Müdürü", "Ahmet Yılmaz"),
    ("Burak Şahin", "burak.sahin@novamobilya.example", "0216 555 0105", "Depo ve Lojistik", "Depo Yöneticisi", "Ahmet Yılmaz"),
    ("Deniz Aydın", "deniz.aydin@novamobilya.example", "0216 555 0106", "Satın Alma", "Satın Alma Sorumlusu", "Ahmet Yılmaz"),
    ("Can Arslan", "can.arslan@novamobilya.example", "0216 555 0107", "Üretim", "Üretim Operatörü", "Mehmet Demir"),
    ("Ece Koç", "ece.koc@novamobilya.example", "0216 555 0108", "Üretim", "Üretim Operatörü", "Mehmet Demir"),
    ("Mert Özkan", "mert.ozkan@novamobilya.example", "0216 555 0109", "Depo ve Lojistik", "Lojistik Personeli", "Burak Şahin"),
    ("Selin Yıldız", "selin.yildiz@novamobilya.example", "0216 555 0110", "Satış ve Pazarlama", "Satış Temsilcisi", "Ayşe Çelik"),
)

users = env["res.users"].with_context(active_test=False, no_reset_password=True)
employees = {}
for name, login, phone, department_name, job_name, manager_name in ROLE_DATA:
    employee = env["hr.employee"].with_context(active_test=False).search([
        ("name", "=", name), ("company_id", "=", company.id)
    ], limit=2)
    if len(employee) != 1:
        raise ValueError(f"Çalışan bulunamadı veya mükerrer: {name}")
    user = users.search([("login", "=", login)], limit=2)
    if len(user) != 1:
        raise ValueError(f"İş kullanıcı bulunamadı veya mükerrer: {login}")
    if employee.user_id and employee.user_id != user:
        raise ValueError(f"Çalışan-hesap bağlantısı çakışıyor: {name}")

    department = env["hr.department"].search([
        ("name", "=", department_name), ("company_id", "=", company.id)
    ], limit=2)
    if len(department) != 1:
        raise ValueError(f"Departman bulunamadı veya mükerrer: {department_name}")
    job = env["hr.job"].search([
        ("name", "=", job_name), ("department_id", "=", department.id), ("company_id", "=", company.id)
    ], limit=2)
    if len(job) != 1:
        raise ValueError(f"İş pozisyonu bulunamadı veya mükerrer: {job_name}")

    employee.write({
        "name": name,
        "work_email": login,
        "work_phone": phone,
        "department_id": department.id,
        "job_id": job.id,
        "company_id": company.id,
        "active": True,
    })
    user.write({
        "name": name,
        "login": login,
        "email": login,
        "company_id": company.id,
        "company_ids": [Command.set([company.id])],
        "lang": "tr_TR",
        "tz": "Europe/Istanbul",
        "active": True,
    })
    employee.write({"user_id": user.id})
    employees[name] = employee

for name, login, phone, department_name, job_name, manager_name in ROLE_DATA:
    if manager_name:
        employees[name].write({"parent_id": employees[manager_name].id})
    else:
        employees[name].write({"parent_id": False})

# Müşteri etiketi/etiketleri mevcut kayıtları tekrar oluşturmadan kullanır.
CUSTOMERS = (
    ("Atlas Teknoloji A.Ş.", "Atlas Teknoloji", "Kerem Aksoy", "Satın Alma Yetkilisi", "kerem.aksoy@atlas-teknoloji.example", "0216 555 1001", "İstanbul", "https://atlas-teknoloji.example", "Ana Müşteri", "Atlas Teknoloji ana proje müşterisidir."),
    ("Mavi Ofis Tasarım Ltd. Şti.", "Mavi Ofis Tasarım", "Deniz Mavi", "Ofis Tasarım Sorumlusu", "deniz.mavi@maviofis.example", "0212 555 1002", "İstanbul", "https://maviofis.example", "Ofis Tasarım", "Demo ofis tasarım müşterisi."),
    ("Kent Mimarlık A.Ş.", "Kent Mimarlık", "Eda Kent", "Proje Mimarı", "eda.kent@kentmimarlik.example", "0312 555 1003", "Ankara", "https://kentmimarlik.example", "Mimarlık", "Demo mimarlık müşteri kaydı."),
    ("Ada Eğitim Kurumları", "Ada Eğitim", "Emre Ada", "Genel Müdür Yardımcısı", "emre.ada@adaegitim.example", "0232 555 1004", "İzmir", "https://adaegitim.example", "Eğitim", "Demo eğitim kurumu müşterisi."),
    ("Eksen Yazılım ve Danışmanlık Ltd. Şti.", "Eksen Yazılım", "Seda Eksen", "İş Geliştirme Müdürü", "seda.eksen@eksenyazilim.example", "0216 555 1005", "İstanbul", "https://eksenyazilim.example", "Yazılım", "Demo yazılım ve danışmanlık müşterisi."),
)

ayse = users.search([("login", "=", "ayse.celik@novamobilya.example")], limit=1)
selin = users.search([("login", "=", "selin.yildiz@novamobilya.example")], limit=1)
customer_partners = {}

for name, short_name, contact_name, function, contact_email, phone, city, website, tag_name, comment in CUSTOMERS:
    old_or_new = env["res.partner"].with_context(active_test=False).search([
        ("name", "in", [name, "Atlas Teknoloji Ltd. Şti."]), ("is_company", "=", True)
    ], limit=10) if name.startswith("Atlas") else env["res.partner"].with_context(active_test=False).search([
        ("name", "=", name), ("is_company", "=", True)
    ], limit=10)
    if len(old_or_new) > 1:
        raise ValueError(f"Mükerrer müşteri firması bulundu: {name}")
    if old_or_new:
        partner = old_or_new[0]
        partner.write({"name": name})
    else:
        partner = env["res.partner"].create({"name": name, "is_company": True, "company_type": "company"})

    tag = env["res.partner.category"].search([("name", "=", tag_name)], limit=2)
    if len(tag) > 1:
        raise ValueError(f"Mükerrer müşteri etiketi: {tag_name}")
    if not tag:
        tag = env["res.partner.category"].create({"name": tag_name})

    partner.write({
        "is_company": True,
        "company_type": "company",
        "customer_rank": 1,
        "supplier_rank": 0,
        "phone": phone,
        "city": city,
        "country_id": country.id,
        "website": website,
        "user_id": selin.id if name.startswith("Atlas") or name.startswith("Mavi") else ayse.id,
        "category_id": [Command.set(tag.ids)],
        "comment": comment,
        "lang": "tr_TR",
        "active": True,
    })

    contact = env["res.partner"].with_context(active_test=False).search([
        ("name", "=", contact_name), ("parent_id", "=", partner.id)
    ], limit=2)
    if len(contact) > 1:
        raise ValueError(f"Mükerrer iletişim kişisi: {contact_name}")
    contact_values = {
        "name": contact_name,
        "parent_id": partner.id,
        "type": "contact",
        "is_company": False,
        "function": function,
        "email": contact_email,
        "phone": phone,
        "mobile": False,
        "city": city,
        "country_id": country.id,
        "lang": "tr_TR",
        "comment": "Yalnızca demo kullanım için örnek iletişim kişisi.",
        "active": True,
        "user_id": selin.id if name.startswith("Atlas") or name.startswith("Mavi") else ayse.id,
    }
    if contact:
        contact.write(contact_values)
    else:
        contact = env["res.partner"].create(contact_values)
    partner.write({"child_ids": [Command.link(contact.id)]})
    customer_partners[name] = partner

atlas = customer_partners["Atlas Teknoloji A.Ş."]
team = env["crm.team"].search([("name", "=", "Nova Satış")], limit=2)
if len(team) != 1:
    raise ValueError("Nova Satış ekibi bulunamadı veya mükerrer.")
team.write({"user_id": ayse.id, "member_ids": [Command.set((ayse | selin).ids)]})

# Narrow the standard sale_mrp create ACL for sales roles only. Production roles keep
# their MRP group permissions and the existing sales/production workflow is unchanged.
for xmlid in ("sales_team.group_sale_salesman", "sales_team.group_sale_manager"):
    group = env.ref(xmlid)
    env["ir.model.access"].search([
        ("model_id.model", "=", "mrp.production"),
        ("group_id", "=", group.id),
    ]).write({"perm_create": False})

lead = env["crm.lead"].search([("name", "in", [
    "Atlas Teknoloji Ofis Mobilyası Siparişi",
    "10 Adet Nova Ahşap Çalışma Masası Siparişi",
])], limit=10)
if len(lead) > 1:
    raise ValueError("Atlas fırsatı mükerrer.")
if lead:
    lead = lead[0]
else:
    new = env["crm.stage"].search([("name", "=", "Yeni")], limit=1)
    lead = env["crm.lead"].create({
        "name": "10 Adet Nova Ahşap Çalışma Masası Siparişi",
        "type": "opportunity",
        "partner_id": atlas.id,
        "team_id": team.id,
        "user_id": selin.id,
        "expected_revenue": 45000,
        "stage_id": new.id if new else False,
    })
lead.write({
    "name": "10 Adet Nova Ahşap Çalışma Masası Siparişi",
    "partner_id": atlas.id,
    "team_id": team.id,
    "user_id": selin.id,
    "expected_revenue": 45000,
    "description": "<p>Atlas Teknoloji için 10 adet NOVA-MASA-001; birim fiyat 4.500 TL; toplam 45.000 TL.</p>",
})

orders = env["sale.order"].search([("client_order_ref", "=", "NOVA-DEMO-001")], limit=2)
if len(orders) != 1:
    raise ValueError("Mevcut Nova satış siparişi bulunamadı veya mükerrer.")
orders.write({"partner_id": atlas.id, "team_id": team.id, "user_id": selin.id, "opportunity_id": lead.id})

finished = env["product.product"].search([("default_code", "=", "NOVA-MASA-001")], limit=2)
if len(finished) != 1:
    raise ValueError("NOVA-MASA-001 ürünü bulunamadı veya mükerrer.")
lines = orders.order_line
if len(lines) != 1:
    raise ValueError("Mevcut satış satırı beklenenden farklı.")
lines.write({"product_id": finished.id, "product_uom_qty": 10, "price_unit": 4500})

env.cr.commit()
print("Nova Person 1 kullanıcı/çalışan/müşteri/CRM yapılandırması güncellendi.")
