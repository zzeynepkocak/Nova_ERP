#!/usr/bin/env python3
"""Authenticate all configured users and verify their personalized Odoo menu/dashboard.

Reads the ignored 0600 .nova-users.json locally. Never prints or persists credentials.
"""
import http.cookiejar
import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = os.environ.get("NOVA_ODOO_URL", "http://127.0.0.1:8069").rstrip("/")
DATABASE = os.environ.get("NOVA_ODOO_DB", "nova_mobilya")
ROLE_USERS = {
    "ahmet.yilmaz@novamobilya.example": ("Ahmet Yılmaz", "general_manager", "Genel Müdür Paneli"),
    "elif.kaya@novamobilya.example": ("Elif Kaya", "hr_manager", "İnsan Kaynakları Paneli"),
    "mehmet.demir@novamobilya.example": ("Mehmet Demir", "mrp_manager", "Üretim Yönetim Paneli"),
    "ayse.celik@novamobilya.example": ("Ayşe Çelik", "sales_manager", "Satış Paneli"),
    "burak.sahin@novamobilya.example": ("Burak Şahin", "stock_manager", "Depo Yönetim Paneli"),
    "deniz.aydin@novamobilya.example": ("Deniz Aydın", "purchase_user", "Satın Alma Paneli"),
    "can.arslan@novamobilya.example": ("Can Arslan", "mrp_operator", "Atanmış Üretim İşlerim"),
    "ece.koc@novamobilya.example": ("Ece Koç", "mrp_operator", "Atanmış Üretim İşlerim"),
    "mert.ozkan@novamobilya.example": ("Mert Özkan", "stock_operator", "Atanmış Depo İşlerim"),
    "selin.yildiz@novamobilya.example": ("Selin Yıldız", "salesperson", "Satış Çalışma Alanım"),
}


def rpc(opener, path, params):
    request = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps({"jsonrpc": "2.0", "method": "call", "params": params, "id": 1}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with opener.open(request, timeout=15) as response:
        body = json.load(response)
    if body.get("error"):
        error_data = body["error"].get("data", {})
        if os.environ.get("NOVA_TEST_TRACEBACK"):
            lines = error_data.get("debug", "").splitlines()
            print("RPC_ERROR", error_data.get("name"), error_data.get("message"),
                "\n".join(lines[-60:]))
        error = error_data.get("message", "RPC failed")
        raise RuntimeError(error.splitlines()[0])
    return body.get("result")


def get_json(opener, path):
    with opener.open(BASE_URL + path, timeout=15) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--auth-only", action="store_true", help="Test current credentials without expecting the dashboard addon")
    parser.add_argument("--only", help="Test one login instead of all users")
    args = parser.parse_args()
    vault_path = ROOT / ".nova-users.json"
    if vault_path.is_symlink() or not vault_path.is_file() or vault_path.stat().st_mode & 0o077:
        raise SystemExit("Güvenli parola kasası bulunamadı veya 0600 izinli değil.")
    credentials = json.loads(vault_path.read_text(encoding="utf-8"))
    if set(credentials) != set(ROLE_USERS):
        raise SystemExit("Parola kasasındaki hesaplar beklenen 10 kullanıcıyla uyuşmuyor.")

    failures = 0
    selected_users = ROLE_USERS.items()
    if args.only:
        selected_users = [(login, data) for login, data in ROLE_USERS.items() if login == args.only]
        if not selected_users:
            raise SystemExit("Bilinmeyen kullanıcı.")
    for login, (name, expected_role, menu_name) in selected_users:
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        try:
            auth = rpc(opener, "/web/session/authenticate", {
                "db": DATABASE,
                "login": login,
                "password": credentials[login],
            })
            if not isinstance(auth, dict) or not auth.get("uid"):
                raise RuntimeError("Giriş reddedildi")
            print(f"PASS | Odoo giriş | {name}")
            if args.auth_only:
                continue

            dashboard = rpc(opener, "/web/dataset/call_kw/nova.role.dashboard/get_dashboard_data", {
                "model": "nova.role.dashboard",
                "method": "get_dashboard_data",
                "args": [],
                "kwargs": {},
            })
            if dashboard.get("role") != expected_role or not dashboard.get("cards"):
                raise RuntimeError("Göreve özel panel verisi hatalı")
            print(f"PASS | Rol paneli | {name} | {len(dashboard['cards'])} gösterge")

            menus = get_json(opener, "/web/webclient/load_menus/nova-role-check")
            if menu_name not in json.dumps(menus, ensure_ascii=False):
                raise RuntimeError("Göreve özel menü görünmüyor")
            print(f"PASS | Menü görünürlüğü | {name}")
        except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError, KeyError) as error:
            failures += 1
            print(f"FAIL | {name} | {error}")

    label = "giriş" if args.auth_only else "kullanıcı canlı arayüz"
    print(f"SONUÇ | {len(ROLE_USERS) - failures}/10 {label} kontrolü geçti")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
