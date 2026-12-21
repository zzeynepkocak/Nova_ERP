# Nova Mobilya ERP — İş Paketi 1 Yol Haritası
## Sistem Yönetimi ve İnsan Kaynakları (1. Kişi)

Bu yol haritası, iş paketinin tüm teknik görevlerini sıralı fazlara böler. Her fazın
sonunda kabul ölçütü ve rapora eklenecek kanıt belirtilmiştir. Komutlar proje kökünden
(`~/nova-mobilya-erp`) normal kullanıcı terminalinde çalıştırılır.

## Kapsam ve teslimler

- Docker, Docker Compose, Odoo 18 Community ve PostgreSQL 16 kurulumu
- Sanal firma (Nova Mobilya) yapılandırması
- Rol bazlı kullanıcı yetkileri
- 6 departman ve 10 çalışanlı organizasyon hiyerarşisi
- Yedekleme, geri yükleme ve sistem güvenliği
- Modüller arası entegrasyon kontrolü

## Faz 1 — Ön koşullar ve ortam denetimi

```bash
docker info --format '{{.ServerVersion}}'
docker compose version
docker compose config --quiet   # Compose dosyası sözdizimi
ss -ltn 'sport = :8069'         # 8069 boş olmalı
```

Kabul: Docker erişimi var, Compose yapılandırması geçerli, 8069 boş.
Kanıt: çıktılar docs/test_results.md dosyasına işlenir.

## Faz 2 — Gizli değerler ve ilk kurulum

`./scripts/setup.sh` şu sırayla çalışır: 0600 izinli `.env` üretimi (rastgele parolalar),
PostgreSQL başlatma, `install_modules.py` ile modül kurulumu (demo verisiz, Türkçe),
Odoo'nun yayına açılması, HTTP ve veritabanı doğrulaması.

- Modüller: crm, sale_management, sale_crm, sale_mrp, stock, mrp, purchase_stock, hr, contacts
- `--without-demo=all`: kurgusal firma verileri temiz kalır.
- Yönetici parolası `.env` içinden atanır; `base.user_root` parolası rastgele değerse.
- PostgreSQL için küme yöneticisi (postgres) ve uygulama (odoo) kimlikleri ayrıdır;
  5432 portu dışa yayınlanmaz.

Kabul: `docker compose ps` iki servis de healthy, giriş sayfası HTTP 200.
Kanıt: `logs/services.log` ve sağlık çıktısı.

## Faz 3 — Sanal firma tanıtımı

`scripts/seed_data.py` Odoo shell içinde çalışır (common.sh `odoo_shell` sarmalayıcısı):

- Firma: Nova Mobilya Sanayi ve Ticaret Ltd. Şti., İstanbul, TRY, tr_TR, Europe/Istanbul
- KDV %20 satış vergisi, TRY fiyat listesi, MTO ve üretim rotaları

Kanıt: 02-firma-bilgileri.png ekran görüntüsü.

## Faz 4 — Organizasyon hiyerarşisi (6 departman, 10 çalışan)

`scripts/seed_data.py` içindeki DEPARTMENTS ve EMPLOYEES tanımları:

- Departmanlar: Yönetim (kök), İnsan Kaynakları, Üretim, Satış ve Pazarlama,
  Depo ve Lojistik, Satın Alma
- Her departmanın yöneticisi ve üst yönetici (Ahmet Yılmaz) bağlantısı ORM ile kurulur.
- Tekrar çalıştırmada kayıt çoğalması olmaz (get_or_create deseni).

Kanıt: 03-departmanlar.png ve 04-calisanlar.png.

## Faz 5 — Kullanıcı yetkileri (rol bazlı erişim)

`scripts/setup_person1.sh`, kullanıcıları `scripts/provision_system.py` üzerinden
kurar; rol ve login bilgileri `scripts/system_roles.json` dosyasından okunur.
Rastgele parolalar 0600 izinli yerel `.nova-users.json` dosyasında tutulur; bu
dosya depoya gönderilmemeli veya paylaşılmamalıdır.

```bash
./scripts/setup_person1.sh
```

Yetki matrisi:

| Çalışan | Login | Odoo grubu | Erişim kapsamı |
|---|---|---|---|
| Ahmet Yılmaz | ahmet.yilmaz@novamobilya.example | Genel Müdür: İK, üretim, stok, satın alma ve satış yöneticisi grupları | Yönetim uygulamaları |
| Elif Kaya | elif.kaya@novamobilya.example | hr.group_hr_manager | Çalışan yönetimi |
| Mehmet Demir | mehmet.demir@novamobilya.example | mrp.group_mrp_manager | Üretim yönetimi |
| Ayşe Çelik | ayse.celik@novamobilya.example | sales_team.group_sale_manager | Satış yönetimi |
| Selin Yıldız | selin.yildiz@novamobilya.example | sales_team.group_sale_salesman | Kendi satış belgeleri |
| Burak Şahin | burak.sahin@novamobilya.example | stock.group_stock_manager | Stok yönetimi |
| Mert Özkan | mert.ozkan@novamobilya.example | stock.group_stock_user | Stok işlemleri |
| Deniz Aydın | deniz.aydin@novamobilya.example | purchase.group_purchase_user | Satın alma işlemleri |
| Can Arslan | can.arslan@novamobilya.example | mrp.group_mrp_user | Üretim işlemleri |
| Ece Koç | ece.koc@novamobilya.example | mrp.group_mrp_user | Üretim işlemleri |

- Parolalar kullanıcı başına rastgele üretilir ve yalnızca yerel parola kasasında
  saklanır.
- `tests/acceptance_person1.sh` matrisi ORM üzerinden doğrular (eksik grup veya bağlantı hata verir).
- Yeniden çalıştırmada gruplar beklenen degere sıfırlanır; kayıt çoğalması olmaz.

Önerilen kanıtlar: Ayarlar > Kullanıcılar listesi; ahmet.yilmaz@novamobilya.example
ve selin.yildiz@novamobilya.example oturumlarından uygulama menüsü farkı.

## Faz 6 — Yedekleme ve izole geri yükleme

```bash
./scripts/backup.sh          # Odoo'yu kısa durdurur, pg_dump -Fc + filestore + SHA256SUMS
./scripts/restore.sh backups/nova-TARIH.tar.gz   # ayrı Compose projesinde, port yayınlamaz
```

Kabul: arşiv içindeki SHA256SUMS doğrulanır; geri yükleme projesinde ORM kabul
sorguları tekrar geçer; test veritabanı durdurulur.
Kanıt: `logs/backup.log`, docs/test_results.md.

## Faz 7 — Sistem güvenliği denetimi

`./scripts/security_audit.sh` aşağıdaki kontrolleri PASS/FAIL olarak raporlar:

1. `.env` var, 0600 izinli, üç gizli değer dolu
2. Odoo yalnız 127.0.0.1:8069 üzerinden yayınlanıyor
3. PostgreSQL 5432 portu dışa yayınlanmıyor
4. `list_db = False` ve `dbfilter` etkin
5. Servisler healthy, restart politikası unless-stopped
6. Giriş sayfası HTTP 200
7. `/web/database/list` RPC'si AccessDenied dönüyor
8. Yönetici parolası .env ile geçerli; hatalı parola reddediliyor
9. Taze yedek var, arşiv SHA256 bütünlüğü doğrulanıyor

Çıktı terminale yazılır; sonuç `docs/test_results.md` dosyasına kaydedilir.
Kabul: tüm satırlar PASS.

Ek manuel önlemler: parola içeren dosyaları paylaşmamak, `.env` ve yedekleri depoya
göndermemek (`.gitignore` kapsar), Odoo yönetim ekranlarına yalnız yerelden erişmek.

## Faz 8 — Modüller arası entegrasyon kontrolü

```bash
NOVA_PAUSE=1 ./scripts/run_workflow.sh   # teklif → sipariş → üretim → sevkiyat
./scripts/verify_workflow.py             # ORM kabul sorguları
./tests/acceptance.sh                    # uçtan uca kabul
```

Entegrasyon kontrol matrisi:

`scripts/configure_person1.py` demo müşteri ve iletişim kişilerini, CRM fırsatını
ve mevcut örnek sipariş eşlemesini kullanıcılarla ilişkilendirir; stok hareketlerini
değiştirmez.

| Geçiş | Kontrol | Kaynak |
|---|---|---|
| CRM → Satış | Fırsat kazanılınca teklif/sipariş oluşur | sale_crm |
| Satış → Üretim | Sipariş onayı MTO üretim emri üretir | sale_mrp, stock rotaları |
| Üretim → Stok | Hammadde tüketimi ve mamul girişi | mrp + stock |
| Stok → Sevkiyat | Teslimat rezervasyonu ve çıkış | stock |
| İK → Modüller | Her kullanıcı yalnız yetkili modülleri görür | provision_system.py |
| Tekrar çalıştırma | Kayıt ve stok çoğalması yok | get_or_create + aşama kalıcılığı |

Kanıt: 08–18 numaralı ekran görüntüleri, docs/test_results.md.

## Faz 9 — Kanıt toplama ve raporlama

- Her fazın çıktısını docs/test_results.md ve docs/progress.md dosyalarına işle.
- Rapor taslağı: rapor/is-paketi-1-rapor-taslagi.md
- Takvim: tüm fazlar tamamlandıktan sonra acceptance + backup + security_audit
  üçlüsünü son bir kez ardışık çalıştırıp tarihli çıktıyı rapora ekleyin.

## Sıra bağımlılıkları

Faz 2 → Faz 3 → Faz 4 → Faz 5 (organizasyon olmadan kullanıcı bağlanamaz).
Faz 6 ve 7 her zaman çalıştırılabilir; Faz 8 için Faz 5 sonrası kullanıcı bazlı
kontroller anlamlıdır. Teslim tarihi 21 Aralık 2026.
