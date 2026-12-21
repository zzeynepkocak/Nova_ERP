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

## 19 Aralık 2026 - İş Paketi 1 eklentileri (yeni sonuçlar)

| Test | Durum |
|---|---|
| Python AST ve Bash sözdizimi | PASS |
| 6 departman, 10 çalışan ve 10 rol tanımı tutarlılığı | PASS |
| Geçici parola dosyası üretimi, 0600 ve tekrar kullanım | PASS |
| Sembolik bağlantı parola dosyası reddi | PASS |
| Yerel yapılandırma ve .gitignore | PASS |
| Docker/Compose, HTTP ve PostgreSQL yeniden canlı kontrolü | BEKLİYOR - Docker yok |
| 10 aktif iş kullanıcısının oluşturulması ve çalışan bağlantıları | BEKLİYOR - Odoo gerekir |
| Rol grupları ve izinli/yasak model oluşturma ACL kontrolleri | BEKLİYOR - Odoo gerekir |
| Modül ilişkileri ve organizasyonun canlı doğrulanması | BEKLİYOR - Odoo gerekir |
| Yeni yedek ve izole iş paketi 1 restore | BEKLİYOR - Docker gerekir |
| Yeni gerçek Odoo kullanıcı/rol ekranları | BEKLİYOR - Odoo gerekir |

Test komutu: python3 tests/test_person1_static.py (5 test, OK). Yukarıdaki 30 Kasım kayıtları tarihsel kanıttır; yeni yetki testleri değildir.

## 21 Aralık 2026 - Canlı kullanıcı kurulumu

| Test | Durum | Kanıt |
|---|---|---|
| Docker servisleri | PASS | db ve odoo healthy |
| .nova-users.json üretimi | PASS | 0600, 10 benzersiz kayıt |
| 10 iş kullanıcısının canlı kurulumu | PASS | Tüm çalışan hesapları HAZIR |
| XML-RPC kimlik doğrulaması | PASS | 10 kullanıcı için PASS |
| Kısa login hesaplarının tam email login ile uzlaştırılması | PASS | Ahmet Yılmaz ve Elif Kaya dahil 10 hesap |

Kurulum, önceki kısa login (`ahmet.yilmaz`, `elif.kaya`) nedeniyle oluşan çalışan-hesap çakışmasını gideren tekrar çalıştırılabilir eşleme ile tamamlandı.

## 21 Aralık 2026 - Göreve özel çalışma alanları

Odoo 18.0 / PostgreSQL 16 canlı veritabanına `nova_role_dashboard` eklentisi eklendi. Önce mevcut yedek alındı; modül eklemeli yüklendi/güncellendi. Veritabanı veya volume silinmedi. Mevcut kullanıcılar/parolalar korunarak `.nova-users.json` içindeki mevcut parolalarla önce ve sonra giriş doğrulandı.

| Kullanıcı | Odoo girişi | Rol paneli RPC | Görev menüsü | Çalışan/rol/atama | Sonuç |
|---|---|---|---|---|---|
| Ahmet Yılmaz | PASS | PASS — 13 gösterge | PASS | Genel Müdür; teknik sistem yöneticisi değil | PASS |
| Elif Kaya | PASS | PASS — 4 gösterge | PASS | İK Yöneticisi | PASS |
| Mehmet Demir | PASS | PASS — 8 gösterge | PASS | Üretim Yöneticisi | PASS |
| Ayşe Çelik | PASS | PASS — 8 gösterge | PASS | Satış Yöneticisi | PASS |
| Burak Şahin | PASS | PASS — 10 gösterge | PASS | Depo Yöneticisi | PASS |
| Deniz Aydın | PASS | PASS — 7 gösterge | PASS | Satın Alma Sorumlusu | PASS |
| Can Arslan | PASS | PASS — 6 gösterge | PASS | Kendisine atanmış 3 iş emri; Ece işleri gizli | PASS |
| Ece Koç | PASS | PASS — 6 gösterge | PASS | Kendisine atanmış 3 iş emri; Can işleri gizli | PASS |
| Mert Özkan | PASS | PASS — 5 gösterge | PASS | Kendisine atanmış mevcut sevkiyat | PASS |
| Selin Yıldız | PASS | PASS — 5 gösterge | PASS | Kendi müşteri portföyü/fırsatları | PASS |

| Test | Durum | Kanıt |
|---|---|---|
| Mevcut hesap parolalarıyla modül öncesi giriş | PASS | `tests/live_role_ui.py --auth-only`, 10/10 |
| Mevcut veritabanı ve filestore yedeği | PASS | `backups/nova-20261221T184618112992521.tar.gz` |
| Modül yükleme/yükseltme ve Odoo sağlığı | PASS | Eklenti installed; db/odoo healthy; HTTP 200 |
| HR, kullanıcı, izinli/yasak ACL temel kabulü | PASS | `tests/acceptance_person1.sh`, 105/105 ORM kontrolü; 5/5 statik test |
| Rol paneli, kullanıcı başlangıç aksiyonu ve görev grupları | PASS | `scripts/verify_role_security.py`, 60/60 canlı kontrol |
| Ayrı kullanıcı oturumları: giriş/panel/menü | PASS | `tests/live_role_ui.py`, 10/10; hiçbir parola çıktı veya dosyaya yazılmadı |
| Atanmış iş emri ve depo erişim sınırları | PASS | Can/Ece 3'er farklı iş emri; Mert yalnız atanan sevkiyat |
| Yasak depo/üretim yapılandırması ve Selin portföy erişimi | PASS | Gerçek kullanıcı ORM ortamlarında AccessError/record filtreleri doğrulandı; yasak yazım test isteği rollback edildi |
| Eski CRM → satış → üretim → sevkiyat zinciri | PASS | `tests/acceptance.sh`; CRM 1, S00002, WH/MO/00001, WH/OUT/00001 |
| Modül sonrası yeni yedek | PASS | `backups/nova-20261221T190143344867081.tar.gz`; arşiv doğrulandı |

Gerçek iş emri başlatma/tamamlama, yeni satış/satın alma belgesi, transfer doğrulama veya stok miktarı değiştirme işlemi canlı testte yapılmadı; önceki iş paketlerinin gerçek kayıtları korundu. 10 kullanıcı için yeni panel ekran görüntüleri bu oturumda çekilmedi; adlandırılmış kanıt kontrol listesi `docs/role_dashboards.md` içindedir. İzin (Time Off) modeli kurulu olmadığından izin kartı gösterilmez; mevcut satın alma siparişi sayısı 0'dır ve panel gerçek değeri gösterir.

## 21 Aralık 2026 - Kullanıcı, çalışan, müşteri ve CRM tamamlaması

| Test | Durum | Kanıt |
|---|---|---|
| 10 kullanıcı ve çalışan eşleşmesi | PASS | 10/10 canlı eşleşme |
| Kullanıcılar doğru şirkette | PASS | Nova Mobilya Sanayi ve Ticaret Ltd. Şti. |
| 10 çalışan ve hiyerarşi | PASS | Departman, pozisyon ve yönetici ilişkileri |
| Görev grupları uyumlu | PASS | Standart Odoo erişim grupları |
| Normal kullanıcılar sistem ayarlarına erişemiyor | PASS | base.group_system atanmadı |
| Beş demo müşteri kaydı | PASS | 5/5 canlı müşteri |
| Atlas fırsatı bağlantısı | PASS | Atlas müşteri ve fırsat eşleşti |
| Satış siparişi bağlantısı | PASS | S00002, NOVA-MASA-001, 10 x 4500 |
| Mevcut üretim/sevkiyat | PASS | Tamamlandı ve korundu |
| İş Paketi 1 ORM kontrolü | PASS | 105/105 |
| Ana CRM–satış–üretim–sevkiyat kabulü | PASS | CRM, S00002, MO ve sevkiyat bütünlüğü |

Bu oturumda kullanıcı parolaları değiştirilmedi; daha önce kurulan basit demo parolaları korundu. Parolalar rapor, test çıktısı ve ekran görünümü gereksiniminde açık metin olarak kullanılmadı.
