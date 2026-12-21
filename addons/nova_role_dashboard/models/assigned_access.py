from odoo import api, fields, models
from odoo.exceptions import AccessError
from odoo.osv import expression


def _has_nova_group(env, xmlid):
    module, name = xmlid.split(".", 1)
    env.cr.execute(
        """SELECT 1
             FROM res_groups_users_rel rel
             JOIN ir_model_data data
               ON data.model = 'res.groups' AND data.res_id = rel.gid
            WHERE rel.uid = %s AND data.module = %s AND data.name = %s
            LIMIT 1""",
        [env.uid, module, name],
    )
    return bool(env.cr.fetchone())


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def _nova_is_operator(self):
        return (
            not self.env.su
            and _has_nova_group(self.env, "nova_role_dashboard.group_nova_mrp_operator")
        )

    def _nova_is_non_mrp_role(self):
        return (
            not self.env.su
            and (
                _has_nova_group(self.env, "nova_role_dashboard.group_nova_stock_operator")
                or _has_nova_group(self.env, "nova_role_dashboard.group_nova_salesperson")
            )
        )

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        if self._nova_is_operator():
            domain = expression.AND([domain, [("workorder_ids.nova_assigned_user_id", "=", self.env.uid)]])
        elif self._nova_is_non_mrp_role():
            domain = expression.AND([domain, [("id", "=", 0)]])
        return super()._search(domain, offset=offset, limit=limit, order=order)

    @api.model
    def check_access_rights(self, operation, raise_exception=True):
        allowed = super().check_access_rights(operation, raise_exception=raise_exception)
        if self._nova_is_non_mrp_role() and operation == "read":
            if raise_exception:
                raise AccessError("Bu Nova rolünün üretim emirlerine erişimi yoktur.")
            return False
        if self._nova_is_operator() and operation in {"create", "unlink"}:
            if raise_exception:
                raise AccessError("Üretim personeli yalnızca kendisine atanmış üretim işlerini yürütebilir.")
            return False
        return allowed

    def check_access_rule(self, operation):
        result = super().check_access_rule(operation)
        if self._nova_is_non_mrp_role() and operation == "read" and self:
            raise AccessError("Bu Nova rolünün üretim emirlerine erişimi yoktur.")
        if self._nova_is_operator() and operation in {"read", "write", "unlink"}:
            outside = self.sudo().filtered(
                lambda order: self.env["mrp.workorder"].sudo().search_count([
                    ("production_id", "=", order.id),
                    ("nova_assigned_user_id", "=", self.env.uid),
                ]) == 0
            )
            if outside:
                raise AccessError("Bu üretim emri başka bir çalışana atanmış.")
        return result

    def write(self, values):
        if self._nova_is_operator() and set(values) - {"date_start"}:
            raise AccessError("Üretim personeli üretim yapılandırmasını değiştiremez.")
        return super().write(values)


class MrpWorkorder(models.Model):
    _inherit = "mrp.workorder"

    nova_assigned_user_id = fields.Many2one(
        "res.users", string="Atanmış Üretim Personeli", index=True, copy=False,
        help="İş emrinden sorumlu Nova üretim personeli.",
    )

    def _nova_is_operator(self):
        return (
            not self.env.su
            and _has_nova_group(self.env, "nova_role_dashboard.group_nova_mrp_operator")
        )

    @api.model_create_multi
    def create(self, values_list):
        for values in values_list:
            if values.get("nova_assigned_user_id") or not values.get("production_id"):
                continue
            production = self.env["mrp.production"].sudo().browse(values["production_id"])
            assignee = production.user_id
            if assignee and assignee.has_group("nova_role_dashboard.group_nova_mrp_operator"):
                values["nova_assigned_user_id"] = assignee.id
        return super().create(values_list)

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        if self._nova_is_operator():
            domain = expression.AND([domain, [("nova_assigned_user_id", "=", self.env.uid)]])
        return super()._search(domain, offset=offset, limit=limit, order=order)

    @api.model
    def check_access_rights(self, operation, raise_exception=True):
        allowed = super().check_access_rights(operation, raise_exception=raise_exception)
        if self._nova_is_operator() and operation in {"create", "unlink"}:
            if raise_exception:
                raise AccessError("Üretim personeli iş emri oluşturamaz veya silemez.")
            return False
        return allowed

    def check_access_rule(self, operation):
        result = super().check_access_rule(operation)
        if self._nova_is_operator() and operation in {"read", "write", "unlink"}:
            outside = self.sudo().filtered(lambda workorder: workorder.nova_assigned_user_id != self.env.user)
            if outside:
                raise AccessError("Bu iş emri başka bir çalışana atanmış üretime bağlı.")
        return result

    def write(self, values):
        operation_fields = {
            "state", "date_start", "date_finished", "qty_producing",
            "qty_produced", "duration", "duration_percent", "costs_hour",
            "leave_id",
        }
        operation_fields.add("nova_assigned_user_id")
        if self._nova_is_operator() and "nova_assigned_user_id" in values:
            raise AccessError("Üretim personeli iş emri atamalarını değiştiremez.")
        if self._nova_is_operator() and set(values) - operation_fields:
            raise AccessError("Üretim personeli yalnız iş emrinin operasyon durumunu güncelleyebilir.")
        return super().write(values)


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _nova_is_operator(self):
        return (
            not self.env.su
            and _has_nova_group(self.env, "nova_role_dashboard.group_nova_stock_operator")
        )

    def _nova_is_mrp_operator(self):
        return (
            not self.env.su
            and _has_nova_group(self.env, "nova_role_dashboard.group_nova_mrp_operator")
        )

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        if self._nova_is_operator():
            domain = expression.AND([domain, [("user_id", "=", self.env.uid)]])
        return super()._search(domain, offset=offset, limit=limit, order=order)

    @api.model
    def check_access_rights(self, operation, raise_exception=True):
        allowed = super().check_access_rights(operation, raise_exception=raise_exception)
        if self._nova_is_mrp_operator():
            if raise_exception:
                raise AccessError("Üretim personelinin depo transferlerine erişimi yoktur.")
            return False
        if self._nova_is_operator() and operation in {"create", "unlink"}:
            if raise_exception:
                raise AccessError("Depo personeli yalnızca atanmış transferleri işler; yeni transfer oluşturamaz veya silemez.")
            return False
        return allowed

    def check_access_rule(self, operation):
        result = super().check_access_rule(operation)
        if self._nova_is_operator() and operation in {"read", "write", "unlink"}:
            outside = self.sudo().filtered(lambda picking: picking.user_id != self.env.user)
            if outside:
                raise AccessError("Bu depo işlemi başka bir çalışana atanmış.")
        return result

    def write(self, values):
        protected = {"picking_type_id", "company_id", "location_id", "location_dest_id", "partner_id"}
        if self._nova_is_operator() and set(values) & protected:
            raise AccessError("Depo personeli depo yapılandırmasını veya transfer yönünü değiştiremez.")
        if self._nova_is_operator() and "user_id" in values and values["user_id"] != self.env.uid:
            raise AccessError("Depo personeli atamayı başka kullanıcıya aktaramaz.")
        return super().write(values)


class ResPartner(models.Model):
    _inherit = "res.partner"

    def _nova_is_salesperson(self):
        return (
            not self.env.su
            and _has_nova_group(self.env, "nova_role_dashboard.group_nova_salesperson")
        )

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        if self._nova_is_salesperson():
            domain = expression.AND([domain, [("user_id", "=", self.env.uid)]])
        return super()._search(domain, offset=offset, limit=limit, order=order)

    @api.model_create_multi
    def create(self, values_list):
        if self._nova_is_salesperson():
            values_list = [
                {**values, "user_id": self.env.uid}
                for values in values_list
            ]
        return super().create(values_list)

    def write(self, values):
        if self._nova_is_salesperson() and "user_id" in values and values["user_id"] != self.env.uid:
            raise AccessError("Satış personeli müşteri sorumluluğunu başka kullanıcıya aktaramaz.")
        return super().write(values)

    def check_access_rule(self, operation):
        result = super().check_access_rule(operation)
        if self._nova_is_salesperson() and operation in {"read", "write", "unlink"}:
            outside = self.sudo().filtered(
                lambda partner: partner.user_id != self.env.user
            )
            if outside:
                raise AccessError("Satış personeli yalnız kendisine atanmış müşteri kayıtlarına erişebilir.")
        return result
