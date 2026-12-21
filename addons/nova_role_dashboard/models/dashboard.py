from odoo import api, models
from odoo.exceptions import AccessError
from odoo.exceptions import AccessError


ROLE_GROUPS = (
    ("nova_role_dashboard.group_nova_general_manager", "general_manager"),
    ("nova_role_dashboard.group_nova_hr_manager", "hr_manager"),
    ("nova_role_dashboard.group_nova_mrp_manager", "mrp_manager"),
    ("nova_role_dashboard.group_nova_sales_manager", "sales_manager"),
    ("nova_role_dashboard.group_nova_stock_manager", "stock_manager"),
    ("nova_role_dashboard.group_nova_purchase_user", "purchase_user"),
    ("nova_role_dashboard.group_nova_mrp_operator", "mrp_operator"),
    ("nova_role_dashboard.group_nova_stock_operator", "stock_operator"),
    ("nova_role_dashboard.group_nova_salesperson", "salesperson"),
)


class NovaRoleDashboard(models.AbstractModel):
    _name = "nova.role.dashboard"
    _description = "Nova Role Dashboard Data"

    @api.model
    def _role(self):
        for group_xmlid, role in ROLE_GROUPS:
            if self.env.user.has_group(group_xmlid):
                return role
        raise AccessError("Bu hesap için Nova çalışma alanı tanımlı değil.")

    @api.model
    def _count(self, model, domain=None):
        records = self.env[model]
        try:
            records.check_access("read")
            return records.search_count(domain or [])
        except AccessError:
            return None

    @api.model
    def _sum(self, model, field, domain=None):
        records = self.env[model]
        try:
            records.check_access("read")
            return sum(records.search(domain or []).mapped(field))
        except AccessError:
            return None

    @api.model
    def _card(self, label, value, model, domain=None, icon="fa-bar-chart"):
        return {
            "label": label,
            "value": value,
            "model": model,
            "domain": domain or [],
            "icon": icon,
            "available": value is not None,
        }

    @api.model
    def get_dashboard_data(self):
        """Return only information readable by the current authenticated user."""
        role = self._role()
        user = self.env.user
        company = user.company_id
        company_domain = [("company_id", "=", company.id)]
        cards = []
        shortcuts = []

        def add(label, model, domain=None, icon="fa-bar-chart"):
            cards.append(self._card(label, self._count(model, domain), model, domain, icon))

        def shortcut(label, model, domain=None, action_xmlid=None):
            if action_xmlid:
                shortcuts.append({"label": label, "action_xmlid": action_xmlid})
                return
            records = self.env[model]
            try:
                records.check_access("read")
                shortcuts.append({"label": label, "model": model, "domain": domain or []})
            except AccessError:
                pass

        if role == "general_manager":
            cards.extend([
                self._card("Toplam satış", self._sum("sale.order", "amount_total", company_domain + [("state", "in", ["sale", "done"])]), "sale.order", company_domain, "fa-line-chart"),
                self._card("Müşteriler", self._count("res.partner", [("is_company", "=", True), ("customer_rank", ">", 0)]), "res.partner", [("is_company", "=", True), ("customer_rank", ">", 0)], "fa-users"),
                self._card("Bekleyen siparişler", self._count("sale.order", company_domain + [("state", "in", ["draft", "sent"])]), "sale.order", company_domain + [("state", "in", ["draft", "sent"])], "fa-clock-o"),
                self._card("Onaylı siparişler", self._count("sale.order", company_domain + [("state", "in", ["sale", "done"])]), "sale.order", company_domain + [("state", "in", ["sale", "done"])], "fa-check"),
                self._card("Devam eden üretimler", self._count("mrp.production", company_domain + [("state", "not in", ["done", "cancel"])]), "mrp.production", company_domain + [("state", "not in", ["done", "cancel"])], "fa-cogs"),
                self._card("Tamamlanan üretimler", self._count("mrp.production", company_domain + [("state", "=", "done")]), "mrp.production", company_domain + [("state", "=", "done")], "fa-industry"),
                self._card("Depodaki miktar", self._sum("stock.quant", "quantity", [("location_id.usage", "=", "internal"), ("company_id", "=", company.id)]), "stock.quant", [("location_id.usage", "=", "internal")], "fa-cubes"),
                self._card("Bekleyen sevkiyatlar", self._count("stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "not in", ["done", "cancel"])]), "stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "not in", ["done", "cancel"])], "fa-truck"),
                self._card("Tamamlanan sevkiyatlar", self._count("stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "=", "done")]), "stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "=", "done")], "fa-check-square-o"),
                self._card("CRM fırsatları", self._count("crm.lead", [("type", "=", "opportunity"), ("active", "=", True)]), "crm.lead", [("type", "=", "opportunity"), ("active", "=", True)], "fa-bullseye"),
                self._card("Çalışanlar", self._count("hr.employee", [("company_id", "=", company.id), ("active", "=", True), ("user_id.login", "!=", "admin")]), "hr.employee", [("company_id", "=", company.id), ("active", "=", True), ("user_id.login", "!=", "admin")], "fa-users"),
                self._card("Departmanlar", self._count("hr.department", company_domain), "hr.department", company_domain, "fa-sitemap"),
            ])
            # Reorder rules are optional in a clean database; show zero if none exist.
            if "stock.warehouse.orderpoint" in self.env.registry.models:
                points = self.env["stock.warehouse.orderpoint"].search([("company_id", "=", company.id), ("active", "=", True)])
                cards.insert(7, self._card("Kritik stok", sum(1 for point in points if point.product_id.qty_available <= point.product_min_qty), "stock.warehouse.orderpoint", [("company_id", "=", company.id), ("active", "=", True)], "fa-exclamation-triangle"))
            for label, model in [("CRM", "crm.lead"), ("Satış", "sale.order"), ("Satın Alma", "purchase.order"), ("Üretim", "mrp.production"), ("Envanter", "stock.picking"), ("İnsan Kaynakları", "hr.employee"), ("Kişiler", "res.partner")]:
                shortcut(label, model)
            shortcut("Raporlama Panoları", "", action_xmlid="spreadsheet_dashboard.ir_actions_dashboard_action")

        elif role == "hr_manager":
            for label, model, domain, icon in [
                ("Toplam çalışan", "hr.employee", [("company_id", "=", company.id)], "fa-users"),
                ("Aktif çalışan", "hr.employee", [("company_id", "=", company.id), ("active", "=", True)], "fa-user"),
                ("Departman", "hr.department", company_domain, "fa-sitemap"),
                ("İş pozisyonu", "hr.job", company_domain, "fa-briefcase"),
            ]:
                add(label, model, domain, icon)
            if "hr.leave" in self.env.registry.models:
                add("İzin kayıtları", "hr.leave", company_domain, "fa-calendar")
            for label, model in [("Çalışanlar", "hr.employee"), ("Departmanlar", "hr.department"), ("İş Pozisyonları", "hr.job")]:
                shortcut(label, model)

        elif role == "mrp_manager":
            for label, model, domain, icon in [
                ("Üretim emirleri", "mrp.production", company_domain, "fa-industry"),
                ("Bekleyen üretimler", "mrp.production", company_domain + [("state", "in", ["draft", "confirmed", "planned"])] , "fa-clock-o"),
                ("Devam eden üretimler", "mrp.production", company_domain + [("state", "in", ["progress", "to_close"])] , "fa-cogs"),
                ("Tamamlanan üretimler", "mrp.production", company_domain + [("state", "=", "done")], "fa-check"),
                ("Ürün ağaçları", "mrp.bom", [], "fa-sitemap"),
                ("İş merkezleri", "mrp.workcenter", [], "fa-wrench"),
                ("İş emirleri", "mrp.workorder", company_domain, "fa-tasks"),
                ("Hammadde hareketleri", "stock.move", [("raw_material_production_id", "!=", False), ("company_id", "=", company.id)], "fa-cubes"),
            ]:
                add(label, model, domain, icon)
            for label, model in [("Üretim Emirleri", "mrp.production"), ("Ürün Ağaçları", "mrp.bom"), ("İş Merkezleri", "mrp.workcenter"), ("İş Emirleri", "mrp.workorder")]:
                shortcut(label, model)

        elif role == "sales_manager":
            add("Toplam satış", "sale.order", company_domain + [("state", "in", ["sale", "done"])], "fa-line-chart")
            cards[-1]["value"] = self._sum("sale.order", "amount_total", company_domain + [("state", "in", ["sale", "done"])])
            for label, model, domain, icon in [
                ("Bekleyen teklifler", "sale.order", company_domain + [("state", "in", ["draft", "sent"])] , "fa-clock-o"),
                ("Onaylanan siparişler", "sale.order", company_domain + [("state", "=", "sale")], "fa-check"),
                ("Tamamlanan siparişler", "sale.order", company_domain + [("state", "=", "done")], "fa-check-square-o"),
                ("Satış fırsatları", "crm.lead", [("type", "=", "opportunity"), ("active", "=", True)], "fa-bullseye"),
                ("Müşteriler", "res.partner", [("is_company", "=", True), ("customer_rank", ">", 0)], "fa-users"),
                ("Satış ekibi", "crm.team", [], "fa-users"),
                ("Aktiviteler", "mail.activity", [("user_id", "=", user.id), ("res_model", "in", ["crm.lead", "sale.order"])], "fa-bell"),
            ]:
                add(label, model, domain, icon)
            for label, model in [("Fırsatlar", "crm.lead"), ("Teklifler ve Siparişler", "sale.order"), ("Müşteriler", "res.partner"), ("Satış Ekibi", "crm.team")]:
                shortcut(label, model)
            shortcut("Satış Performans Raporları", "", action_xmlid="spreadsheet_dashboard.ir_actions_dashboard_action")

        elif role == "stock_manager":
            raw_products = self.env["mrp.bom.line"].search([]).mapped("product_id")
            finished_products = self.env["mrp.bom"].search([]).mapped("product_tmpl_id").mapped("product_variant_ids")
            add("Toplam stok miktarı", "stock.quant", [("location_id.usage", "=", "internal"), ("company_id", "=", company.id)], "fa-cubes")
            cards[-1]["value"] = self._sum("stock.quant", "quantity", [("location_id.usage", "=", "internal"), ("company_id", "=", company.id)])
            for label, model, domain, icon in [
                ("Hammadde ürünleri", "product.product", [("id", "in", raw_products.ids)], "fa-cube"),
                ("Mamuller", "product.product", [("id", "in", finished_products.ids)], "fa-cubes"),
                ("Gelen ürünler", "stock.picking", company_domain + [("picking_type_code", "=", "incoming"), ("state", "not in", ["done", "cancel"])], "fa-sign-in"),
                ("Giden ürünler", "stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "not in", ["done", "cancel"])], "fa-sign-out"),
                ("Depo transferleri", "stock.picking", company_domain + [("picking_type_code", "=", "internal"), ("state", "not in", ["done", "cancel"])], "fa-exchange"),
                ("Bekleyen sevkiyatlar", "stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "not in", ["done", "cancel"])], "fa-truck"),
                ("Tamamlanan sevkiyatlar", "stock.picking", company_domain + [("picking_type_code", "=", "outgoing"), ("state", "=", "done")], "fa-check"),
                ("Stok hareketleri", "stock.move", company_domain, "fa-history"),
            ]:
                add(label, model, domain, icon)
            if "stock.warehouse.orderpoint" in self.env.registry.models:
                points = self.env["stock.warehouse.orderpoint"].search([("company_id", "=", company.id), ("active", "=", True)])
                cards.insert(3, self._card("Kritik stok", sum(1 for point in points if point.product_id.qty_available <= point.product_min_qty), "stock.warehouse.orderpoint", [("company_id", "=", company.id), ("active", "=", True)], "fa-exclamation-triangle"))
            for label, model in [("Operasyonlar", "stock.picking"), ("Ürünler", "product.product"), ("Stok Hareketleri", "stock.move")]:
                shortcut(label, model)

        elif role == "purchase_user":
            for label, model, domain, icon in [
                ("Tedarikçiler", "res.partner", [("supplier_rank", ">", 0)], "fa-truck"),
                ("Satın alma talepleri", "purchase.order", company_domain + [("state", "in", ["draft", "sent"])] , "fa-file-text-o"),
                ("Bekleyen satın alma", "purchase.order", company_domain + [("state", "in", ["draft", "sent", "to approve"])] , "fa-clock-o"),
                ("Onaylanan satın alma", "purchase.order", company_domain + [("state", "=", "purchase")], "fa-check"),
                ("Satın alma geçmişi", "purchase.order", company_domain, "fa-history"),
                ("Hammadde ihtiyaçları", "stock.warehouse.orderpoint", [("company_id", "=", company.id), ("active", "=", True)], "fa-cubes"),
                ("Stok miktarları", "stock.quant", [("location_id.usage", "=", "internal"), ("company_id", "=", company.id)], "fa-cubes"),
            ]:
                add(label, model, domain, icon)
            for label, model in [("Satın Alma", "purchase.order"), ("Tedarikçiler", "res.partner"), ("Stok Miktarları", "stock.quant")]:
                shortcut(label, model)

        elif role == "mrp_operator":
            assigned_workorders = [("nova_assigned_user_id", "=", user.id)]
            assigned_productions = [("workorder_ids.nova_assigned_user_id", "=", user.id)]
            for label, model, domain, icon in [
                ("Atanmış üretim emirleri", "mrp.production", assigned_productions, "fa-industry"),
                ("Bekleyen işler", "mrp.workorder", assigned_workorders + [("state", "in", ["pending", "ready"])], "fa-clock-o"),
                ("Devam eden işler", "mrp.workorder", assigned_workorders + [("state", "=", "progress")], "fa-cogs"),
                ("Tamamlanan işler", "mrp.workorder", assigned_workorders + [("state", "=", "done")], "fa-check"),
                ("Üretim talimatları", "mrp.workorder", assigned_workorders + [("operation_note", "!=", False)], "fa-list-ol"),
                ("Kullanılacak malzemeler", "stock.move", [("raw_material_production_id.workorder_ids.nova_assigned_user_id", "=", user.id), ("company_id", "=", company.id)], "fa-cubes"),
            ]:
                add(label, model, domain, icon)
            for label, model, domain in [
                ("İş Emirlerim", "mrp.workorder", assigned_workorders),
                ("Üretim Emirlerim", "mrp.production", assigned_productions),
            ]:
                shortcut(label, model, domain)

        elif role == "stock_operator":
            assigned = [("user_id", "=", user.id), ("company_id", "=", company.id)]
            for label, model, domain, icon in [
                ("Atanmış depo işlemleri", "stock.picking", assigned, "fa-tasks"),
                ("Gelen ürünler", "stock.picking", assigned + [("picking_type_code", "=", "incoming")], "fa-sign-in"),
                ("Giden ürünler", "stock.picking", assigned + [("picking_type_code", "=", "outgoing")], "fa-sign-out"),
                ("Hazırlanacak sevkiyatlar", "stock.picking", assigned + [("picking_type_code", "=", "outgoing"), ("state", "not in", ["done", "cancel"])], "fa-truck"),
                ("Tamamlanan teslimatlar", "stock.picking", assigned + [("picking_type_code", "=", "outgoing"), ("state", "=", "done")], "fa-check"),
            ]:
                add(label, model, domain, icon)
            shortcut("Atanmış Operasyonlar", "stock.picking", assigned)
            shortcut("Stok Miktarları", "stock.quant", [("location_id.usage", "=", "internal")])

        elif role == "salesperson":
            own_leads = [("user_id", "=", user.id), ("active", "=", True)]
            own_orders = [("user_id", "=", user.id), ("company_id", "=", company.id)]
            for label, model, domain, icon in [
                ("Kendi fırsatlarım", "crm.lead", own_leads, "fa-bullseye"),
                ("Müşterilerim", "res.partner", [("user_id", "=", user.id), ("customer_rank", ">", 0)], "fa-users"),
                ("Aktivitelerim", "mail.activity", [("user_id", "=", user.id), ("res_model", "in", ["crm.lead", "sale.order"])], "fa-bell"),
                ("Tekliflerim", "sale.order", own_orders + [("state", "in", ["draft", "sent"])], "fa-file-text-o"),
                ("Siparişlerim", "sale.order", own_orders + [("state", "in", ["sale", "done"])], "fa-shopping-cart"),
            ]:
                add(label, model, domain, icon)
            for label, model, domain in [
                ("CRM Fırsatlarım", "crm.lead", own_leads),
                ("Satış Siparişlerim", "sale.order", own_orders),
                ("Müşterilerim", "res.partner", [("user_id", "=", user.id)]),
            ]:
                shortcut(label, model, domain)

        return {
            "role": role,
            "name": user.name,
            "company": company.name,
            "currency_symbol": company.currency_id.symbol,
            "cards": cards,
            "shortcuts": shortcuts,
        }
