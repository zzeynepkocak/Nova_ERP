"""Execute in Odoo shell on the dedicated Nova database."""
from odoo import Command

COMPANY = "Nova Mobilya Sanayi ve Ticaret Ltd. Şti."
PRODUCT = "NOVA-MASA-001"
MATERIALS = (
    ("HM-001", "Ahşap tabla", 850, 100, 1),
    ("HM-002", "Metal masa ayağı", 250, 400, 4),
    ("HM-003", "Montaj vidası", 5, 2000, 16),
    ("HM-004", "Koruyucu vernik", 100, 100, 0.25),
    ("HM-005", "Ambalaj kutusu", 75, 100, 1),
)
DEPARTMENTS = ("Yönetim", "İnsan Kaynakları", "Üretim", "Satış ve Pazarlama",
               "Depo ve Lojistik", "Satın Alma")
EMPLOYEES = (
    ("Ahmet Yılmaz", "Genel Müdür", 0, None),
    ("Elif Kaya", "İnsan Kaynakları Yöneticisi", 1, 0),
    ("Mehmet Demir", "Üretim Müdürü", 2, 0),
    ("Ayşe Çelik", "Satış Müdürü", 3, 0),
    ("Burak Şahin", "Depo Yöneticisi", 4, 0),
    ("Deniz Aydın", "Satın Alma Sorumlusu", 5, 0),
    ("Can Arslan", "Üretim Operatörü", 2, 2),
    ("Ece Koç", "Üretim Operatörü", 2, 2),
    ("Mert Özkan", "Lojistik Personeli", 4, 4),
    ("Selin Yıldız", "Satış Temsilcisi", 3, 3),
)
OPERATIONS = ("Malzeme hazırlama", "Ahşap yüzey işleme", "Montaj",
              "Vernikleme", "Son kontrol", "Ambalajlama")
LEAD = "10 Adet Nova Ahşap Çalışma Masası Siparişi"
REFERENCE = "NOVA-DEMO-001"


def records(model, domain):
    return env[model].search(domain)


def one(model, domain):
    result = records(model, domain)
    if len(result) > 1:
        raise ValueError(f"Tek kayıt bekleniyordu: {model} {domain}")
    return result


def get_or_create(model, key, values=None):
    return one(model, [(k, "=", v) for k, v in key.items()]) or env[model].create({
        **key, **(values or {}),
    })


def warehouse(company):
    return one("stock.warehouse", [("company_id", "=", company.id)]).with_context(lang="en_US")


def stock(product, location):
    return product.with_context(location=location.id).qty_available


def seed_company_hr():
    """Create or reconcile only company, HR organization and workflow admin."""
    company = env.ref("base.main_company")
    if company.name not in ("My Company", COMPANY, "Nova Mobilya") and "Nova Mobilya" not in (company.name or ""):
        raise ValueError("Nova için ayrılmış veritabanı gerekiyor.")
    currency = env.ref("base.TRY")
    currency.active = True
    company.write({"name": COMPANY, "country_id": env.ref("base.tr").id,
                   "city": "İstanbul", "currency_id": currency.id if not env["account.move.line"].search_count([("company_id", "=", company.id)]) else company.currency_id.id,
                   "email": "info@novamobilya.example"})
    departments = [get_or_create("hr.department", {"name": name, "company_id": company.id})
                   for name in DEPARTMENTS]
    departments[0].parent_id = False
    for department in departments[1:]:
        department.parent_id = departments[0]
    staff = []
    for name, title, index, manager in EMPLOYEES:
        department = departments[index]
        job = get_or_create("hr.job", {"name": title, "department_id": department.id,
                                      "company_id": company.id})
        values = {"department_id": department.id, "job_id": job.id,
                  "parent_id": staff[manager].id if manager is not None else False}
        employee = get_or_create("hr.employee", {"name": name, "company_id": company.id}, values)
        employee.write(values)
        staff.append(employee)
    for department, employee in zip(departments, staff[:6]):
        department.manager_id = employee

    admin = env.ref("base.user_admin")
    groups = ("stock.group_stock_manager", "mrp.group_mrp_manager", "mrp.group_mrp_routings",
              "hr.group_hr_manager", "purchase.group_purchase_manager",
              "stock.group_adv_location", "sales_team.group_sale_manager")
    admin.write({"groups_id": [Command.link(env.ref(group).id) for group in groups]})
    return company, departments, staff, admin


def seed():
    company, departments, staff, admin = seed_company_hr()
    wh = warehouse(company)
    mto = env.ref("stock.route_warehouse0_mto")
    mto.active = True
    tax_group = get_or_create("account.tax.group", {"name": "Nova KDV", "company_id": company.id,
                                                   "country_id": env.ref("base.tr").id})
    tax = get_or_create("account.tax", {"name": "Nova KDV %20", "company_id": company.id,
                                       "type_tax_use": "sale"},
                        {"amount_type": "percent", "amount": 20, "tax_group_id": tax_group.id,
                         "price_include_override": "tax_excluded"})
    unit = env.ref("uom.product_uom_unit")
    litre = env.ref("uom.product_uom_litre")
    materials_category = get_or_create("product.category", {"name": "Nova Hammaddeler"})
    finished_category = get_or_create("product.category", {"name": "Nova Mamuller"})
    products = {}
    for code, name, cost, initial, recipe in MATERIALS:
        uom = litre if code == "HM-004" else unit
        products[code] = get_or_create("product.product", {"default_code": code},
                                        {"name": name, "type": "consu", "is_storable": True,
                                         "company_id": company.id, "sale_ok": False,
                                         "uom_id": uom.id, "uom_po_id": uom.id,
                                         "categ_id": materials_category.id, "standard_price": cost})
    finished = get_or_create("product.product", {"default_code": PRODUCT},
                             {"name": "Nova Ahşap Çalışma Masası", "type": "consu",
                              "is_storable": True, "company_id": company.id, "purchase_ok": False,
                              "categ_id": finished_category.id, "list_price": 4500,
                              "standard_price": 2030, "taxes_id": [Command.set(tax.ids)],
                              "route_ids": [Command.set((mto | wh.manufacture_pull_id.route_id).ids)]})
    bom = get_or_create("mrp.bom", {"product_tmpl_id": finished.product_tmpl_id.id,
                                    "company_id": company.id, "code": PRODUCT},
                        {"product_qty": 1, "type": "normal", "product_uom_id": unit.id})
    for code, name, cost, initial, recipe in MATERIALS:
        get_or_create("mrp.bom.line", {"bom_id": bom.id, "product_id": products[code].id},
                      {"product_qty": recipe, "product_uom_id": products[code].uom_id.id})
    for index, name in enumerate(OPERATIONS, 1):
        center = get_or_create("mrp.workcenter", {"name": name, "company_id": company.id},
                               {"code": f"NOVA-{index:02d}"})
        get_or_create("mrp.routing.workcenter", {"name": name, "bom_id": bom.id},
                      {"workcenter_id": center.id, "sequence": index * 10, "time_cycle_manual": 10})

    opening = "NOVA-AÇILIŞ-STOK"
    picking = one("stock.picking", [("origin", "=", opening), ("company_id", "=", company.id)])
    if not picking:
        supplier = get_or_create("res.partner", {"name": "Nova Açılış Stok Tedarikçisi"},
                                 {"is_company": True, "country_id": env.ref("base.tr").id})
        picking = env["stock.picking"].create({
            "origin": opening, "picking_type_id": wh.in_type_id.id, "partner_id": supplier.id,
            "location_id": supplier.property_stock_supplier.id, "location_dest_id": wh.lot_stock_id.id,
        })
        for code, name, cost, initial, recipe in MATERIALS:
            product = products[code]
            env["stock.move"].create({
                "name": name, "picking_id": picking.id, "product_id": product.id,
                "product_uom": product.uom_id.id, "product_uom_qty": initial,
                "location_id": picking.location_id.id, "location_dest_id": picking.location_dest_id.id,
            })
        picking.action_confirm()
        for move in picking.move_ids:
            move.quantity = move.product_uom_qty
            move.picked = True
        picking.button_validate()
        assert picking.state == "done", "Açılış girişi tamamlanamadı."
    assert picking.state == "done", "Mevcut açılış girişi incelenmeli."
    customer = get_or_create("res.partner", {"name": "Atlas Teknoloji Ltd. Şti."},
                             {"is_company": True, "city": "İstanbul", "country_id": env.ref("base.tr").id})
    get_or_create("res.partner", {"name": "Kerem Aksoy", "parent_id": customer.id},
                  {"email": "satin-alma@atlasteknoloji.example"})
    team = get_or_create("crm.team", {"name": "Nova Satış", "company_id": company.id},
                         {"user_id": admin.id, "use_opportunities": True})
    stages = []
    for index, label in enumerate(("Yeni", "Nitelikli", "Teklif", "Kazanıldı"), 1):
        stages.append(get_or_create("crm.stage", {"name": label, "team_id": team.id},
                                    {"sequence": index * 10, "is_won": index == 4}))
    get_or_create("crm.lead", {"name": LEAD, "company_id": company.id},
                  {"partner_id": customer.id, "type": "opportunity", "expected_revenue": 45000,
                   "team_id": team.id, "stage_id": stages[0].id, "user_id": admin.id,
                   "description": "<p>10 adet Nova Ahşap Çalışma Masası talebi.</p>"})
    env.cr.commit()
    print("Nova ana verileri kaydedildi.")


if __name__ == "__main__":
    seed()
