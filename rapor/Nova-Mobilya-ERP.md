# Nova Mobilya ERP
Üniversite ve bölüm [Doldurunuz]
Ders [Doldurunuz]
Öğretim elemanı [Doldurunuz]
Öğrenci adı ve numarası [Doldurunuz]
Teslim tarihi 21 Aralık 2026
Teknik rapor | 30 Kasım 2026 canlı doğrulaması

## 2. İçindekiler
3–8 Özet, amaç, ERP, Odoo, teknolojiler ve mimari
9–16 Kurulum, firma, modüller ve ürün ağacı
17–22 Simülasyon, akış, stok, testler, sorunlar ve sonuç
23–24 Kaynakça ve ekler

## 3. Özet
Bu çalışmada, ofis mobilyası üreten kurgusal bir işletme için siparişe bağlı üretim tasarlanmıştır. Senaryo, Atlas Teknoloji'nin on çalışma masası talebini CRM fırsatından müşteri sevkiyatına kadar izler. Odoo 18 Community ve PostgreSQL 16 için kurulum, ORM otomasyonu ve kabul betikleri hazırlanmıştır. Canlı simülasyonda on masa üretildi ve teslim edildi. Kabul testi izole geri yükleme sonrasında da geçti.

## 4. Projenin amacı ve kapsamı
Amaç, satış talebinin üretim emrine nasıl dönüştüğünü ve fiziksel miktarların depo hareketleriyle nasıl izlendiğini göstermektir. İnsan kaynakları, CRM, satış, malzeme yönetimi, üretim, kişiler ve destekleyici satın alma kapsamdadır.

## 5. ERP sistemlerinin tanımı
Kurumsal kaynak planlama, işletmenin bölümlerindeki veri ve süreçleri ortak bir işlem modeli altında toplar. Bu örnekte müşteri talebinin üretim ve teslimatla ilişkilendirilmesi, bilgi sürekliliğini ve operasyonel izlenebilirliği sağlar.

## 6. Odoo ERP'nin tercih edilme nedenleri
Community sürümünün açık kaynak kodu iş modelleri ve durum geçişlerinin incelenmesine olanak tanır. Modüler yapısı stok, CRM ve üretimin aynı veritabanı üzerinde değerlendirilmesini sağlar.

## 7. Kullanılan teknolojiler
Hedef ortam CachyOS, Docker Compose, Odoo 18 Community ve PostgreSQL 16'dır. Proje otomasyonu Bash ve Python kullanır. Odoo ORM, iş kurallarıyla uyumlu kayıt oluşturma ve iş akışı çağrıları için seçilmiştir.

## 8. Sistem mimarisi
Tarayıcı → 127.0.0.1:8069 → Odoo → Compose ağı → PostgreSQL.
Uygulama dosyaları ve PostgreSQL verileri ayrı kalıcı volume'larda tutulacak şekilde yapılandırılmıştır. PostgreSQL için ana makine portu yayımlanmaz. Uygulama ve küme yöneticisi ayrı veritabanı kimlikleri kullanır.

## 9. Kurulum ve yapılandırma
Compose dosyası ile DB başlangıç betiği hazırlanmıştır. Yerel gizli değerler çalışma dizinindeki 0600 izinli .env dosyasında üretilmiştir. Uygulamanın 8069 portuna açılmasından önce demo verileri kapalı modül kurulumu ve yönetici parolası ayarı tasarlanmıştır. Dil Türkçe, para birimi TRY ve saat dilimi Europe/Istanbul olarak belirlenmiştir.

## 10. Sanal firma tanıtımı
Nova Mobilya Sanayi ve Ticaret Ltd. Şti., İstanbul merkezli kurgusal bir ahşap ofis mobilyası üreticisidir. Örnek adresi info@novamobilya.example olarak belirlenmiştir. Senaryo verileri kurgu amacıyla tanımlanmıştır.

## 11. İnsan Kaynakları modülü
Yönetim, İnsan Kaynakları, Üretim, Satış ve Pazarlama, Depo ve Lojistik ile Satın Alma departmanları tanımlanmıştır. Otomasyon on çalışanı görev ve departmanla eşleştirir. Ahmet Yılmaz üst yönetici, Mehmet Demir üretim operatörlerinin, Burak Şahin lojistik personelinin ve Ayşe Çelik satış temsilcisinin yöneticisi olarak modellenmiştir.

## 12. CRM modülü
Atlas Teknoloji Ltd. Şti. ve yetkilisi Kerem Aksoy müşteri senaryosunda yer alır. Fırsatın beklenen geliri 45.000 TL'dir. Tasarlanan geçişler Yeni → Nitelikli → Teklif → Kazanıldı biçimindedir.

## 13. Satış modülü
NOVA-DEMO-001 referanslı senaryo on adet NOVA-MASA-001 ürünü ve 4.500 TL birim fiyat kullanır. Akademik örnekte fiyatlara %20 vergi sonradan uygulanır. Hesaplanan vergi hariç tutar 45.000 TL, vergi 9.000 TL ve genel toplam 54.000 TL'dir.

## 14. Malzeme Yönetimi modülü
Açılış bakiyesi depo giriş transferiyle, tüketim üretim hareketiyle, teslimat müşteri çıkışıyla modellenmiştir. Ayrı satın alma örneği beş ahşap tabla için taslak teklif talebidir. Bu örnek 4.250 TL vergi hariç maliyeti gösterir ve ana senaryoya stok girişi eklemez.

## 15. Üretim modülü
MTO ve Manufacture rotalarının sipariş onayıyla üretim talebi üretmesi hedeflenir. Malzeme hazırlama, ahşap yüzey işleme, montaj, vernikleme, son kontrol ve ambalajlama altı Community iş emrine ayrılmıştır. Son kontrol, iş merkezi operasyonu olarak ele alınmıştır.

## 16. Ürün ağacı
Bir masa için 1 ahşap tabla, 4 metal masa ayağı, 16 montaj vidası, 0,25 litre vernik ve 1 ambalaj kutusu kullanılır. On masa için ihtiyaç sırasıyla 10, 40, 160, 2,5 litre ve 10 birimdir.

## 17. Siparişten sevkiyata tam döngü simülasyonu
Betik teklif, sipariş onayı, üretim ve sevkiyat olmak üzere dört kalıcı aşama kullanır. Satış onayı tedarik talebini oluşturacak şekilde tasarlanmıştır. Üretim bitişinde mamul stoku on, sevkiyat bitişinde sıfır olmalıdır. Son kabul sorgusu satış satırında teslim edilen miktarı ve CRM fırsatının kazanılmasını kontrol eder.

## 18. Süreç akış diyagramları
Talep → CRM → Teklif → Satış siparişi
Satış siparişi → Üretim emri → Malzeme rezervasyonu
Rezervasyon → Altı operasyon → Mamul girişi
Mamul girişi → Teslimat rezervasyonu → Sevkiyat → Kazanılan fırsat
İlişki denetimi CRM–satış bağlantısını ve üretimden teslimata öncül stok hareketini esas alır.

## 19. Stok ve maliyet analizleri
Hedef son stoklar tabla 90, ayak 360, vida 1.840, vernik 97,5 litre ve kutu 90'dır. Gözlenen mamul stoku 0 → 10 → 0 biçimindedir.
Masa başına 850 + 1.000 + 80 + 25 + 75 = 2.030 TL doğrudan malzeme maliyeti hesaplanmıştır. On masa için 20.300 TL maliyet ve 24.700 TL malzeme maliyeti sonrası satış farkı elde edilir. Fark, işçilik ve genel giderleri kapsamadığı için net kâr olarak yorumlanamaz.

## 20. Test sonuçları
Odoo 18 ve PostgreSQL 16 servisleri sağlıklı, giriş sayfası HTTP 200. 23 servis ve ORM kabul kontrolü geçti.
CRM 1 | Satış S00002 | Üretim WH/MO/00001 | Sevkiyat WH/OUT/00001. Model kimlikleri: CRM 1, satış 2, üretim 1, sevkiyat 2.
İkinci çalıştırmada bir açılış girişi ve aynı satış siparişi korundu. Yedek, ayrı Compose projesinde geri yüklendi ve aynı ORM kontrollerinden geçti.
Testlerin madde bazında durumu docs/test_results.md dosyasındadır.

## 21. Karşılaşılan sorunlar ve çözümleri
Docker soketi ilk sorguyu reddetti. Onaylı sorgu, Desktop projesindeki PostgreSQL servisinin sağlıklı olduğunu ve Odoo giriş sayfasının HTTP 500 verdiğini gösterdi. Odoo durdurulup temel şema ve Community modülleri mevcut Nova veritabanında kuruldu. Varsayılan Docker bağlamında Nova servisi görülmedi.

## 22. Sonuç ve değerlendirme
Nova senaryosu CRM fırsatını siparişe, üretime ve teslimata bağladı. Üretim ve altı iş emri tamamlandı, on masa teslim edildi ve fırsat kazanıldı. İlk çalıştırmada dört işlem aşaması gerçek Odoo arayüzünden belgelendi.

## 23. Kaynakça
Odoo S.A. Odoo 18.0 Documentation. https://www.odoo.com/documentation/18.0/
Odoo S.A. Odoo 18 Community kaynak kodu. https://github.com/odoo/odoo/tree/18.0
Odoo S.A. Replenish on Order (MTO). https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/replenishment/mto.html
Odoo S.A. One-step manufacturing. https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/manufacturing/basic_setup/one_step_manufacturing.html

## 24. Ekler
Ek A. Kurulum ve mimari belgeleri docs/installation.md ve docs/architecture.md.
Ek B. Uygunluk ve kabul tabloları docs/compliance.md ve docs/test_results.md.
Ek C. Canlı demo ve sözlü savunma docs/live_demo.md.
Ek D. Dört işlem aşamasından alınan 18 gerçek Odoo ekranı.

![01 odoo ana ekran](../screenshots/01-odoo-ana-ekran.png)

![02 firma bilgileri](../screenshots/02-firma-bilgileri.png)

![03 departmanlar](../screenshots/03-departmanlar.png)

![04 calisanlar](../screenshots/04-calisanlar.png)

![05 urun karti](../screenshots/05-urun-karti.png)

![06 hammadde stoklari](../screenshots/06-hammadde-stoklari.png)

![07 urun agaci](../screenshots/07-urun-agaci.png)

![08 crm firsati](../screenshots/08-crm-firsati.png)

![09 satis teklifi](../screenshots/09-satis-teklifi.png)

![10 satis siparisi](../screenshots/10-satis-siparisi.png)

![11 uretim emri](../screenshots/11-uretim-emri.png)

![12 hammadde tuketimi](../screenshots/12-hammadde-tuketimi.png)

![13 tamamlanan uretim](../screenshots/13-tamamlanan-uretim.png)

![14 sevkiyat emri](../screenshots/14-sevkiyat-emri.png)

![15 tamamlanan sevkiyat](../screenshots/15-tamamlanan-sevkiyat.png)

![16 son stok durumu](../screenshots/16-son-stok-durumu.png)

![17 kazanilan firsat](../screenshots/17-kazanilan-firsat.png)

![18 teslim edilen siparis](../screenshots/18-teslim-edilen-siparis.png)
