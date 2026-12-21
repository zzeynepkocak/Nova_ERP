# Nova Mobilya Sanayi ve Ticaret Ltd. Şti. — ERP Uygulama Projesi Raporu

## 1. Proje Özeti ve Amaç

Bu proje, **Nova Mobilya Sanayi ve Ticaret Ltd. Şti.** için açık kaynaklı **Odoo ERP** platformu üzerinde uçtan uca bir kurumsal kaynak planlama sisteminin kurulmasını, yapılandırılmasını ve gerçekçi bir iş senaryosuyla doğrulanmasını amaçlamaktadır.

Sistem, **Docker** altyapısı üzerinde çalışacak şekilde kurgulanmış; temel kurulum, organizasyon yapısı, ürün kataloğu, ürün reçeteleri (BoM), CRM, satış, üretim, stok ve sevkiyat süreçleri tek bir entegre platformda birleştirilmiştir.

---

## 2. Teknik Altyapı ve Kurulum

* **ERP Platformu:** Odoo (Docker & Docker Compose ortamında)
* **Veritabanı:** PostgreSQL (`nova_mobilya`)
* **Erişim Adresi:** `http://127.0.0.1:8069`
* **Otomasyon ve Veri Yönetimi:** `scripts/` dizini altındaki Python ve shell betikleri (`seed_data.py`, `person2.py`, `person3.py`, `odoo shell`)

Sistemin ana ekranında Mesajlaşma, Takvim, Kontak, CRM, Satış, Kontrol Panelleri, Faturalama, Satınalma, Stok, Üretim, Çalışanlar, Bağlantı İzleyici, Uygulamalar ve Ayarlar modülleri aktif olarak yapılandırılmıştır.

![Odoo Ana Ekran](screenshots/01-odoo-ana-ekran.png)

### 2.1. Firma Bilgileri

* **Şirket Adı:** Nova Mobilya Sanayi ve Ticaret Ltd. Şti.
* **Konum:** İstanbul, Türkiye
* **E-Posta:** `info@novamobilya.example`
* **Para Birimi:** TRY

![Firma Bilgileri](screenshots/02-firma-bilgileri.png)

---

## 3. Organizasyon Yapısı ve Kullanıcı Yönetimi

### 3.1. Departman Yapısı (6 Departman)

Firma bünyesinde hiyerarşik olarak yapılandırılmış **6 departman** ve bu departmanların yöneticileri tanımlanmıştır:

| Departman Adı | Yönetici | Çalışan Sayısı | Üst Departman |
| :--- | :--- | :---: | :--- |
| **Yönetim** | Ahmet Yılmaz | 2 | — |
| **Depo ve Lojistik** | Burak Şahin | 2 | Administration |
| **İnsan Kaynakları** | Elif Kaya | 1 | Administration |
| **Satın Alma** | Deniz Aydın | 1 | Administration |
| **Satış ve Pazarlama** | Ayşe Çelik | 2 | Administration |
| **Üretim** | Mehmet Demir | 3 | Administration |

![Departmanlar](screenshots/03-departmanlar.png)

### 3.2. Çalışan Listesi ve Organizasyon Şeması (10 Çalışan)

Sistemde toplam **10 çalışan** ve bu çalışanlara bağlı **10 kurumsal kullanıcı hesabı** (`@novamobilya.example`) Türkçe (`Turkish / Türkçe`) dil desteği ile tanımlanmıştır:

| Çalışan Adı | Departman | İş Pozisyonu | Yönetici |
| :--- | :--- | :--- | :--- |
| **Ahmet Yılmaz** | Administration | Genel Müdür | — |
| **Ayşe Çelik** | Administration / Satış ve Pazarlama | Satış Müdürü | Ahmet Yılmaz |
| **Burak Şahin** | Administration / Depo ve Lojistik | Depo Sorumlusu | Ahmet Yılmaz |
| **Can Arslan** | Administration / Üretim | Üretim Operatörü | Mehmet Demir |
| **Deniz Aydın** | Administration / Satın Alma | Satın Alma Uzmanı | Ahmet Yılmaz |
| **Ece Koç** | Administration / Üretim | Üretim Operatörü | Mehmet Demir |
| **Elif Kaya** | Administration / İnsan Kaynakları | İnsan Kaynakları Uzmanı | Ahmet Yılmaz |
| **Mehmet Demir** | Administration / Üretim | Üretim Müdürü | Ahmet Yılmaz |
| **Mert Özkan** | Administration / Depo ve Lojistik | Lojistik Personeli | Burak Şahin |
| **Selin Yıldız** | Administration / Satış ve Pazarlama | Satış Temsilcisi | Ayşe Çelik |

![Çalışanlar](screenshots/04-calisanlar.png) ![Kullanıcı Listesi](screenshots/19-kullanicilar.png) ![İK Yetkileri](screenshots/20-ik-yetkileri.png) ![Organizasyon Şeması](screenshots/22-organizasyon.png)

---

## 4. Ürün Kataloğu, Hammaddeler ve Ürün Reçeteleri (BoM)

### 4.1. Hammadde Tanımları ve Başlangıç Stokları

Üretim süreçlerinde kullanılmak üzere **5 temel hammadde** sisteme tanımlanmış olup toplam **2.700,00 adet** stok ve **212.500,00 ₺** envanter değeri bulunmaktadır:

| Ürün Kodu | Hammadde Adı | Birim Maliyeti | Stok Miktarı | Toplam Değer |
| :--- | :--- | :---: | :---: | :---: |
| `HM-001` | Ahşap tabla | 850,00 ₺ | 100,00 | 85.000,00 ₺ |
| `HM-002` | Metal masa ayağı | 250,00 ₺ | 400,00 | 100.000,00 ₺ |
| `HM-003` | Montaj vidası | 5,00 ₺ | 2.000,00 | 10.000,00 ₺ |
| `HM-004` | Koruyucu vernik | 100,00 ₺ | 100,00 | 10.000,00 ₺ |
| `HM-005` | Ambalaj kutusu | 75,00 ₺ | 100,00 | 7.500,00 ₺ |
| **Toplam** |  |  | **2.700,00** | **212.500,00 ₺** |

![Hammadde Stokları](screenshots/06-hammadde-stoklari.png)

### 4.2. Mamul Kataloğu ve Ürün Reçeteleri (BoM)

Ana senaryoda kullanılan **`NOVA-MASA-001`** mamulüne ek olarak ürün çeşitliliğini artırmak amacıyla 3 yeni mamul ve bunlara ait ürün reçeteleri (`BoM`) sisteme eklenmiştir:

| Ürün Kodu | Ürün Adı | Satış Fiyatı | BoM Kodu | Reçete İçeriği |
| :--- | :--- | :---: | :--- | :--- |
| `NOVA-MASA-001` | Nova Ahşap Çalışma Masası | \$ 4.500,00 | `NOVA-BOM-001` | 1× `HM-001`, 4× `HM-002`, 16× `HM-003`, 0,25× `HM-004`, 1× `HM-005` |
| `NOVA-MASA-002` | Nova Toplantı Masası (6 Kişilik) | \$ 11.500,00 | `NOVA-BOM-002` | 2× `HM-001`, 6× `HM-002`, 24× `HM-003`, 0,50× `HM-004`, 2× `HM-005` |
| `NOVA-SEHPA-001` | Nova Ahşap Orta Sehpa | \$ 2.800,00 | `NOVA-BOM-003` | 1× `HM-001`, 4× `HM-002`, 8× `HM-003`, 0,15× `HM-004`, 1× `HM-005` |
| `NOVA-RAF-001` | Nova Ofis Kitaplık / Raf Ünitesi | \$ 4.200,00 | `NOVA-BOM-004` | 2× `HM-001`, 4× `HM-002`, 16× `HM-003`, 0,30× `HM-004`, 1× `HM-005` |

* **`NOVA-MASA-001` Detayları:**
  * **Kategori:** `All / Nova Mobilya / Mamul`
  * **Satış Fiyatı:** \$ 4.500,00 (%15 vergi dahil **\$ 5.175,00**)
  * **Maliyet:** \$ 2.030,00
  * **Ürün Reçetesi:** `NOVA-BOM-001` (*Bu ürünü üretin*)

![NOVA-MASA-001 Ürün Kartı](screenshots/05-urun-karti-yeni.jpg) ![NOVA-BOM-001 Ürün Ağacı](screenshots/07-urun-agaci-yeni.jpg) ![Nova Mobilya Ürün Reçeteleri Kataloğu](screenshots/07-urun-receteleri-katalog.png)

---

## 5. Uçtan Uca İş Süreci Senaryosu

Proje kapsamında **Atlas Teknoloji Ltd. Şti.** müşterisinden gelen **10 adet `NOVA-MASA-001` (Nova Ahşap Çalışma Masası)** talebi üzerinden tüm ERP modülleri uçtan uca çalıştırılmıştır.

### 5.1. CRM Fırsatı (Kazanıldı)

* **Fırsat Adı:** Atlas Teknoloji Ofis Mobilyası Siparişi
* **Müşteri:** Atlas Teknoloji Ltd. Şti. (`satin-alma@atlasteknoloji.example`)
* **Beklenen Gelir:** \$ 45.000,00 (Olasılık: %100,00)
* **Durum:** `Kazanıldı`

![Kazanılan CRM Fırsatı](screenshots/17-kazanilan-firsat-yeni.png)

### 5.2. Satış Siparişi (`S00025`)

* **Sipariş Numarası:** `S00025`
* **Müşteri:** Atlas Teknoloji Ltd. Şti.
* **Toplam Tutar:** \$ 51.750,00 (%15 KDV dahil)
* **Fatura Durumu:** `Faturalanacak`

![Satış Siparişi](screenshots/10-satis-siparisi-yeni.png)

### 5.3. Üretim Emri (`WH/MO/00009`)

Satış siparişi onaylandığında `S00025` kaynaklı üretim emri oluşturulmuş, `NOVA-BOM-001` reçetesine göre hammaddeler tüketilerek **10,00 adet** `NOVA-MASA-001` üretimi tamamlanmıştır.

* **Kaynak Belge:** `S00025`
* **Miktar:** 10,00 adet
* **Durum:** `Yapıldı`

![Tamamlanan Üretim Emirleri](screenshots/13-tamamlanan-uretim-yeni.png)

### 5.4. Sevkiyat ve Teslimat (`WH/OUT/00012`)

Üretilen 10 adet masa müşteriye sevk edilerek teslimat emri tamamlanmıştır.

* **Sevkiyat Numarası:** `WH/OUT/00012`
* **Teslim Adresi:** Atlas Teknoloji Ltd. Şti.
* **Kaynak Belge:** `S00025`
* **Ürün:** `[NOVA-MASA-001] Nova Ahşap Çalışma Masası`
* **Talep / Teslim Edilen Miktar:** 10,00 / 10,00
* **Durum:** `Yapıldı`

![Tamamlanan Sevkiyat Emri](screenshots/15-tamamlanan-sevkiyat-yeni.png)

---

## 6. Proje Görev Dağılımı

| Aşama | Görev | Sorumlu |
| :---: | :--- | :--- |
| 1 | Sistem ve veritabanı kurulumu | 1\. Kişi |
| 2 | Sanal firma ve çalışanların oluşturulması | 1\. Kişi |
| 3 | Ürün, hammadde ve stok tanımlamaları | 2\. Kişi |
| 4 | Ürün ağacının (BoM) oluşturulması | 2\. Kişi |
| 5 | CRM müşteri ve fırsat oluşturulması | 3\. Kişi |
| 6 | Satış teklifi ve sipariş onayı | 3\. Kişi |
| 7 | Üretim emri ve malzeme tüketimi | 2\. Kişi |
| 8 | Mamul üretiminin tamamlanması | 2\. Kişi |
| 9 | Sevkiyat ve müşteri teslimatı | 3\. Kişi |
| 10 | Entegrasyon ve sistem testleri | Tüm ekip |
| 11 | Rapor ve sunumun birleştirilmesi | Tüm ekip |

---

## 7. Sonuç ve Değerlendirme

Nova Mobilya ERP projesi kapsamında Odoo'nun **Çalışanlar, Kullanıcı Yönetimi, Stok, Üretim (MRP), CRM ve Satış** modülleri başarıyla yapılandırılmış ve entegre biçimde çalıştırılmıştır. Oluşturulan 6 departman, 10 çalışan/kullanıcı, 4 mamul, 5 hammadde (212.500,00 ₺ stok değeri) ve ilgili ürün reçeteleri ile uçtan uca bir sipariş–üretim–teslimat döngüsü (`Atlas Teknoloji` fırsatı $\rightarrow$ `S00025` $\rightarrow$ `WH/MO/00009` $\rightarrow$ `WH/OUT/00012`) eksiksiz olarak doğrulanmış ve ekran görüntüleriyle belgelenmiştir.