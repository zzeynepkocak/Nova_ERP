/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

const ROLE_TITLES = {
    general_manager: "Genel Müdür",
    hr_manager: "İnsan Kaynakları Yöneticisi",
    mrp_manager: "Üretim Yöneticisi",
    sales_manager: "Satış Yöneticisi",
    stock_manager: "Depo Yöneticisi",
    purchase_user: "Satın Alma Sorumlusu",
    mrp_operator: "Üretim Personeli",
    stock_operator: "Depo Personeli",
    salesperson: "Satış Personeli",
};

export class NovaRoleDashboard extends Component {
    static template = "nova_role_dashboard.Main";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({ loading: true, error: null, data: null });
        onWillStart(async () => {
            try {
                this.state.data = await this.orm.call(
                    "nova.role.dashboard",
                    "get_dashboard_data",
                    []
                );
            } catch (error) {
                this.state.error = error.message || "Çalışma alanı yüklenemedi.";
            } finally {
                this.state.loading = false;
            }
        });
    }

    get roleTitle() {
        return ROLE_TITLES[this.state.data?.role] || "Nova Çalışma Alanı";
    }

    formatValue(card) {
        if (!card.available) {
            return "—";
        }
        const value = Number(card.value || 0);
        const formatted = new Intl.NumberFormat("tr-TR", {
            maximumFractionDigits: card.model === "stock.quant" ? 2 : 0,
        }).format(value);
        if (card.label === "Toplam satış" && this.state.data?.currency_symbol) {
            return `${formatted} ${this.state.data.currency_symbol}`;
        }
        return formatted;
    }

    openModel(item) {
        if (item.action_xmlid) {
            return this.action.doAction(item.action_xmlid);
        }
        return this.action.doAction({
            type: "ir.actions.act_window",
            name: item.label,
            res_model: item.model,
            views: [[false, "list"], [false, "form"]],
            domain: item.domain || [],
            target: "current",
        });
    }
}

registry.category("actions").add("nova_role_dashboard.main", NovaRoleDashboard);
