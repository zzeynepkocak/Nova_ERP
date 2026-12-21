# Nova Mobilya ERP — İş Paketi 1 Rapor Taslağı
## Sistem Yönetimi ve İnsan Kaynakları

Üniversite ve bölüm [Doldurunuz]
Ders [Doldurunuz]
Öğretim elemanı [Doldurunuz]
Öğrenci adı ve numarası [Doldurunuz]
Teslim tarihi 21 Aralık 2026

Bu taslak 1. kişinin iş paketi kapsamını raporlar; simülasyon senaryosunun iş süreçleri
ayrı bölümlerde raporlanmaktadır. Köşeli parantezli alanlar teslim öncesi doldurulur.

## 2. Özet

Bu iş paketinde Nova Mobilya sanal firmasının ERP altyapısı kuruldu ve sistem yönetimi
görevleri tamamlandı. Odoo 18 Community ve PostgreSQL 16, Docker Compose ile
konteynerleştirildi. Sanal firma tanımlandı; altı departman ve on çalışandan oluşan
organizasyon hiyerarşisi ORM otomasyonuyla kuruldu. Her çalışana bağlı rol bazlı on
kullanıcı tanımlandı ve yetkileri grup bazlı atandı. Yedekleme, izole geri yükleme ve
dokuz maddelik güvenlik denetimi otomatikleştirildi. Modüller arası entegrasyon kabul
testleriyle doğrulandı.

## 3. İş paketinin amacı ve kapsamı

Amaç, ERP sisteminin iş süreçlerinden bağımsız olarak çalışan platform katmanını
kurmak ve sürdürülebilir kılmaktır. Kapsam: Docker, Docker Compose, Odoo ERP ve
PostgreSQL kurulumu; sanal firma oluşturma; kullanıcı yetkileri tanımlama; altı
departman ve on çalışanlı organizasyon hiyerarşisi; yedekleme ve sistem güvenliği;
modüller arası entegrasyon kontrolü.

## 4. Kullanılan teknolojiler

Docker Engine ve Docker Compose servis yaşam döngüsünü, PostgreSQL 16 veri
katmanını, Odoo 18 Community uygulama katmanını oluşturur. Otomasyon Bash ve
Python ile yazılmıştır; iş kayıtları Odoo ORM üzerinden oluşturulur.

## 5. Sistem mimarisi

Tarayıcı → 127.0.0.1:8069 → Odoo → Compose ağı (erp) → PostgreSQL.
Uygulama verileri `filestore`, veritabanı `pgdata` kalıcı volume'larında tutulur.
PostgreSQL portu dışa yayınlanmaz; küme yöneticisi (postgres) ve uygulama (odoo)
kimlikleri ayrı tutulur. Servisler `restart: unless-stopped` ile çalışır.

## 6. Kurulum ve yapılandırma

`scripts/setup.sh` sırasıyla 0600 izinli `.env` dosyasını üretir (rastgele 32 heks
parolalar), veritabanını başlatır, `install_modules.py` ile crm, sale_management,
sale_crm, sale_mrp, stock, mrp, purchase_stock, hr ve contacts modüllerini demo
verisiz kurar, yönetici parolasını atar, root parolasını rastgele değertirir ve
HTTP hizmetini doğrular. Compose sağlık kontrolleri iki servisin de hazır olmasını
bekler. [Kurulum günlüğü çıktısı eklenecek]

## 7. Sanal firma oluşturma

Nova Mobilya Sanayi ve Ticaret Ltd. Şti., İstanbul merkezli kurgusal ahşap ofis
mobilyası üreticisidir. Firma kaydı ORM ile güncellendi: ülke Türkiye, para birimi
TRY, dil Türkçe, saat dilimi Europe/Istanbul, e-posta info@novamobilya.example.
Vergi yapısı %20 KDV satış vergisiyle tanımlandı. [02-firma-bilgileri.png]

## 8. Organizasyon hiyerarşisi

Altı departman tanımlandı: Yönetim (kök), İnsan Kaynakları, Üretim, Satış ve
Pazarlama, Depo ve Lojistik, Satın Alma. On çalışan görev unvanı, departman ve
yönetici zinciriyle modellendi:

| Çalışan | Unvan | Departman | Yöneticisi |
|---|---|---|---|
| Ahmet Yılmaz | Genel Müdür | Yönetim | — |
| Elif Kaya | İK Uzmanı | İnsan Kaynakları | Ahmet Yılmaz |
| Mehmet Demir | Üretim Müdürü | Üretim | Ahmet Yılmaz |
| Can Arslan | Üretim Operatörü | Üretim | Mehmet Demir |
| Ece Koç | Üretim Operatörü | Üretim | Mehmet Demir |
| Ayşe Çelik | Satış Müdürü | Satış ve Pazarlama | Ahmet Yılmaz |
| Selin Yıldız | Satış Temsilcisi | Satış ve Pazarlama | Ayşe Çelik |
| Burak Şahin | Depo Sorumlusu | Depo ve Lojistik | Ahmet Yılmaz |
| Mert Özkan | Lojistik Personeli | Depo ve Lojistik | Burak Şahin |
| Deniz Aydın | Satın Alma Uzmanı | Satın Alma | Ahmet Yılmaz |

Her departmanın yöneticisi departman kaydına bağlandı. Betik `get_or_create`
deseniyle idempotentir; yeniden çalıştırmada kayıt çoğalması olmaz.
[03-departmanlar.png, 04-calisanlar.png]

## 9. Kullanıcı yetkileri

`scripts/setup_person1.sh`, `scripts/provision_system.py` ve
`scripts/seed_system.py` kullanıcıları çalışan kayıtlarına bağlar ve rol gruplarını
uygular. Parolalar rastgele üretilip 0600 izinli yerel `.nova-users.json` dosyasına
yazılır; dosya depoya gönderilmemelidir. İş uygulamalarına erişim rol bazlıdır:

| Çalışan | Login | Odoo yetki grubu | Erişim kapsamı |
|---|---|---|---|
| Ahmet Yılmaz | ahmet.yilmaz@novamobilya.example | Yönetim grupları | Yönetim uygulamaları |
| Elif Kaya | elif.kaya@novamobilya.example | İK Yöneticisi | Çalışan yönetimi |
| Mehmet Demir | mehmet.demir@novamobilya.example | Üretim Yöneticisi | Üretim yönetimi |
| Ayşe Çelik | ayse.celik@novamobilya.example | Satış Yöneticisi | Satış yönetimi |
| Selin Yıldız | selin.yildiz@novamobilya.example | Satış Kullanıcısı | Kendi satış belgeleri |
| Burak Şahin | burak.sahin@novamobilya.example | Stok Yöneticisi | Stok yönetimi |
| Mert Özkan | mert.ozkan@novamobilya.example | Stok Kullanıcısı | Stok işlemleri |
| Deniz Aydın | deniz.aydin@novamobilya.example | Satın Alma Kullanıcısı | Satın alma işlemleri |
| Can Arslan | can.arslan@novamobilya.example | Üretim Kullanıcısı | Üretim işlemleri |
| Ece Koç | ece.koc@novamobilya.example | Üretim Kullanıcısı | Üretim işlemleri |

İlk parolalar kullanıcı başına rastgele üretildi. 21 Aralık 2026 canlı doğrulamasında on kullanıcının tamamı PASS ile
doğrulandı, betik ikinci çalıştırmada kayıt çoğaltmadı ve bir kullanıcıyla
JSON-RPC oturum açma testi başarılı oldu (tr_TR, uid 9).
[Doğrulama çıktısı eklenecek]

## 10. Yedekleme ve geri yükleme

`scripts/backup.sh` Odoo'yu kısa süre durdurur, PostgreSQL özel biçim dökümü ve
filestore'u SHA256SUMS eşliğinde arşivler, servisi geri başlatır. `scripts/restore.sh`
arşivi yayın portu olmayan ayrı Compose projesinde geri yükler; ORM kabul sorguları
geçtikten sonra test veritabanı durdurulur. [Son yedek ve geri yükleme sonucu eklenecek]

## 11. Sistem güvenliği

Alınan önlemler: gizli değerler 0600 izinli `.env` içinde ve depoya girmez
(.gitignore); Odoo yalnız 127.0.0.1:8069 üzerinden yayınlanır; PostgreSQL portu
dışa kapalıdır; `list_db = False` ve `dbfilter` ile veritabanı listesi ve seçimi
kilitlenir; root parolası rastgele değertirilmiştir. `scripts/security_audit.sh`
dokuz denetimi otomatik raporlar: gizli değer izinleri, ağ bağlantıları, veritabanı
kilidi, servis sağlığı, giriş sayfası, harici veritabanı listesine AccessDenied,
yönetici kimlik doğrulaması (geçerli + hatalı parola) ve yedek bütünlüğü.
[security_audit.sh çıktısı eklenecek]

## 12. Modüller arası entegrasyon kontrolü

CRM → Satış → Üretim → Stok → Sevkiyat zinciri `run_workflow.sh` ile dört kalıcı
aşamada yürütülür; `verify_workflow.py` ve `tests/acceptance.sh` ORM kabul
sorgularıyla bağlantıları denetler. Bu iş paketinin katkısı, kullanıcı bazlı
entegrasyon kontrolüdür: her rol yalnız yetkili modül menüsünü görür (örneğin satış
temsilcisi yalnız kendi belgelerini, depo kullanıcısı yalnız transferleri).
Tekrar çalıştırmada kayıt ve stok çoğalması olmaz. [Kabul çıktıları eklenecek]

## 13. Test sonuçları

| Test | Sonuç |
|---|---|
| Compose yapılandırma doğrulaması | [Doldurunuz] |
| Servis sağlık kontrolleri | [Doldurunuz] |
| Sanal firma yapılandırması | [Doldurunuz] |
| Departman ve çalışan kurulumu | [Doldurunuz] |
| Kullanıcı yetki matrisi (10 kullanıcı) | [Doldurunuz] |
| Oturum açma (rol bazlı) | [Doldurunuz] |
| Yedekleme ve izole geri yükleme | [Doldurunuz] |
| Güvenlik denetimi (9 kontrol) | [Doldurunuz] |
| Modüller arası kabul testleri | [Doldurunuz] |

## 14. Karşılaşılan sorunlar ve çözümleri

[Sorun, kök neden ve çözüm maddeleri eklenecek. Örnek biçim: Docker soketinin
ilk sorguyu reddetmesi onaylı tekrarla çözüldü; Odoo HTTP 500 hatası mevcut
veritabanına modül kurulumuyla giderildi.]

## 15. Sonuç ve değerlendirme

[İş paketi teslimlerinin özeti ve üç kişilik projedeki diğer iş paketlerine
sağladığı temel: kurulu platform, tanımlı organizasyon, yetkili kullanıcılar,
yedek/güvenlik prosedürleri ve entegrasyon kabul altyapısı.]

## 16. Kaynakça

Odoo S.A. Odoo 18.0 Documentation. https://www.odoo.com/documentation/18.0/
Odoo S.A. Odoo 18 Community kaynak kodu. https://github.com/odoo/odoo/tree/18.0
Odoo S.A. Security best practices. https://www.odoo.com/documentation/18.0/administration/security.html
Docker Inc. Docker Engine documentation. https://docs.docker.com/engine/
PostgreSQL Global Development Group. PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/

## 17. Ekler

Ek A. İş paketi yol haritası docs/is-paketi-1-yol-haritasi.md
Ek B. Kullanıcı yetkilendirme betikleri scripts/provision_system.py ve scripts/seed_system.py
Ek C. Güvenlik denetim betiği scripts/security_audit.sh
Ek D. [Ekran görüntüleri: kullanıcı listesi, rol bazlı menü farkları]
