#!/usr/bin/env python3
"""Nova Mobilya ERP - 3. Kişi: CRM, Satış ve Sevkiyat (Odoo 18 CE, XML-RPC/ORM).

Sıra (proje kökünde):
  python3 scripts/person2.py setup     # önce ürün/BoM hazır olmalı
  python3 scripts/person3.py prepare   # müşteri, CRM aşamaları, fırsat, teklif
  python3 scripts/person3.py confirm   # teklifi onayla -> MTO ile MO + teslimat oluşur
  python3 scripts/person2.py produce   # üretimi tamamla
  python3 scripts/person3.py deliver   # teslimatı doğrula+tamamla, fırsatı kazanıldı yap
  python3 scripts/person3.py verify    # PASS/FAIL
Her komut tekrar çalıştırılabilir (idempotent).
"""
import os, sys, xmlrpc.client
from pathlib import Path

URL = os.environ.get("ODOO_URL", "http://localhost:8069")
DB = os.environ.get("ODOO_DB", "nova_mobilya")
USER = os.environ.get("ODOO_USER", "admin")

def env_password():
    if os.environ.get("ODOO_ADMIN_PASSWORD"):
        return os.environ["ODOO_ADMIN_PASSWORD"]
    for line in (Path(__file__).resolve().parent.parent / ".env").read_text().splitlines():
        if line.startswith("ODOO_ADMIN_PASSWORD="):
            return line.split("=", 1)[1].strip().strip('"\'')
    sys.exit(".env içinde ODOO_ADMIN_PASSWORD bulunamadı")

PW = env_password()
UID = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common", allow_none=True).authenticate(DB, USER, PW, {})
if not UID:
    sys.exit("Odoo girişi başarısız")
models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)

def rpc(model, method, args=None, **kw):
    try:
        return models.execute_kw(DB, UID, PW, model, method, args or [], kw)
    except xmlrpc.client.Fault as e:
        if "cannot marshal None" in e.faultString:
            return None
        raise
def search(model, domain, **kw): return rpc(model, "search", [domain], **kw)
def read(model, ids, fields): return rpc(model, "read", [ids], fields=fields)
def create(model, vals, **kw): return rpc(model, "create", [vals], **kw)
def write(model, ids, vals): return rpc(model, "write", [ids, vals])

def xmlid(module, name):
    r = search("ir.model.data", [("module", "=", module), ("name", "=", name)])
    return read("ir.model.data", r[:1], ["res_id"])[0]["res_id"] if r else None

CUSTOMER = "Atlas Teknoloji Ltd. Şti."
OPP = "Atlas Teknoloji Ofis Mobilyası Siparişi"
SO_REF = "NOVA-ATLAS-001"
PRODUCT = "NOVA-MASA-001"
STAGES = [("crm", "stage_lead1", "Yeni", 1, False), ("crm", "stage_lead2", "Nitelikli", 2, False),
          ("crm", "stage_lead3", "Teklif", 3, False), ("crm", "stage_lead4", "Kazanıldı", 4, True)]

def stage_id(name):
    return search("crm.stage", [("name", "=", name)], limit=1)[0]

def get_opp():
    r = search("crm.lead", [("name", "=", OPP), ("type", "=", "opportunity")])
    return r[0] if r else None

def get_so():
    r = search("sale.order", [("client_order_ref", "=", SO_REF)])
    return r[0] if r else None

def prepare():
    # CRM aşamaları: varsayılan 4 aşama yeniden adlandırılır (xmlid yoksa oluşturulur)
    for mod, nm, title, seq, won in STAGES:
        sid = xmlid(mod, nm)
        if sid:
            write("crm.stage", [sid], {"name": title, "sequence": seq})
        elif not search("crm.stage", [("name", "=", title)]):
            create("crm.stage", {"name": title, "sequence": seq, "is_won": won})
    print("[ok] CRM aşamaları: Yeni, Nitelikli, Teklif, Kazanıldı")

    # müşteri + yetkili
    cid = search("res.partner", [("name", "=", CUSTOMER), ("is_company", "=", True)])
    tr = xmlid("base", "tr")
    if cid:
        cid = cid[0]; print("[=] müşteri mevcut")
    else:
        cid = create("res.partner", {"name": CUSTOMER, "is_company": True, "company_type": "company",
                                     "city": "İstanbul", "country_id": tr,
                                     "email": "satin-alma@atlasteknoloji.example"})
        print("[+] müşteri firma")
    if not search("res.partner", [("name", "=", "Kerem Aksoy"), ("parent_id", "=", cid)]):
        create("res.partner", {"name": "Kerem Aksoy", "parent_id": cid, "type": "contact",
                               "email": "satin-alma@atlasteknoloji.example", "city": "İstanbul",
                               "country_id": tr, "function": "Satın Alma Yetkilisi"})
        print("[+] yetkili Kerem Aksoy")

    # fırsat: Yeni -> Nitelikli (gerçek aşama geçişi)
    oid = get_opp()
    if not oid:
        oid = create("crm.lead", {"name": OPP, "type": "opportunity", "partner_id": cid,
                                  "expected_revenue": 45000.0, "stage_id": stage_id("Yeni"),
                                  "description": "Talep: 10 adet Nova Ahşap Çalışma Masası"})
        print("[+] fırsat (Yeni)")
    st = read("crm.lead", [oid], ["stage_id"])[0]["stage_id"][1]
    if st == "Yeni":
        write("crm.lead", [oid], {"stage_id": stage_id("Nitelikli")}); print("[ok] fırsat -> Nitelikli")

    # teklif (fırsatla ilişkili)
    if not get_so():
        pid = search("product.product", [("default_code", "=", PRODUCT)])
        if not pid:
            sys.exit("Ürün yok: önce person2.py setup")
        create("sale.order", {"partner_id": cid, "opportunity_id": oid, "client_order_ref": SO_REF,
                              "order_line": [(0, 0, {"product_id": pid[0], "product_uom_qty": 10.0,
                                                     "price_unit": 4500.0})]})
        print("[+] teklif oluşturuldu")
    st = read("crm.lead", [oid], ["stage_id"])[0]["stage_id"][1]
    if st == "Nitelikli":
        write("crm.lead", [oid], {"stage_id": stage_id("Teklif")}); print("[ok] fırsat -> Teklif")
    so = read("sale.order", [get_so()], ["name", "state", "amount_untaxed", "amount_tax", "amount_total"])[0]
    print(f"    {so['name']} durum={so['state']} vergisiz={so['amount_untaxed']} KDV={so['amount_tax']} toplam={so['amount_total']}")
    if so["amount_tax"] == 0:
        print("[UYARI] Vergi 0: şirkette Türkiye hesap planı/KDV yok. Rapora aynen yazın ya da onay verirseniz l10n_tr kurulur.")

def confirm():
    so = get_so()
    if not so:
        sys.exit("Önce prepare")
    d = read("sale.order", [so], ["name", "state"])[0]
    if d["state"] in ("draft", "sent"):
        rpc("sale.order", "action_confirm", [[so]]); print("[ok] sipariş onaylandı")
    else:
        print("[=] sipariş zaten onaylı")
    show_links(so)

def show_links(so):
    name = read("sale.order", [so], ["name"])[0]["name"]
    mos = read("mrp.production", search("mrp.production", [("origin", "=", name)]), ["name", "state", "product_qty"])
    picks = read("stock.picking", search("stock.picking", [("origin", "=", name)]), ["name", "state", "picking_type_code"])
    print("    MO:", [(m["name"], m["state"], m["product_qty"]) for m in mos] or "YOK (MTO rotası çalışmadı!)")
    print("    Teslimat/Pick:", [(p["name"], p["state"]) for p in picks])

def deliver():
    so = get_so()
    d = read("sale.order", [so], ["name", "state", "picking_ids"])[0]
    if d["state"] != "sale":
        sys.exit("Sipariş onaylı değil")
    mos = read("mrp.production", search("mrp.production", [("origin", "=", d["name"]), ("state", "=", "done")]), ["name", "state"])
    if not mos or any(m["state"] != "done" for m in mos):
        sys.exit(f"Üretim tamamlanmadan sevkiyat yapılamaz: {mos}")
    outs = [p for p in read("stock.picking", d["picking_ids"], ["name", "state", "picking_type_code", "move_ids"])
            if p["picking_type_code"] == "outgoing"]
    if not outs:
        sys.exit("Teslimat emri yok")
    for p in outs:
        if p["state"] == "done":
            print(f"[=] {p['name']} zaten tamamlanmış"); continue
        rpc("stock.picking", "action_assign", [[p["id"]]])
        for m in read("stock.move", p["move_ids"], ["product_uom_qty", "quantity"]):
            if m["quantity"] + 1e-9 < m["product_uom_qty"]:
                sys.exit(f"Rezervasyon eksik: {m}")
            write("stock.move", [m["id"]], {"picked": True})
        r = rpc("stock.picking", "button_validate", [[p["id"]]],
                context={"skip_backorder": True, "skip_sms": True, "skip_immediate": True})
        if isinstance(r, dict):
            print("[UYARI] sihirbaz döndü:", r.get("res_model"), "- arayüzden onaylayın")
        print(f"[ok] {p['name']} ->", read("stock.picking", [p["id"]], ["state"])[0]["state"])
    oid = get_opp()
    if not read("crm.stage", [read("crm.lead", [oid], ["stage_id"])[0]["stage_id"][0]], ["is_won"])[0]["is_won"]:
        rpc("crm.lead", "action_set_won", [[oid]]); print("[ok] fırsat Kazanıldı")

def verify():
    res = []
    def chk(n, ok, x=""):
        res.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {n} {x}")
    cust = search("res.partner", [("name", "=", CUSTOMER)])
    chk("Müşteri mevcut", len(cust) == 1)
    chk("Yetkili Kerem Aksoy", bool(search("res.partner", [("name", "=", "Kerem Aksoy")])))
    chk("4 CRM aşaması",
        all(search("crm.stage", [("name", "=", s[2])]) for s in STAGES))
    oid = get_opp()
    chk("CRM fırsatı mevcut", bool(oid))
    so = get_so()
    chk("Satış siparişi mevcut", bool(so))
    if so and oid:
        s = read("sale.order", [so], ["name", "state", "amount_untaxed", "amount_tax", "amount_total",
                                      "opportunity_id", "order_line", "picking_ids"])[0]
        chk("Sipariş onaylı", s["state"] == "sale", f"({s['state']})")
        chk("Vergi hariç 45.000", abs(s["amount_untaxed"] - 45000) < 0.01, f"({s['amount_untaxed']})")
        print(f"INFO  KDV={s['amount_tax']} vergi dahil={s['amount_total']}")
        chk("Sipariş<->fırsat bağlı", bool(s["opportunity_id"]) and s["opportunity_id"][0] == oid)
        ln = read("sale.order.line", s["order_line"], ["product_uom_qty", "qty_delivered", "price_unit"])[0]
        chk("Satır 10 x 4.500", ln["product_uom_qty"] == 10 and ln["price_unit"] == 4500)
        chk("Teslim edilen miktar 10", ln["qty_delivered"] == 10, f"({ln['qty_delivered']})")
        mos = read("mrp.production", search("mrp.production", [("origin", "=", s["name"]), ("state", "=", "done")]), ["state", "qty_produced"])
        chk("SO'ya bağlı MO tamamlandı (10)", len(mos) >= 1 and all(m["state"] == "done" for m in mos)
            and sum(m["qty_produced"] for m in mos) == 10)
        outs = [p for p in read("stock.picking", s["picking_ids"], ["state", "picking_type_code"])
                if p["picking_type_code"] == "outgoing"]
        chk("Teslimat tamamlandı", bool(outs) and all(p["state"] == "done" for p in outs))
        lead = read("crm.lead", [oid], ["stage_id", "probability"])[0]
        chk("Fırsat Kazanıldı", lead["stage_id"][1] == "Kazanıldı" and lead["probability"] == 100,
            f"({lead['stage_id'][1]}, %{lead['probability']})")
    pid = search("product.product", [("default_code", "=", PRODUCT)])
    if pid:
        q = read("product.product", pid, ["qty_available"])[0]["qty_available"]
        chk("Son mamul stoğu 0", q == 0, f"({q})")
    sys.exit(0 if all(res) else 1)

if __name__ == "__main__":
    {"prepare": prepare, "confirm": confirm, "deliver": deliver, "verify": verify}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
