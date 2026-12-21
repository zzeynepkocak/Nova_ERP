"""Apply Nova workspace metadata to existing records; never touches passwords or business quantities."""
from odoo import Command
from odoo.exceptions import UserError

ROLE_GROUPS = {
    "ahmet.yilmaz@novamobilya.example": "group_nova_general_manager",
    "elif.kaya@novamobilya.example": "group_nova_hr_manager",
    "mehmet.demir@novamobilya.example": "group_nova_mrp_manager",
    "ayse.celik@novamobilya.example": "group_nova_sales_manager",
    "burak.sahin@novamobilya.example": "group_nova_stock_manager",
    "deniz.aydin@novamobilya.example": "group_nova_purchase_user",
    "can.arslan@novamobilya.example": "group_nova_mrp_operator",
    "ece.koc@novamobilya.example": "group_nova_mrp_operator",
    "mert.ozkan@novamobilya.example": "group_nova_stock_operator",
    "selin.yildiz@novamobilya.example": "group_nova_salesperson",
}

action = env.ref("nova_role_dashboard.action_nova_role_dashboard")
users = env["res.users"].sudo().with_context(active_test=False)
for login, group_xmlid in ROLE_GROUPS.items():
    user = users.search([("login", "=", login)], limit=2)
    if len(user) != 1 or not user.active:
        raise UserError(f"Etkin kullanıcı bulunamadı veya yinelenmiş: {login}")
    group = env.ref(f"nova_role_dashboard.{group_xmlid}")
    user.write({
        "groups_id": [Command.link(group.id)],
        "action_id": action.id,
    })

# Rename only each employee's existing job record; do not create or relink employees.
for employee_name, new_title in (
    ("Elif Kaya", "İnsan Kaynakları Yöneticisi"),
    ("Burak Şahin", "Depo Yöneticisi"),
    ("Deniz Aydın", "Satın Alma Sorumlusu"),
):
    employee = env["hr.employee"].sudo().search([
        ("name", "=", employee_name),
        ("company_id", "=", env.ref("base.main_company").id),
    ], limit=2)
    if len(employee) != 1 or not employee.job_id:
        raise UserError(f"Çalışan veya mevcut pozisyon bulunamadı: {employee_name}")
    employee.job_id.write({"name": new_title})

# Only assign records attached to the known demonstration order; preserve all states and quantities.
production_users = [
    users.search([("login", "=", login)], limit=1)
    for login in ("can.arslan@novamobilya.example", "ece.koc@novamobilya.example")
]
stock_user = users.search([("login", "=", "mert.ozkan@novamobilya.example")], limit=1)
order = env["sale.order"].sudo().search([("client_order_ref", "=", "NOVA-DEMO-001")], limit=2)
if len(order) == 1:
    productions = env["mrp.production"].sudo().search([
        ("origin", "=", order.name),
        ("company_id", "=", env.ref("base.main_company").id),
    ])
    workorders = env["mrp.workorder"].sudo().search(
        [("production_id", "in", productions.ids)], order="id"
    ).filtered(lambda row: not row.nova_assigned_user_id)
    for index, workorder in enumerate(workorders):
        workorder.nova_assigned_user_id = production_users[index % len(production_users)].id
    selin = users.search([("login", "=", "selin.yildiz@novamobilya.example")], limit=1)
    partners = order.partner_id | order.partner_id.child_ids
    partners.filtered(lambda partner: not partner.user_id).write({"user_id": selin.id})
    order.picking_ids.filtered(
        lambda picking: picking.picking_type_code == "outgoing" and not picking.user_id
    ).write({"user_id": stock_user.id})

env.cr.commit()
print("PASS | 10 çalışma alanı, üç mevcut iş pozisyonu ve mevcut siparişe bağlı atamalar uzlaştırıldı; parola ve iş akışı değerleri değiştirilmedi.", flush=True)
