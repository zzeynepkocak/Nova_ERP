# İş Paketi 1 - Sistem Yönetimi ve İnsan Kaynakları

Sorumlu: Zeynep Koçak (ad/numara ve ders bilgilerini teslimden önce doğrulayın).  
Proje: Nova Mobilya ERP | Odoo 18 Community, PostgreSQL 16 | 19 Aralık 2026

## 1. Kapsam ve durum

30 Kasım 2026 tarihli depo Docker Compose, firma, 6 departman, 10 çalışan, iş akışı ve yedekleme betiklerini, ayrıca 18 Odoo ekranını içerir. Önceki kabul sonuçları docs/test_results.md dosyasında saklanmıştır. Yeni iş paketi, bu yapıya 10 ayrı iş kullanıcısı, çalışan-kullanıcı ilişkisi, görev temelli erişim denetimi ve bağımsız kabul/geri yükleme testi ekler. İkinci ve üçüncü kişinin sipariş, üretim ve sevkiyat iş kayıtlarını değiştirmez.

| Görev | Uygulama / kanıt |
|---|---|
| Docker ve Compose | Var olan Docker Compose, servisler, sağlık kontrolleri |
| Odoo ve veritabanı | scripts/setup.sh, scripts/install_modules.py, config/init-db.sh |
| Modüller | CRM, Satış, Üretim, Envanter, Satın Alma, Çalışanlar, Kişiler |
| Firma | Nova Mobilya Sanayi ve Ticaret Ltd. Şti., İstanbul, Türkiye, TRY |
| Kullanıcı ve yetki | scripts/system_roles.json, scripts/seed_system.py |
| İnsan Kaynakları | 6 departman, 10 çalışan, pozisyon, yönetici ve üst departman |
| Yedek ve güvenlik | scripts/backup.sh, scripts/restore.sh ... system, gizli dosyalar |
| Entegrasyon | Kurulu modüller ve model bağlantıları, mevcut tam döngü testi |
| Rapor | rapor/Is_Paketi_1_Raporu.pdf ve bu teknik kılavuz |

## 2. Çalıştırma (CachyOS)

**Mevcut Nova kurulumunuz varsa:** güncellenmiş dosyaları mevcut proje dizinine kopyalayın. Mevcut .env, .nova-users.json, yedek, günlük ve Docker volume'larını koruyun. Yeni bir .env oluşturarak eski PostgreSQL volume'una bağlanmayın. Aynı Compose proje adıyla ikinci kurulum başlatmayın. docker compose down -v kullanmayın.

Mevcut proje klasöründe:

```bash
docker context show
docker compose version
docker compose ps
python3 tests/test_person1_static.py
./scripts/setup_person1.sh
./tests/acceptance_person1.sh
./scripts/backup.sh
backup=$(ls -t backups/nova-*.tar.gz | head -n 1)
./scripts/restore.sh "$backup" system
```

.env yoksa ve proje gerçekten yeni ise setup_person1.sh standart kurulum betiğini çağırır, modülleri yükler ve ardından İK/kullanıcı kayıtlarını hazırlar. .env var ama veritabanı henüz kurulmamışsa önce ./scripts/setup.sh çalıştırın. Mevcut, sağlıklı Nova kurulumunda modülleri tekrar kurmak gerekmez. Parola dosyalarının izinleri 0600 olmalıdır. Gerekliyse chmod 600 .env .nova-users.json kullanın (dosyalar oluşturulduktan sonra).

setup_person1.sh birinci iş paketi içindir. Ürün ve iş akışı oluşturmaz. Daha önce tamamlanmış senaryonun bütünleşik testi ayrı olarak ./tests/acceptance.sh ile yapılabilir. Hem birinci hem diğer iş paketleri için son yedek doğrulaması gerektiğinde restore modunu all seçin. Sıfırdan oluşturulan yalnızca İK veritabanında tam iş akışı testi beklenen şekilde tamamlanmaz.

## 3. Giriş ve kullanıcı matrisi

Odoo: http://127.0.0.1:8069/web/login. Sistem yöneticisinin kullanıcı adı admin; parola mevcut yerel .env içindedir. İş kullanıcılarının ayrı rastgele parolaları .nova-users.json dosyasındadır. Bu dosyaları ve çıktılarındaki parolaları kimseye göndermeyin. Kullanıcı adları demo amaçlı .example alanındadır; gerçek e-posta gönderimi yoktur. Betik aynı yerel parola dosyasıyla tekrar çalıştırıldığında aynı kullanıcıları günceller, mükerrer kullanıcı oluşturmaz; yönetilen demo hesaplarının yetkileri ve parolaları dosyadaki değerlere yeniden eşitlenir. Elle yapılan parola/yetki değişiklikleri tekrar çalıştırmada geri alınır. Dosya kaybolursa yeni parolalar üretilip demo hesaplarına uygulanır; mevcut hesapların yalnızca doğru çalışanla eşleşmesi durumunda güncellemeye izin verilir.

| Çalışan | Departman | Pozisyon | Üst yönetici | ERP yetkisi |
|---|---|---|---|---|
| Ahmet Yılmaz | Yönetim | Genel Müdür | - | İK, üretim, satış, depo, satın alma yönetimi |
| Elif Kaya | İnsan Kaynakları | İK Uzmanı | Ahmet | İK yöneticisi |
| Mehmet Demir | Üretim | Üretim Müdürü | Ahmet | Üretim yöneticisi |
| Ayşe Çelik | Satış ve Pazarlama | Satış Müdürü | Ahmet | CRM/Satış yöneticisi |
| Burak Şahin | Depo ve Lojistik | Depo Sorumlusu | Ahmet | Envanter yöneticisi |
| Deniz Aydın | Satın Alma | Satın Alma Uzmanı | Ahmet | Satın alma kullanıcısı |
| Can Arslan | Üretim | Üretim Operatörü | Mehmet | Üretim kullanıcısı |
| Ece Koç | Üretim | Üretim Operatörü | Mehmet | Üretim kullanıcısı |
| Mert Özkan | Depo ve Lojistik | Lojistik Personeli | Burak | Envanter kullanıcısı |
| Selin Yıldız | Satış ve Pazarlama | Satış Temsilcisi | Ayşe | CRM/Satış kullanıcısı (kendi belgeleri) |

Ahmet dâhil hiçbir demo iş kullanıcısına Odoo sistem ayarları veya kullanıcı erişim yönetimi grubu atanmaz. Standart uygulama gruplarına ek olarak `addons/nova_role_dashboard` rol başlangıç ekranları ve sunucu tarafı atama kontrolleri sağlar. Üretim personeli yalnız kendisine atanmış iş emirlerini, depo personeli yalnız kendisine atanmış transferleri görebilir; satış temsilcisinin müşteri portföyü sınırlandırılır. Ayrıntılı güvenlik modeli ve canlı testler [rol çalışma alanları kılavuzunda](role_dashboards.md) bulunur. Bu yerel demo, kurumsal kimlik yönetimi veya internet yayını kapsamı değildir.

```mermaid
flowchart TD
A["Ahmet Yılmaz • Genel Müdür"] --> E["Elif Kaya • İnsan Kaynakları"]
A --> M["Mehmet Demir • Üretim"]
A --> S["Ayşe Çelik • Satış"]
A --> B["Burak Şahin • Depo"]
A --> D["Deniz Aydın • Satın Alma"]
M --> C["Can Arslan"]
M --> K["Ece Koç"]
S --> Y["Selin Yıldız"]
B --> O["Mert Özkan"]
```

## 4. Odoo arayüzünde canlı kanıtların alınması

1. Admin ile giriş yapın; uygulama menüsünü gösterin.
2. Ayarlar > Kullanıcılar ve Şirketler > Şirketler: Nova firma kartı.
3. Çalışanlar > Departmanlar: 6 departman ve yöneticiler.
4. Çalışanlar > Çalışanlar: 10 senaryo çalışanı ve iş e-postaları.
5. Ahmet Yılmaz kartından organizasyon şeması/hiyerarşi; Mehmet ve Ayşe'nin alt ekiplerini gösterin.
6. Ayarlar > Kullanıcılar ve Şirketler > Kullanıcılar: 10 demo giriş hesabını (sistem hesapları hariç) gösterin.
7. Elif Kaya ve Selin Yıldız kullanıcı kartlarında Erişim Hakları sekmesini gösterin.
8. Gizli tarayıcı penceresinde Selin hesabıyla giriş yapın; CRM/Satış uygulamalarını kontrol edin. Yeni kayıt oluşturmayın. Ayarlar üzerinden kullanıcı yönetiminin bulunmadığını veya izin verilmediğini kontrol edin. Çıkış yapın.
9. Elif hesabıyla İnsan Kaynakları erişimini gösterin. Çıkış yapın.
10. logs/person1-acceptance.log ve logs/restore.log sonuçlarını inceleyin. Sadece gerekli PASS/FAIL satırlarını rapora alın.

Yeni ekran görüntülerini kendi Odoo arayüzünüzden alın: 19-kullanicilar.png, 20-ik-yetkileri.png, 21-satis-yetkileri.png, 22-organizasyon.png, 23-satis-oturumu.png. Parola, gizli yapılandırma veya ham günlük ekranı çekmeyin. 01-18 numaralı ekranlar 30 Kasım tarihli önceki kanıtlardır, yeni yetkilerin kanıtı değildir.

## 5. Uygulama tasarımı

Odoo ORM üzerinden hr.department, hr.job, hr.employee, res.users ve res.company modelleri kullanılır. Firma ve HR kurulumunun ayrı fonksiyon olarak ayrılması, satış ve üretim verilerinin yeniden oluşturulmadan İK güncellemelerine izin verir. Hesaplar, görev tanımına göre Odoo'nun standart uygulama gruplarıyla eşleştirilir. Çalışan kaydının user_id alanıyla hesabı ilişkilendirilir; yönetici ilişkileri parent_id alanıyla, departman yöneticileri manager_id ile temsil edilir.

Docker Compose yalnızca 127.0.0.1 adresine Odoo HTTP portunu açar; PostgreSQL portu hosta yayınlanmaz. Odoo DB hesabı kendi veritabanına sahip olup küme yönetici yetkisine sahip değildir. Veritabanı listesi kapalıdır. .env ve kullanıcı parola dosyaları Git kapsamı dışındadır. PostgreSQL dump ve filestore aynı yedek arşivi içerisinde SHA-256 doğrulamasıyla tutulur. Geri yükleme farklı Compose projesinde gerçekleştirilir ve HTTP portu açılmaz. Bu, yerel ödev için bir güvenlik temeli olup internet yayını, TLS sertifikası veya kurumsal erişim yönetimi kapsamında değildir.

CRM fırsatı ile satış siparişi, satış siparişi ile sevkiyat, üretim ile stok hareketi ve satın alma ile ürün ilişkileri ORM model alanları üzerinden kontrol edilir. Satıştan teslimata gerçek kayıt bağlantılarının kontrolü orijinal verify_workflow.py dosyasındadır; ikinci ve üçüncü iş paketleri tamamlandığında çalıştırılır.

## 6. Doğrulama durumu

21 Aralık 2026'da Odoo 18.0 / PostgreSQL 16 canlı ortamında 10 kullanıcı, çalışan bağlantıları, departman, pozisyon ve yönetici hiyerarşisi salt okunur kontrol edildi; mevcut kabul testi 105/105 ORM kontrolü geçti. Rol panellerinin yeni canlı kabul sonuçları `docs/test_results.md` içinde ayrıca raporlanır. Odoo içinde bulunmayan izin modeli ve boş satın alma sipariş tablosu varmış gibi gösterilmez. Her canlı kullanıcı girişi ve yetki testi kullanıcı bazında PASS/FAIL kaydedilir.

## 7. Kaynaklar

- Odoo 18 resmî kullanıcı yönetimi: https://www.odoo.com/documentation/18.0/applications/general/users.html

## 8. 21 Aralık 2026 kullanıcı, çalışan, müşteri ve CRM tamamlaması

`scripts/configure_person1.py` mevcut kullanıcıları ve çalışanları silmeden ad, e-posta, şirket, departman, pozisyon, telefon, hiyerarşi ve CRM atamalarını uzlaştırır. `.nova-users.json` içindeki parolalar okunmaz veya değiştirilmez.

Canlı veride beş demo müşteri tutulur: Atlas Teknoloji A.Ş., Mavi Ofis Tasarım Ltd. Şti., Kent Mimarlık A.Ş., Ada Eğitim Kurumları ve Eksen Yazılım ve Danışmanlık Ltd. Şti. Atlas fırsatı `10 Adet Nova Ahşap Çalışma Masası Siparişi` adıyla S00002 siparişine ve `NOVA-MASA-001` ürününün 10 adet satırına bağlanır. Satış sorumlusu Selin Yıldız, satış yöneticisi Ayşe Çelik olarak atanır.

Önerilen canlı doğrulama:

```bash
./scripts/setup_person1.sh
./tests/acceptance_person1.sh
printf '%s\n' 'exec(compile(open("/opt/nova/verify_person1_extended.py", encoding="utf-8").read(), "/opt/nova/verify_person1_extended.py", "exec"), globals())' | docker compose exec -T odoo /entrypoint.sh odoo shell -d nova_mobilya --no-http --max-cron-threads=0
./tests/acceptance.sh
```

Bu kapsamda müşteri portali, iç kullanıcı veya gerçek kişiye ait iletişim verisi oluşturulmaz.
