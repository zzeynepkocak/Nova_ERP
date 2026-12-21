# İlerleme ve görev listesi

- [x] Ortam denetimi, proje klasörü ve öncelik sırası.
- [x] Odoo 18 birincil kaynaklarının incelenmesi, Compose, modül kurulum ve veri tohumlama betikleri.
- [x] Siparişten teslimata aşama betikleri, kabul sorguları, yedek ve izole geri yükleme betikleri.
- [x] Bash, Python ve Compose statik doğrulaması.
- [x] PDF, DOCX, 14 slaytlık PPTX, demo kılavuzu ve mevcut çıktıların arşivi.
- [x] Docker erişimi sağlandığında imajları çek, veritabanı ve modülleri kur, HTTP ve PostgreSQL'i doğrula.
- [x] Simülasyonu aşamalar halinde çalıştır, gerçek ekran görüntülerini kaydet ve tekrar çalıştırma davranışını doğrula.
- [x] Yedeği üret, izole geri yüklemeyi çalıştır ve kabul sonuçlarını kaydet.
- [x] Canlı kayıt kimliklerini ve ekran görüntülerini rapor, sunum ve teslim arşivine işle.

Ortam kontrolünde Compose v5.4.0 ve 841 GB kullanılabilir disk görüldü. 8069 için `ss` netlink erişimi engellendi. /proc/net/tcp okumasında IPv4 8069 satırı görülmedi. Docker Desktop ve sistem Docker soketi bu oturumda erişim reddetti. Terminalde GitHub DNS çözümlemesi de başarısız oldu. Birincil Odoo kaynakları web aracıyla incelendi.

30 Kasım 2026 yeniden kontrolde kullanıcı terminalindeki `desktop-linux` çıktısında yalnızca tablo başlıkları görüldü. Codex ortamında iki Docker bağlamı da erişimi reddetti ve 8069 üzerinden Odoo bağlantısı kurulamadı. Statik kontroller geçti. Canlı simülasyon, ekran görüntüleri ve izole geri yükleme açık kaldı.

30 Kasım 2026 devam oturumunda `docker compose ps -a` önce Desktop soketinde izin reddi verdi. Onaylı tekrar, PostgreSQL'i sağlıklı ve Odoo'yu sağlıksız gösterdi. Onaylı `docker --context default compose ps -a` çıktısında Nova servisi yoktu. Etkin Desktop projesinde Odoo HTTP 500 veriyor ve temel Odoo tablosu `ir_module_module` bulunmuyordu. Odoo durdurularak kurulum mevcut Nova projesinde başlatıldı.

Modül kurulumu tamamlandı. Odoo ve PostgreSQL sağlıklı, Odoo giriş isteği başarılı ve PostgreSQL bağlantı sorgusu `nova_mobilya` döndürdü. İlk teklif denemesindeki para birimi kabul hatası açık TRY fiyat listesiyle giderildi.

Kurulum ve kabul tamamlandı. Odoo ve PostgreSQL sağlıklı, Odoo HTTP 200. İlk simülasyon teklif, onay, üretim ve sevkiyat aşamalarında duraklatıldı. Chromium ile 18 gerçek ekran alındı. Tekrar çalıştırma aynı kayıtları ve stok miktarlarını korudu. Yedek `nova-restore-20261130131553460164633` bileşenlerinde geri yüklendi ve ORM kabulü tekrar geçti.

CRM 1 | Satış S00002 | Üretim WH/MO/00001 | Sevkiyat WH/OUT/00001. Model kimlikleri: CRM 1, satış 2, üretim 1, sevkiyat 2.

Canlı sonuçlar ve ekranlar PDF, DOCX, 14 slaytlık PPTX ve teslim arşivine işlendi.

## 19 Aralık 2026 - İş Paketi 1 genişletmesi

- [x] Mevcut 6 departman ve 10 çalışan tanımlarının bağımsız İK fonksiyonuna ayrılması.
- [x] 10 kurgu iş kullanıcısı, görev temelli Odoo grupları ve çalışan/hesap ilişkisinin otomasyonu.
- [x] Rastgele yerel demo parolaları ve 0600 izin denetimi.
- [x] Birinci iş paketine özel kabul betiği ve izole geri yükleme modu.
- [x] Yerel 5 statik test (hepsi başarılı).
- [x] Ayrı teknik kılavuz ve rapor.
- [ ] Hedef bilgisayarda yeni kullanıcıların ORM oluşturma ve ACL kabul testleri.
- [ ] Hedef bilgisayarda yeni yedeğin izole geri yüklemesi ve gerçek kullanıcı/hiyerarşi ekranlarının alınması.

Bu oturumda Docker çalıştırılabilir dosyası bulunmadı. 30 Kasım'daki tarihsel canlı sonuçlar değiştirilmedi.

## 21 Aralık 2026 - Canlı kullanıcı kurulumu

- [x] GitHub `main` dalındaki güncel proje getirildi ve çalıştırıldı.
- [x] İş Paketi 1 kurulum betiği çalıştırıldı.
- [x] 10 iş kullanıcısının canlı Odoo hesapları oluşturuldu veya uzlaştırıldı.
- [x] `.nova-users.json` 0600 izinle oluşturuldu.
- [x] 10 kullanıcı için XML-RPC kimlik doğrulaması geçti.
- [x] Önceki kısa login çakışmaları için tekrar çalıştırılabilir uzlaştırma eklendi.

## 21 Aralık 2026 - Kullanıcı, çalışan, müşteri ve CRM tamamlaması

- [x] 10 kullanıcı ve çalışan profili canlı olarak eşleştirildi.
- [x] Ad, e-posta, şirket, departman, pozisyon, telefon ve yönetici ilişkileri doğrulandı.
- [x] Kullanıcı parolaları korunup değiştirilmedi.
- [x] Beş örnek/demo müşteri kaydı doğrulandı veya mevcut kayıtlara uzlaştırıldı.
- [x] Atlas fırsatı S00002 siparişine ve NOVA-MASA-001 ürününe bağlandı.
- [x] Normal satış kullanıcılarının üretim oluşturma izni standart yerleşik ACL üzerinden daraltıldı.
- [x] Genişletilmiş ORM doğrulaması 10/10 geçti.
- [x] İş Paketi 1 ORM kabulü 105/105 geçti.
- [x] Ana CRM–satış–üretim–sevkiyat kabulü geçti ve mevcut kayıtlar korundu.
