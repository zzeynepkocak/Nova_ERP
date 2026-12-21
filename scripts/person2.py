#!/usr/bin/env python3
"""Nova Mobilya ERP - 2. Kişi: Üretim ve Malzeme Yönetimi (Odoo 18 CE).

Kullanım (proje kökünde, Odoo çalışırken):
  python3 scripts/person2.py setup              # ürün, hammadde, stok, iş merkezi, BoM
  python3 scripts/person2.py produce            # satış siparişinin tetiklediği MO'yu yürüt
  python3 scripts/person2.py produce --standalone   # SO yoksa kendi MO'sunu oluştur (YALNIZCA test)
  python3 scripts/person2.py verify             # PASS/FAIL raporu

Yalnızca Odoo'nun XML-RPC (ORM) API'sini kullanır; SQL yok. Parola .env'den okunur.
"""
import os, sys, math, xmlrpc.client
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

common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common", allow_none=True)
UID = common.authenticate(DB, USER, env_password(), {})
if not UID:
    sys.exit("Odoo girişi başarısız (DB/kullanıcı/parola)")
models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)
PW = env_password()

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
    if not r:
        sys.exit(f"xmlid bulunamadı: {module}.{name}")
    return read("ir.model.data", r[:1], ["res_id"])[0]["res_id"]

# ---------------------------------------------------------------- veri
FINISHED = dict(code="NOVA-MASA-001", name="Nova Ahşap Çalışma Masası", price=4500.0)
RAW = [  # kod, ad, maliyet, stok, birim
    ("HM-001", "Ahşap tabla", 850.0, 100, "unit"),
    ("HM-002", "Metal masa ayağı", 250.0, 400, "unit"),
    ("HM-003", "Montaj vidası", 5.0, 2000, "unit"),
    ("HM-004", "Koruyucu vernik", 100.0, 100, "litre"),
    ("HM-005", "Ambalaj kutusu", 75.0, 100, "unit"),
]
BOM = [("HM-001", 1), ("HM-002", 4), ("HM-003", 16), ("HM-004", 0.25), ("HM-005", 1)]
# iş merkezi, kod, saatlik maliyet (TRY), operasyon adı, süre (dk/adet)
OPS = [
    ("Hazırlık İstasyonu", "WC-HAZ", 250.0, "Malzeme hazırlama", 10),
    ("Ahşap İşleme İstasyonu", "WC-YUZ", 300.0, "Ahşap yüzey işleme", 15),
    ("Montaj Hattı", "WC-MON", 300.0, "Montaj", 30),
    ("Vernik İstasyonu", "WC-VER", 280.0, "Vernikleme", 20),
    ("Kalite Kontrol İstasyonu", "WC-KAL", 250.0, "Son kontrol", 10),
    ("Ambalaj İstasyonu", "WC-AMB", 220.0, "Ambalajlama", 10),
]
STANDALONE_ORIGIN = "NOVA-P2-STANDALONE"

def product_id(code):
    r = search("product.product", [("default_code", "=", code)])
    return r[0] if r else None

def categ(name, parent):
    r = search("product.category", [("name", "=", name), ("parent_id", "=", parent)])
    return r[0] if r else create("product.category", {"name": name, "parent_id": parent})

# ---------------------------------------------------------------- setup
def setup():
    # Operasyon/iş emri özelliği (Community'de bulunan "Work Orders" ayarı)
    cfg = create("res.config.settings", {"group_mrp_routings": True})
    rpc("res.config.settings", "execute", [[cfg]])
    print("[ok] Work Orders (group_mrp_routings) etkin")

    # MTO rotası Odoo 18'de varsayılan olarak arşivlidir -> etkinleştir
    mto = xmlid("stock", "route_warehouse0_mto")
    manu = xmlid("mrp", "route_warehouse0_manufacture")
    write("stock.route", [mto], {"active": True})
    print("[ok] MTO rotası etkin")

    all_cat = search("product.category", [("parent_id", "=", False)], limit=1)[0]
    nova = categ("Nova Mobilya", all_cat)
    c_raw, c_fin = categ("Hammadde", nova), categ("Mamul", nova)

    wh = read("stock.warehouse", search("stock.warehouse", [], limit=1), ["lot_stock_id"])[0]
    stock_loc = wh["lot_stock_id"][0]
    uom = {"unit": xmlid("uom", "product_uom_unit"), "litre": xmlid("uom", "product_uom_litre")}

    # hammaddeler
    for code, name, cost, qty, u in RAW:
        if product_id(code):
            print(f"[=] {code} mevcut")
            continue
        create("product.template", dict(
            name=name, default_code=code, type="consu", is_storable=True,
            categ_id=c_raw, uom_id=uom[u], uom_po_id=uom[u], standard_price=cost,
            list_price=0.0, sale_ok=False, purchase_ok=True))
        print(f"[+] {code} {name}")

    # mamul: MTO + Manufacture
    if not product_id(FINISHED["code"]):
        create("product.template", dict(
            name=FINISHED["name"], default_code=FINISHED["code"], type="consu",
            is_storable=True, categ_id=c_fin, uom_id=uom["unit"], uom_po_id=uom["unit"],
            list_price=FINISHED["price"], sale_ok=True, purchase_ok=False,
            route_ids=[(6, 0, [mto, manu])]))
        print("[+] mamul ürün")
    else:
        print("[=] mamul ürün mevcut")

    # başlangıç stokları (Odoo stok sayımı -> action_apply_inventory)
    for code, name, cost, qty, u in RAW:
        pid = product_id(code)
        done = search("stock.move", [("product_id", "=", pid), ("is_inventory", "=", True), ("state", "=", "done")])
        if done:
            print(f"[=] {code} başlangıç stoğu zaten girilmiş")
            continue
        q = create("stock.quant", {"product_id": pid, "location_id": stock_loc, "inventory_quantity": qty},
                   context={"inventory_mode": True})
        rpc("stock.quant", "action_apply_inventory", [[q]])
        print(f"[+] {code} stok girişi: {qty}")

    # iş merkezleri
    wc_ids = {}
    for wname, wcode, cph, opname, mins in OPS:
        r = search("mrp.workcenter", [("code", "=", wcode)])
        wc_ids[wcode] = r[0] if r else create("mrp.workcenter", {
            "name": wname, "code": wcode, "costs_hour": cph, "time_efficiency": 100.0})
    print("[ok] 6 iş merkezi")

    # ürün ağacı + operasyonlar
    tmpl = read("product.product", [product_id(FINISHED["code"])], ["product_tmpl_id"])[0]["product_tmpl_id"][0]
    if search("mrp.bom", [("product_tmpl_id", "=", tmpl), ("code", "=", "NOVA-BOM-001")]):
        print("[=] BoM mevcut")
    else:
        lines = []
        for code, qty in BOM:
            pid = product_id(code)
            u = read("product.product", [pid], ["uom_id"])[0]["uom_id"][0]
            lines.append((0, 0, {"product_id": pid, "product_qty": qty, "product_uom_id": u}))
        ops = [(0, 0, {"name": opname, "workcenter_id": wc_ids[wcode], "sequence": 10 * (i + 1),
                       "time_mode": "manual", "time_cycle_manual": float(mins)})
               for i, (_, wcode, _, opname, mins) in enumerate(OPS)]
        create("mrp.bom", {"product_tmpl_id": tmpl, "product_qty": 1.0, "type": "normal",
                           "code": "NOVA-BOM-001", "bom_line_ids": lines, "operation_ids": ops})
        print("[+] BoM + 6 operasyon")

    # mamul standart maliyeti = malzeme maliyeti (işçilik iş merkezlerinden ayrıca hesaplanır)
    mat = sum(c * dict(BOM)[code] for code, _, c, _, _ in RAW)
    write("product.template", [tmpl], {"standard_price": mat})
    print(f"[ok] mamul standart maliyet (malzeme) = {mat:.2f} TRY")

# ---------------------------------------------------------------- produce
def find_mos(standalone):
    pid = product_id(FINISHED["code"])
    mos = search("mrp.production", [("product_id", "=", pid), ("state", "!=", "cancel"),
                                    ("origin", "!=", STANDALONE_ORIGIN)])
    if mos:
        return mos
    if not standalone:
        sys.exit("Satış siparişinden doğan MO yok. 3. kişi SO'yu onaylasın (MTO) ya da --standalone kullanın.")
    mo = search("mrp.production", [("origin", "=", STANDALONE_ORIGIN), ("state", "!=", "cancel")])
    if mo:
        return mo
    bom = search("mrp.bom", [("code", "=", "NOVA-BOM-001")])[0]
    return [create("mrp.production", {"product_id": pid, "product_qty": 10.0, "bom_id": bom,
                                      "origin": STANDALONE_ORIGIN})]

def produce(standalone=False):
    for mo in find_mos(standalone):
        d = read("mrp.production", [mo], ["name", "state", "product_qty"])[0]
        print(f"MO {d['name']} durum={d['state']} miktar={d['product_qty']}")
        if d["state"] == "done":
            print("  [=] zaten tamamlanmış"); continue
        if d["state"] == "draft":
            rpc("mrp.production", "action_confirm", [[mo]])
        rpc("mrp.production", "action_assign", [[mo]])
        raw = read("stock.move", read("mrp.production", [mo], ["move_raw_ids"])[0]["move_raw_ids"],
                   ["product_id", "product_uom_qty", "quantity", "state"])
        for m in raw:
            if m["quantity"] + 1e-9 < m["product_uom_qty"]:
                sys.exit(f"  [HATA] rezervasyon eksik: {m['product_id'][1]} {m['quantity']}/{m['product_uom_qty']}")
        print("  [ok] malzemeler rezerve edildi")
        # iş emirleri (sıraya göre)
        for wo in read("mrp.workorder", search("mrp.workorder", [("production_id", "=", mo)], order="id"),
                       ["name", "state"]):
            if wo["state"] != "done":
                rpc("mrp.workorder", "button_start", [[wo["id"]]])
                rpc("mrp.workorder", "button_finish", [[wo["id"]]])
            print(f"  [ok] iş emri: {wo['name']}")
        # tüketim + üretim miktarı, ardından tamamla
        write("mrp.production", [mo], {"qty_producing": d["product_qty"]})
        for m in raw:
            write("stock.move", [m["id"]], {"quantity": m["product_uom_qty"], "picked": True})
        fin = read("mrp.production", [mo], ["move_finished_ids"])[0]["move_finished_ids"]
        write("stock.move", fin, {"quantity": d["product_qty"], "picked": True})
        res = rpc("mrp.production", "button_mark_done", [[mo]],
                  context={"skip_immediate": True, "skip_consumption": True, "skip_backorder": True})
        if isinstance(res, dict):
            print("  [UYARI] sihirbaz döndü:", res.get("res_model"), "- arayüzden onaylayın")
        print("  durum:", read("mrp.production", [mo], ["state"])[0]["state"])

# ---------------------------------------------------------------- verify
def qty_available(pid):
    return read("product.product", [pid], ["qty_available"])[0]["qty_available"]

def verify():
    res = []
    def chk(name, ok, extra=""):
        res.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name} {extra}")
    fin = product_id(FINISHED["code"])
    chk("Ana ürün mevcut", bool(fin))
    chk("5 hammadde mevcut", all(product_id(c[0]) for c in RAW))
    bom = search("mrp.bom", [("code", "=", "NOVA-BOM-001")])
    chk("BoM mevcut", len(bom) == 1)
    if bom:
        b = read("mrp.bom", bom, ["bom_line_ids", "operation_ids"])[0]
        lines = {read("product.product", [l["product_id"][0]], ["default_code"])[0]["default_code"]: l["product_qty"]
                 for l in read("mrp.bom.line", b["bom_line_ids"], ["product_id", "product_qty"])}
        chk("BoM satırları doğru", lines == dict(BOM), str(lines))
        chk("6 operasyon", len(b["operation_ids"]) == 6)
    if fin:
        r = read("product.product", [fin], ["route_ids"])[0]
        chk("Mamul rotaları MTO+Manufacture", len(r["route_ids"]) >= 2)
    mos = search("mrp.production", [("product_id", "=", fin), ("state", "=", "done")]) if fin else []
    chk("Tamamlanmış üretim emri", len(mos) >= 1, f"({len(mos)})")
    if len(mos) == 1:
        mo = read("mrp.production", mos, ["qty_produced", "workorder_ids", "move_raw_ids", "origin"])[0]
        chk("Üretilen miktar 10", mo["qty_produced"] == 10.0)
        cons = {}
        for m in read("stock.move", mo["move_raw_ids"], ["product_id", "quantity", "state"]):
            code = read("product.product", [m["product_id"][0]], ["default_code"])[0]["default_code"]
            cons[code] = cons.get(code, 0) + m["quantity"]
        exp = {c: q * 10 for c, q in BOM}
        chk("Hammadde tüketimleri doğru", cons == exp, str(cons))
        wos = read("mrp.workorder", mo["workorder_ids"], ["state", "duration", "workcenter_id"])
        chk("Tüm iş emirleri done", all(w["state"] == "done" for w in wos))
        cost = 0.0
        for w in wos:
            cph = read("mrp.workcenter", [w["workcenter_id"][0]], ["costs_hour"])[0]["costs_hour"]
            cost += w["duration"] / 60 * cph
        print(f"INFO  Gerçekleşen işçilik/iş merkezi maliyeti ≈ {cost:.2f} TRY")
        if mo["origin"] == STANDALONE_ORIGIN:
            print("UYARI  Bu MO standalone testtir; ana senaryoda kullanmayın.")
    # stoklar: başlangıç - tüketim; mamul = üretilen - teslim edilen
    expected = {c: s - 10 * dict(BOM)[c] if len(mos) == 1 else None for c, _, _, s, _ in RAW}
    for c, e in expected.items():
        if e is not None:
            chk(f"Stok {c} = {e}", abs(qty_available(product_id(c)) - e) < 1e-6, f"(gerçek {qty_available(product_id(c))})")
    if fin:
        print(f"INFO  Mamul stoğu = {qty_available(fin)} (teslimat öncesi 10, sonrası 0 beklenir)")
    sys.exit(0 if all(res) else 1)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"setup": setup, "produce": lambda: produce("--standalone" in sys.argv), "verify": verify}.get(
        cmd, lambda: sys.exit(__doc__))()
