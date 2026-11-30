"""Read Odoo records and emit auditable results without modifying the database."""
import runpy

data = runpy.run_path("/opt/nova/seed_data.py", init_globals={"env": env})
company = env.ref("base.main_company")
search, one = data["records"], data["one"]
product = one("product.product", [("default_code", "=", data["PRODUCT"])])
order = one("sale.order", [("client_order_ref", "=", data["REFERENCE"])])
lead = one("crm.lead", [("name", "=", data["LEAD"])])
delivery = order.picking_ids.filtered(lambda p: p.picking_type_code == "outgoing" and p.state == "done")
production = delivery.move_ids.move_orig_ids.production_id.filtered(lambda m: m.state == "done")
bom = one("mrp.bom", [("code", "=", data["PRODUCT"])])
materials = data["MATERIALS"]
location = data["warehouse"](company).lot_stock_id
staff = search("hr.employee", [("company_id", "=", company.id),
                               ("user_id", "!=", env.ref("base.user_admin").id)])
departments = search("hr.department", [("company_id", "=", company.id)])
opening = search("stock.picking", [("origin", "=", "NOVA-AÇILIŞ-STOK"),
                                  ("company_id", "=", company.id)])
modules = set("crm sale_management sale_crm sale_mrp stock mrp purchase purchase_stock hr contacts".split())
codes = [code for code, *_ in materials]
expected_bom = {code: recipe for code, _, _, _, recipe in materials}
expected_used = {code: value * 10 for code, value in expected_bom.items()}
expected_stock = {code: opening - recipe * 10 for code, _, _, opening, recipe in materials}
finished_moves = production.move_finished_ids.filtered(lambda m: m.product_id == product and m.state == "done")


def amounts(rows, field):
    return {row.product_id.default_code: row[field] for row in rows}


checks = [
    ("Modüller", set(search("ir.module.module", [("name", "in", list(modules)), ("state", "=", "installed")]).mapped("name")) == modules),
    ("Firma ve TRY", company.name == data["COMPANY"] and company.currency_id.name == "TRY"),
    ("6 departman", set(departments.mapped("name")) == set(data["DEPARTMENTS"]) and len(departments) == 6),
    ("10 çalışan", set(staff.mapped("name")) == {name for name, *_ in data["EMPLOYEES"]} and len(staff) == 10),
    ("Pozisyon ve yönetici eşleşmeleri", len(staff) == 10 and all(
        (employee := staff.filtered(lambda e: e.name == name)) and
        employee.job_id.name == title and employee.department_id.name == data["DEPARTMENTS"][index] and
        (employee.parent_id.name or None) == (data["EMPLOYEES"][manager][0] if manager is not None else None)
        for name, title, index, manager in data["EMPLOYEES"])),
    ("6 stok ürünü", len(search("product.product", [("default_code", "in", codes + [data["PRODUCT"]]), ("is_storable", "=", True)])) == 6),
    ("Ürün ağacı", len(bom.bom_line_ids) == 5 and amounts(bom.bom_line_ids, "product_qty") == expected_bom),
    ("Tek açılış stok girişi", len(opening) == 1 and opening.state == "done" and
     len(opening.move_ids) == len(materials) and
     amounts(opening.move_ids, "quantity") == {code: initial for code, _, _, initial, _ in materials}),
    ("CRM fırsatı", bool(lead) and lead.expected_revenue == 45000),
    ("Satış siparişi", bool(order) and order.state == "sale"),
    ("Tutarlar 45000 / 9000 / 54000 TRY", bool(order) and order.currency_id.name == "TRY" and
     (order.amount_untaxed, order.amount_tax, order.amount_total) == (45000, 9000, 54000)),
    ("Üretim tamamlandı ve 10 adet stok girişi", len(production) == 1 and sum(finished_moves.mapped("quantity")) == 10),
    ("6 üretim operasyonu tamamlandı", len(production.workorder_ids) == 6 and all(wo.state == "done" for wo in production.workorder_ids)),
    ("Hammadde tüketimi", len(production.move_raw_ids) == 5 and all(move.state == "done" for move in production.move_raw_ids)
     and amounts(production.move_raw_ids, "quantity") == expected_used),
    ("Hammadde son stoku", {p.default_code: data["stock"](p, location)
     for p in search("product.product", [("default_code", "in", codes)])} == expected_stock),
    ("Sevkiyat tamamlandı", len(delivery) == 1 and sum(delivery.move_ids.filtered(lambda m: m.product_id == product).mapped("quantity")) == 10),
    ("10 adet teslim edildi", len(order.order_line) == 1 and order.order_line.qty_delivered == 10),
    ("Son mamul stoku 0", bool(product) and data["stock"](product, location) == 0),
    ("CRM kazanıldı", bool(lead) and lead.stage_id.is_won and lead.probability == 100),
    ("CRM → satış → üretim → sevkiyat", bool(lead and order and production and delivery) and
     order.opportunity_id == lead and delivery.sale_id == order and finished_moves <= delivery.move_ids.move_orig_ids),
]
for name, passed in checks:
    print(f"{'PASS' if passed else 'FAIL'} | {name}", flush=True)
if not all(passed for _, passed in checks):
    raise SystemExit(1)
print(f"Kayıtlar: CRM {lead.id} | Satış {order.name} | Üretim {production.name} | Sevkiyat {delivery.name}")
