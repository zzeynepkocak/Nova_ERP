# Göreve Göre Odoo Çalışma Alanları ve Canlı Kabul

## Amaç ve güvenlik sınırları

`addons/nova_role_dashboard` Odoo 18 Community'nin OWL istemci aksiyonu, standart uygulama grupları ve ORM/ACL denetimleriyle rol bazlı başlangıç panelleri sunar. Var olan kullanıcıları, parolaları, çalışanları, satış/üretim/stok kayıtlarını silmez veya yeniden oluşturmaz. Kurulum kancası yalnızca standart iş gruplarına ilave gizli Nova rol grubunu ve başlangıç aksiyonunu yazar. Atama örneği olarak yalnız `NOVA-DEMO-001` siparişine bağlı mevcut, daha önce atanmamış iş emirlerini Can ve Ece arasında böler; aynı siparişin atanmamış çıkış teslimatını Mert'e atar. Durum, adet, stok hareketi ve parola alanlarına yazmaz.

Odoo arayüzündeki menüyü gizlemek tek başına güvenlik değildir. `models/assigned_access.py` doğrudan ORM/RPC aramalarına, kayıt okumalarına ve yapılandırma yazmalarına kullanıcı/rol kontrolü ekler. Can/Ece yalnız `nova_assigned_user_id` ile kendilerine verilmiş iş emirlerini ve bu emirlere bağlı üretimleri görebilir; MRP personeli depo transferlerini okuyamaz. Mert yalnız `user_id` alanı kendisi olan transferleri görür; yeni transfer oluşturma/silme, transfer yönü ve depo yapılandırması değişikliği reddedilir. Selin'in müşteri aramaları kendisine atanmış firma ve bu firmaların kişileriyle sınırlandırılır; yeni müşteri oluşturduğunda sorumlusu kendisi olur ve portföyü başkasına aktaramaz. Diğer uygulamalarda Odoo'nun kurulu standart ACL ve kayıt kuralları yürürlüktedir.

Hiçbir demo çalışana `base.group_system` veya `base.group_erp_manager` verilmez. Özel atama kontrolleri sadece Nova üretim operatörü, Nova depo operatörü ve Nova satış temsilcisi rollerine uygulanır. HR yöneticisi ve uygulama yöneticileri standart Odoo ACL'lerini kullanır.

## Kullanıcı–arayüz–yetki matrisi

| Kullanıcı | Çalışma alanı | Ana ekran içeriği | Ek standart yetkiler / sınırlar |
|---|---|---|---|
| Ahmet Yılmaz | Genel Müdür Paneli | Satış tutarı, müşteriler, bekleyen/onaylı siparişler, üretim, iç stok, kritik stok, sevkiyat, CRM fırsatları, 10 demo çalışan ve 6 departman | CRM, Satış, Satın Alma, Üretim, Envanter, İK ve Kişiler; kurulu Spreadsheet Dashboard rapor aksiyonu; teknik yönetici değil |
| Elif Kaya | İnsan Kaynakları Paneli | Toplam/aktif çalışan, departman, pozisyon; izin kartı yalnız `hr.leave` modeli kuruluysa | Çalışan, departman ve pozisyon yönetimi; satış/üretim/satın alma yöneticisi grubu yok |
| Mehmet Demir | Üretim Yönetim Paneli | Üretim durumları, reçeteler, iş merkezleri, iş emirleri ve hammadde hareketleri | Üretim yöneticisi ve gerekli standart stok okuma/işlem grubu |
| Ayşe Çelik | Satış Paneli | Satış tutarı, teklif/sipariş durumları, CRM fırsatları, müşteriler, ekip ve aktiviteler | CRM/Satış yöneticisi, Kişiler, satış raporlama aksiyonu |
| Burak Şahin | Depo Yönetim Paneli | İç stok, reçeteden türetilen hammadde/mamul ayrımı, kritik stok, gelen/giden transferler, sevkiyat, hareketler | Stok yöneticisi |
| Deniz Aydın | Satın Alma Paneli | Tedarikçiler, RFQ/bekleyen ve onaylı siparişler, geçmiş, stok noktaları ve miktarları | Satın alma kullanıcısı; üretim emirlerini değiştirme ve teknik ayarlar yok |
| Can Arslan | Atanmış Üretim İşlerim | Kendisine atanmış üretim/iş emirleri, talimat, durum, ilişkili malzeme | Yalnız atanan işlerde operasyon başlatma/durum güncelleme; iş emri/üretim yapılandırması oluşturma/değiştirme yok |
| Ece Koç | Atanmış Üretim İşlerim | Can ile aynı görünüm; kendi atamaları Can'den ayrıdır | Can ile aynı seviyede, yalnız Ece'ye atanmış iş emirleri |
| Mert Özkan | Atanmış Depo İşlerim | Atanmış gelen/giden transfer, sevkiyat ve teslimat, ürün/stok bağlantıları | Yalnız kendisine atanmış transferleri işler; depo yapılandırması ve kritik stok eşiği değişikliği yok |
| Selin Yıldız | Satış Çalışma Alanım | Kendi fırsat/müşteri/aktivite/teklif/sipariş kayıtları | Müşteri ve CRM oluşturabilir; müşteri portföyü, teklif ve sipariş erişimi Odoo ACL/kayıt kurallarıyla sınırlı |

## Hangi kart ne gösterir?

- Kart sayıları ve tutar, o anki kullanıcı oturumunda ORM üzerinden okunur; kart tıklaması aynı domaine göre Odoo liste/form ekranına gider.
- Kullanıcının okuyamadığı bir model için `—` gösterilir; bu, sıfır kayıt gibi gösterilmez.
- `Toplam satış`, şirket para biriminde onaylı/tamamlanmış siparişlerin toplamıdır.
- `Depodaki miktar`, iç lokasyonlardaki `stock.quant.quantity` toplamıdır. Hammaddeler reçete bileşenlerinden; mamuller reçete bitmiş ürünlerinden ayrıştırılır.
- `Kritik stok`, aktif ikmal kuralları içinde ürünün eldeki miktarı asgari seviyeye eşit/altında olanların sayısıdır.
- Kurulu modüller arasında İzinler (Time Off) yoktur: `hr.leave` bulunmadığı için izin özelliği/menüsü ve KPI üretilmez.
- Uygulama göstergeleri raporlama kartlarıdır; Odoo'da olmayan gerçek zamanlı finansal/üretim tahmini veya kaydedilmemiş çalışan verisi varmış gibi sunulmaz.

## Kurulum ve tekrar çalıştırma

Mevcut veritabanı ve 0600 izinli `.nova-users.json` gereklidir. Betik önce veritabanı ve filestore yedeği alır, sonra yalnız bu eklentiyi kurar, Odoo web servisini geri başlatır ve canlı kabulü çalıştırır:

```bash
./scripts/install_role_dashboard.sh
```

Parola dosyası okunur fakat içerik hiçbir çıktıda yazdırılmaz. Betik kullanıcı parolası değiştirmez. Başarısız bir modül kurulumu sonrasında web servisi yeniden başlatılır; yedek `backups/` altında kalır. Veritabanı sıfırlama, volume silme veya `docker compose down -v` kullanılmaz.

## Canlı doğrulama komutları

```bash
./tests/acceptance_person1.sh
printf '%s\n' 'exec(compile(open("/opt/nova/verify_role_security.py", encoding="utf-8").read(), "/opt/nova/verify_role_security.py", "exec"), globals())' | docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya --no-http
python3 tests/live_role_ui.py
```

`verify_role_security.py` Odoo'da rol, çalışan bağlantısı, başlangıç aksiyonu, role göre atama sınırı ve yasak yapılandırma yazımını salt okunur/rollback ile test eder. `live_role_ui.py` yerel parola kasasını kullanarak her hesabı ayrı cookie oturumunda doğrular; parola veya cookie yazdırmaz/kaydetmez. İstemci girişini, rol paneli RPC'sini ve menü görünürlüğünü her kişi için ayrı PASS/FAIL raporlar. Gerçek iş emri başlatma, sipariş oluşturma, stok hareketi veya sevkiyat tamamlama testi yapılmaz; mevcut bitmiş iş akışı değiştirilmemelidir. Canlı testte doğrulanmayan işlev başarı diye işaretlenmez.

## Kullanıcı başına ekran görüntüsü kontrol listesi

Her satırı kullanıcıyla ayrı Odoo oturumu açarak alın. Parola, `.env`, parola kasası veya kişisel olmayan kimlik bilgileri görüntüye girmemelidir. Ekran görüntülerini `screenshots/` altında oluşturun; bu liste kanıt dosyasının kendisi değildir.

| Kontrol | Görüntü adı | Kanıt |
|---|---|---|
| Ahmet Yılmaz | `24-ahmet-genel-mudur-paneli.png` | Genel KPI'lar, iş uygulamaları ve rapor kısayolu |
| Elif Kaya | `25-elif-ik-paneli.png` | Çalışan, departman, pozisyon ve organizasyon menüleri |
| Mehmet Demir | `26-mehmet-uretim-paneli.png` | Üretim emirleri, BOM, iş merkezi ve iş emirleri |
| Ayşe Çelik | `27-ayse-satis-paneli.png` | CRM, teklif/sipariş, müşteri, ekip ve rapor kısayolu |
| Burak Şahin | `28-burak-depo-paneli.png` | Stok, kritik seviye, giriş/çıkış, sevkiyat ve hareketler |
| Deniz Aydın | `29-deniz-satin-alma-paneli.png` | Tedarikçi, RFQ/sipariş ve stok görünümü |
| Can Arslan | `30-can-atanmis-uretim.png` | Can'a atanmış iş emirleri ve talimatlar; Ece işleri görünmemeli |
| Ece Koç | `31-ece-atanmis-uretim.png` | Ece'ye atanmış iş emirleri; Can işleri görünmemeli |
| Mert Özkan | `32-mert-atanmis-depo.png` | Mert'e atanmış transferler; atanmayan işler görünmemeli |
| Selin Yıldız | `33-selin-satis-portfoyu.png` | Selin müşterileri/fırsatları ve kendi satış çalışma alanı |

## Mevcut kapsam ve sınırlamalar

Canlı sistemde 10 kullanıcı, çalışan, departman ve pozisyonlar önceden mevcuttur. Mevcut veritabanında 1 satış siparişi, 1 üretim emri, 6 tamamlanmış iş emri ve 2 tamamlanmış teslimat vardır. `purchase.order` şu anda boş; satın alma panelinde sipariş sayısı doğru olarak 0 görünür. İzin modeli kurulu değildir. Teklif, üretim, çalışan izin başlangıç tarihleri veya başka veri mevcut değilse yeni örnek kayıtlar yaratılmaz.
