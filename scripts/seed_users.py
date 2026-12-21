"""Odoo shell içinde çalışır: çalışanlara bağlı rol bazlı kullanıcıları oluşturur.

Çağrı (proje kökünden):
    docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya \
        --no-http < scripts/seed_users.py

NOVA_USER_PASSWORD ortam değişkeninde güçlü ve rastgele bir parola sağlanmalıdır.
Parola betikte varsayılan olarak tanımlı değildir ve ekrana yazdırılmaz.
"""
import os
from odoo import Command

TZ = "Europe/Istanbul"
LANG = "tr_TR"
DOMAIN = "novamobilya.example"
BASE_PASSWORD = os.environ.get("NOVA_USER_PASSWORD")
if (not isinstance(BASE_PASSWORD, str) or len(BASE_PASSWORD) < 24
        or "\n" in BASE_PASSWORD or "\r" in BASE_PASSWORD):
    raise SystemExit(
        "NOVA_USER_PASSWORD ayarlanmamış veya yeterince güçlü değil; "
        "en az 24 karakterli bir parola sağlayın."
    )

# (çalışan adı, login, rol etiketi, yetki grupları)
ROLES = (
    ("Ahmet Yılmaz", "ahmet.yilmaz", "Genel Müdür",
     ("base.group_user",)),
    ("Elif Kaya", "elif.kaya", "İK Yöneticisi",
     ("hr.group_hr_manager",)),
    ("Mehmet Demir", "mehmet.demir", "Üretim Müdürü",
     ("mrp.group_mrp_manager", "stock.group_stock_manager")),
    ("Ayşe Çelik", "ayse.celik", "Satış Yöneticisi",
     ("sales_team.group_sale_manager",)),
    ("Selin Yıldız", "selin.yildiz", "Satış Temsilcisi (kayıtları)",
     ("sales_team.group_sale_salesman",)),
    ("Burak Şahin", "burak.sahin", "Depo Sorumlusu",
     ("stock.group_stock_user",)),
    ("Mert Özkan", "mert.ozkan", "Lojistik Personeli",
     ("stock.group_stock_user",)),
    ("Deniz Aydın", "deniz.aydin", "Satın Alma Uzmanı",
     ("purchase.group_purchase_user",)),
    ("Can Arslan", "can.arslan", "Üretim Operatörü",
     ("mrp.group_mrp_user",)),
    ("Ece Koç", "ece.koc", "Üretim Operatörü",
     ("mrp.group_mrp_user",)),
)


def seed():
    admin = env.ref("base.user_admin")
    for employee_name, login, role, group_ids in ROLES:
        employee = env["hr.employee"].search(
            [("name", "=", employee_name), ("company_id", "=", env.ref("base.main_company").id)],
            limit=1)
        if len(employee) != 1:
            raise ValueError(f"Çalışan bulunamadı: {employee_name}")
        user = env["res.users"].search([("login", "=", login)], limit=1)
        groups = [Command.set([env.ref(g).id for g in group_ids])]
        values = {"name": employee_name, "email": f"{login}@{DOMAIN}",
                  "tz": TZ, "lang": LANG, "active": True,
                  "groups_id": groups, "share": False}
        if not user:
            values["login"] = login
            values["password"] = BASE_PASSWORD
            user = env["res.users"].create(values)
        else:
            user.write(values)
        if employee.user_id and employee.user_id != user:
            raise ValueError(f"{employee_name} başka bir kullanıcıya bağlı: {employee.user_id.login}")
        employee.write({"user_id": user.id, "work_email": values["email"]})
    env.cr.commit()
    print("Rol bazlı kullanıcılar oluşturuldu ve çalışanlara bağlandı.")


def verify():
    """Yetki matrisini ORM üzerinden doğrular ve raporlar."""
    print("login | çalışan | rol | beklenen grup | durum")
    for employee_name, login, role, group_ids in ROLES:
        user = env["res.users"].search([("login", "=", login)], limit=1)
        assert len(user) == 1, f"Kullanıcı eksik: {login}"
        employee = env["hr.employee"].search([("user_id", "=", user.id)], limit=1)
        expected = {env.ref(g) for g in group_ids}
        missing = expected - set(user.groups_id)
        linked = len(employee) == 1 and employee.name == employee_name
        status = "PASS" if not missing and linked else "FAIL"
        print(f"{login} | {employee_name} | {role} | "
              f"{', '.join(g.name for g in expected)} | {status}")
        if missing:
            raise ValueError(f"{login} eksik gruplar: {missing.mapped('xml_id')}")
        if not linked:
            raise ValueError(f"{login} çalışana bağlı değil.")
    print("Yetki matrisi doğrulaması tamamlandı.")


if __name__ == "__main__":
    seed()
    verify()
