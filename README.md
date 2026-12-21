# Nova Mobilya ERP

Odoo 18 Community üzerinde kurgusal bir mobilya üreticisinin müşteri talebinden teslimata kadar iş akışını inceleyen dönem projesi. Teslim tarihi 21 Aralık 2026.

Odoo 18 Community ve PostgreSQL 16, 30 Kasım 2026'da Nova Compose projesinde çalıştırıldı. Dört simülasyon aşaması gerçek Odoo ekranlarıyla belgelendi.

## Gereksinimler ve kurulum

CachyOS, Docker Engine veya Docker Desktop, Compose, Bash, Python 3, curl, flock, tar ve sha256sum. İlk kurulumda Docker Hub erişimi ve boş localhost:8069 gerekir. Yalnızca Docker erişimi bulunan normal kullanıcı terminalinde çalıştırın.

```bash
cd ~/nova-mobilya-erp
./scripts/setup.sh
NOVA_PAUSE=1 ./scripts/run_workflow.sh
./scripts/backup.sh
./tests/acceptance.sh
```

Beklemesiz simülasyon için `./scripts/run_workflow.sh` kullanın. Mevcut senaryo kaldığı aşamadan ilerler. Tamamlanmış veritabanında yeniden çalıştırıldığında stok hareketlerini yinelemez. Teklif ve sevkiyat ara durumları için ilk çalıştırmada duraklatmayı kullanın.

[Odoo giriş ekranı](http://localhost:8069/web/login) açıldığında kullanıcı adı `admin`, parola yerel `.env` içindeki `ODOO_ADMIN_PASSWORD` değeridir. Servis Türkçe, saat dilimi Europe/Istanbul ve firma para birimi TRY olarak yapılandırılmak üzere hazırlanmıştır.

## İşletim

- Başlatma ve sağlık kontrolleri `docker compose up -d --wait`
- Durdurma `docker compose stop`
- Durum ve günlükler `docker compose ps` ve `docker compose logs --tail=150 db odoo`
- İzole geri yükleme `./scripts/restore.sh backups/nova-TARIH.tar.gz`. Test projesi ayrı volume kullanır ve HTTP portu yayımlamaz. Başarılı doğrulamadan sonra test veritabanı durdurulur.
- Yedekleme Odoo'yu kısa süre durdurur, PostgreSQL özel biçim dökümünü ve filestore'u bir arşive alır. Yedek geri yüklemesi yalnızca güvenilen proje arşivleriyle uygulanmalıdır.
- Erişim reddinde `docker context show` ve `docker info` kontrol edilir. Port çakışmasında `ss -ltn 'sport = :8069'` kullanılır. Parolaları içeren `.env` veya genişletilmiş Compose yapılandırmasını paylaşmayın.

## Modüller ve kanıtlar

Çalışanlar organizasyonu, CRM Atlas fırsatını, Satış teklif ve siparişi, Envanter giriş ve teslimatı, Üretim reçete ve iş emirlerini, Satın Alma ayrı RFQ örneğini, Kişiler müşteri ve yetkiliyi kapsar.

- [Kurulum](docs/installation.md), [mimari](docs/architecture.md) ve [simülasyon](docs/simulation.md)
- [Ekran görüntüsü adımları](docs/screenshots.md), [canlı demo ve sorular](docs/live_demo.md)
- [Uygunluk tablosu](docs/compliance.md), [kabul sonuçları](docs/test_results.md) ve [ilerleme](docs/progress.md)
- [Rapor PDF](rapor/Nova-Mobilya-ERP.pdf), [düzenlenebilir rapor DOCX](rapor/Nova-Mobilya-ERP.docx) ve [14 slaytlık PPTX](sunum/Nova-Mobilya-ERP.pptx)

## İş Paketi 1: Sistem Yönetimi ve İnsan Kaynakları (19 Aralık 2026)

Birinci kişi için şirket, altı departman, on çalışan, on ayrı iş kullanıcısı ve göreve uygun standart Odoo uygulama gruplarını yöneten bağımsız kurulum eklenmiştir. Mevcut proje dizininde, .env ve volume'ları koruyarak:

```bash
python3 tests/test_person1_static.py
./scripts/setup_person1.sh
./tests/acceptance_person1.sh
./scripts/backup.sh
backup=$(ls -t backups/nova-*.tar.gz | head -n 1)
./scripts/restore.sh "$backup" system
```

Ayrıntılar: [İş Paketi 1 teknik kılavuzu](docs/person1.md) ve [İş Paketi 1 raporu](rapor/Is_Paketi_1_Raporu.pdf). Yeni iş kullanıcıları yalnızca yerel demo ortamı içindir. .nova-users.json dosyası gizlidir; tekrar kurulum bu dosyadaki parolaları uygular. Yeni canlı testler Docker'lı hedef ortamda yapılmalıdır; önceki PDF/DOCX, sunum ve iki teslim tar.gz dosyası 30 Kasım döneminin arşividir ve yeni iş paketi değişikliklerini içermez.

## Göreve göre kullanıcı çalışma alanları

Odoo 18 üzerinde rol bazlı Türkçe ana paneller ve kayıt düzeyinde atama sınırları için [çalışma alanları ve canlı kabul kılavuzuna](docs/role_dashboards.md) bakın. Mevcut veritabanı/filestore korunarak kurulum ve 10 hesaba ayrı ayrı giriş/panel/menü testi:

```bash
./scripts/install_role_dashboard.sh
```

Eklenti `.nova-users.json` içeriğini görüntülemez ve kullanıcı parolalarını değiştirmez. Kurulum öncesinde yeni yerel yedek alır. Uygulama/ACL ve canlı doğrulama kapsamı, mevcut modül sınırlamaları ve her kullanıcının ekran görüntüsü kontrol listesi kılavuzda açıklanmıştır.

## 21 Aralık 2026 - Kullanıcı, çalışan, müşteri ve CRM tamamlaması

Canlı Odoo veritabanında 10 iş kullanıcısı ve 10 çalışan eşleştirildi, 6 departman ve yönetici hiyerarşisi doğrulandı. Beş demo müşteri oluşturuldu veya mevcut kayıtlara uzlaştırıldı: Atlas Teknoloji A.Ş., Mavi Ofis Tasarım Ltd. Şti., Kent Mimarlık A.Ş., Ada Eğitim Kurumları ve Eksen Yazılım ve Danışmanlık Ltd. Şti.

Atlas fırsatıyla S00002 satış siparişi ve `NOVA-MASA-001` ürünü birbirine bağlandı. Fırsat adı `10 Adet Nova Ahşap Çalışma Masası Siparişi`, miktar 10, birim fiyat 4.500 TL ve toplam 54.000 TL (9.000 TL KDV dahil) olarak korunuyor. Mevcut üretim, stok ve sevkiyat kayıtları bozulmadı.

Tekrarlanabilir konfigürasyon: `scripts/configure_person1.py`. Ayrıntılı canlı doğrulama: `scripts/verify_person1_extended.py`. Parolalar `.nova-users.json` dosyasında tutulur ve hiçbir rapor veya ekranda açık metin olarak gösterilmez.
