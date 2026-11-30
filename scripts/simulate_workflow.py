"""Run one resumable sales, production and delivery scenario."""
import json
import runpy

from odoo import Command

data = runpy.run_path("/opt/nova/seed_data.py", init_globals={"env": env})
one, stock = data["one"], data["stock"]
company = env.ref("base.main_company")
location = data["warehouse"](company).lot_stock_id
finished = one("product.product", [("default_code", "=", data["PRODUCT"])])
lead = one("crm.lead", [("name", "=", data["LEAD"]), ("company_id", "=", company.id)])
order = one("sale.order", [("client_order_ref", "=", data["REFERENCE"]), ("company_id", "=", company.id)])


def evidence(label, record):
    env.cr.commit()
    print("NOVA_EVIDENCE " + json.dumps({"phase": label, "model": record._name, "id": record.id}),
          flush=True)


def linked_operations():
    delivery = order.picking_ids.filtered(lambda p: p.picking_type_code == "outgoing" and p.state != "cancel")
    delivery.ensure_one()
    productions = delivery.move_ids.move_orig_ids.production_id.filtered(
        lambda m: m.product_id == finished and m.state != "cancel")
    productions.ensure_one()
    return productions, delivery


if phase == "quote":
    assert lead and finished
    if not order:
        assert stock(finished, location) == 0
        qualified = one("crm.stage", [("name", "=", "Nitelikli"), ("team_id", "=", lead.team_id.id)])
        proposal = one("crm.stage", [("name", "=", "Teklif"), ("team_id", "=", lead.team_id.id)])
        lead.stage_id = qualified
        env.flush_all()
        pricelist = data["get_or_create"](
            "product.pricelist",
            {"name": "Nova TRY", "company_id": company.id, "currency_id": company.currency_id.id},
        )
        order = env["sale.order"].create({
            "partner_id": lead.partner_id.id, "opportunity_id": lead.id,
            "team_id": lead.team_id.id, "user_id": lead.user_id.id,
            "pricelist_id": pricelist.id,
            "client_order_ref": data["REFERENCE"],
            "order_line": [Command.create({"product_id": finished.id, "product_uom_qty": 10,
                                           "price_unit": 4500})],
        })
        lead.stage_id = proposal
    assert order.amount_untaxed == 45000 and order.currency_id.name == "TRY"
    assert order.amount_tax == 9000 and order.amount_total == 54000
    if order.state == "draft":
        evidence("quote", order)
elif phase == "confirm":
    if order.state in ("draft", "sent"):
        order.action_confirm()
    assert order.state == "sale"
    production, delivery = linked_operations()
    evidence("sale", order)
    if production.state != "done":
        evidence("manufacturing", production)
elif phase == "produce":
    production, delivery = linked_operations()
    if production.state != "done":
        if production.state == "draft":
            production.action_confirm()
        required = {code: recipe * 10 for code, _, _, _, recipe in data["MATERIALS"]}
        assert production.product_qty == 10
        production.action_assign()
        assert len(production.move_raw_ids) == len(required)
        for move in production.move_raw_ids:
            expected = required[move.product_id.default_code]
            assert stock(move.product_id, location) >= expected
            assert move.product_uom_qty == expected and move.quantity == expected, "Rezervasyon eksik."
        production.qty_producing = 10
        for move in production.move_raw_ids:
            move.picked = True
        workorders = production.workorder_ids.sorted("sequence")
        assert len(workorders) == 6
        for workorder in workorders.filtered(lambda wo: wo.state != "done"):
            if workorder.state != "progress":
                workorder.button_start()
            workorder.button_finish()
        production.button_mark_done()
        assert production.state == "done", "Üretim kapatılırken bir Odoo sihirbazı döndü."
        assert stock(finished, location) == 10, "Sevkiyat öncesi mamul stoku 10 olmalı."
        for move in production.move_raw_ids:
            assert move.state == "done" and move.quantity == required[move.product_id.default_code]
        for code, _, _, opening, recipe in data["MATERIALS"]:
            product = one("product.product", [("default_code", "=", code)])
            assert stock(product, location) == opening - 10 * recipe
        order.message_post(body="Nova simülasyonu: Üretim sonrası ve sevkiyat öncesi mamul stoku 10 adet olarak doğrulandı.")
    evidence("produced", production)
    if delivery.state != "done":
        evidence("delivery", delivery)
elif phase == "ship":
    production, delivery = linked_operations()
    assert production.state == "done"
    if delivery.state != "done":
        delivery.action_assign()
        move = delivery.move_ids.filtered(lambda m: m.product_id == finished)
        move.ensure_one()
        assert delivery.state == "assigned" and move.quantity == move.product_uom_qty == 10
        move.picked = True
        delivery.button_validate()
        assert delivery.state == "done"
    assert order.order_line.qty_delivered == 10 and stock(finished, location) == 0
    if not lead.stage_id.is_won:
        lead.action_set_won()
    assert lead.stage_id.is_won and lead.probability == 100
    evidence("shipped", delivery)
else:
    raise ValueError(f"Bilinmeyen aşama: {phase}")
