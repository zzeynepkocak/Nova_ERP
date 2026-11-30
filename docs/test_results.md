# Kabul sonuçları

| Test | Durum | Kanıt |
|---|---|---|
| Docker servis sağlık durumu | PASS | Odoo ve PostgreSQL healthy |
| Odoo HTTP | PASS | 127.0.0.1:8069/web/login HTTP 200 |
| PostgreSQL | PASS | nova_mobilya bağlantısında SELECT 1 |
| Modüller | PASS | Nova Odoo ORM kabul sorgusu |
| Firma ve TRY | PASS | Nova Odoo ORM kabul sorgusu |
| 6 departman | PASS | Nova Odoo ORM kabul sorgusu |
| 10 çalışan | PASS | Nova Odoo ORM kabul sorgusu |
| Pozisyon ve yönetici eşleşmeleri | PASS | Nova Odoo ORM kabul sorgusu |
| 6 stok ürünü | PASS | Nova Odoo ORM kabul sorgusu |
| Ürün ağacı | PASS | Nova Odoo ORM kabul sorgusu |
| Tek açılış stok girişi | PASS | Nova Odoo ORM kabul sorgusu |
| CRM fırsatı | PASS | Nova Odoo ORM kabul sorgusu |
| Satış siparişi | PASS | Nova Odoo ORM kabul sorgusu |
| Tutarlar 45000 / 9000 / 54000 TRY | PASS | Nova Odoo ORM kabul sorgusu |
| Üretim tamamlandı ve 10 adet stok girişi | PASS | Nova Odoo ORM kabul sorgusu |
| 6 üretim operasyonu tamamlandı | PASS | Nova Odoo ORM kabul sorgusu |
| Hammadde tüketimi | PASS | Nova Odoo ORM kabul sorgusu |
| Hammadde son stoku | PASS | Nova Odoo ORM kabul sorgusu |
| Sevkiyat tamamlandı | PASS | Nova Odoo ORM kabul sorgusu |
| 10 adet teslim edildi | PASS | Nova Odoo ORM kabul sorgusu |
| Son mamul stoku 0 | PASS | Nova Odoo ORM kabul sorgusu |
| CRM kazanıldı | PASS | Nova Odoo ORM kabul sorgusu |
| CRM → satış → üretim → sevkiyat | PASS | Nova Odoo ORM kabul sorgusu |
| İlk simülasyon ekranları | PASS | Dört aşamada beklenerek Chromium üzerinden 18 gerçek Odoo ekranı kaydedildi |
| Tekrar çalıştırma | PASS | Aynı kayıt referansları, tek açılış girişi ve değişmeyen stok miktarları |
| Yedek arşivi | PASS | PostgreSQL dökümü, filestore, SHA-256 ve ana Odoo servisinin yeniden sağlıklı hâle gelmesi |
| İzole geri yükleme | PASS | `nova-restore-20261130131553460164633` projesinde döküm ve filestore yüklendi, ORM kabulü geçti |
| Statik doğrulama | PASS | Compose yapılandırması, Bash sözdizimi ve Python AST |

CRM 1 | Satış S00002 | Üretim WH/MO/00001 | Sevkiyat WH/OUT/00001. Model kimlikleri: CRM 1, satış 2, üretim 1, sevkiyat 2.

İlk denemede Docker Desktop soketi izin reddetti. Onaylı erişimle Desktop projesi doğrulandı. Varsayılan bağlamda Nova servisi görülmedi. Kurulum Compose projesindeki mevcut imajları kullandı. On çalışan sayımı Odoo'nun varsayılan yönetici çalışanı hariç senaryo kayıtlarına aittir. Ham günlükler ve yedek yerelde saklanır.
