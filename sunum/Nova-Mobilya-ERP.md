# Nova Mobilya ERP
Siparişten sevkiyata dönem projesi
Öğrenci adı ve numarası [Doldurunuz]
Teslim 21 Aralık 2026
Canlı doğrulama · 30 Kasım 2026

## Amaç ve firma
Kurgusal firma Nova Mobilya Sanayi ve Ticaret Ltd. Şti.
İstanbul merkezli ahşap ofis mobilyası üreticisi
Amaç müşteri talebinden depo çıkışına kadar kayıt izlenebilirliğini göstermek

## Teknoloji ve mimari
CachyOS, Docker Compose, Odoo 18 Community ve PostgreSQL 16
Tarayıcı → localhost:8069 → Odoo → özel ağ → PostgreSQL
İki kalıcı volume, ayrı DB kimlikleri, Türkçe arayüz ve TRY

## İnsan Kaynakları
Altı departman ve on kurgusal çalışan
Çalışan, departman, pozisyon ve yönetici bağlantıları
Örnek hiyerarşi Mehmet Demir → Can Arslan ve Ece Koç
![İnsan Kaynakları](../screenshots/04-calisanlar.png)

## CRM
Atlas Teknoloji Ltd. Şti. ve Kerem Aksoy
10 çalışma masası talebi ve 45.000 TL beklenen gelir
Yeni → Nitelikli → Teklif → Kazanıldı
CRM kayıt no. 1
![CRM](../screenshots/08-crm-firsati.png)

## Satış
NOVA-DEMO-001 referansı
10 adet × 4.500 TL = 45.000 TL
Örnek vergi %20, 9.000 TL; genel toplam 54.000 TL
Teklifin onayı üretim ve teslimat talebini tetikler
S00002
![Satış](../screenshots/09-satis-teklifi.png)

## Malzeme Yönetimi
Beş hammadde için açılış transferi
Rezervasyon, tüketim ve müşteri sevkiyatı stok hareketleriyle izlenir
Ayrı satın alma örneği 5 tabla ve 4.250 TL vergi hariç
![Malzeme Yönetimi](../screenshots/06-hammadde-stoklari.png)

## Ürün ağacı
1 tabla · 4 metal ayak · 16 montaj vidası
0,25 litre koruyucu vernik · 1 ambalaj kutusu
2.030 TL/adet doğrudan malzeme maliyeti
![Ürün ağacı](../screenshots/07-urun-agaci.png)

## Üretim
MTO + Manufacture ve 10 adet üretim talebi
Hazırlama → yüzey işleme → montaj
Vernikleme → son kontrol → ambalajlama
WH/MO/00001
![Üretim](../screenshots/13-tamamlanan-uretim.png)

## Sevkiyat
Üretim sonrasında 10 adet mamul rezervasyonu
Müşteri çıkışı ve satış satırında 10 adet teslim
Mamul stoku 0 → 10 → 0
WH/OUT/00001
![Sevkiyat](../screenshots/15-tamamlanan-sevkiyat.png)

## Tam döngü ve izlenebilirlik
CRM → teklif → satış siparişi → üretim → sevkiyat
Üretim çıktı hareketi, teslimatın öncül hareketi
Kabul sorguları kayıt bağlantıları ve miktarları denetler

## Stok ve maliyet
Gözlenen son stok 90 tabla · 360 ayak · 1.840 vida
97,5 litre vernik · 90 kutu
20.300 TL toplam doğrudan malzeme maliyeti
![Stok ve maliyet](../screenshots/16-son-stok-durumu.png)

## Testler ve yedekleme
PASS · 23 servis ve ORM kontrolü
Tekrar çalıştırmada tek açılış girişi ve sipariş
PostgreSQL dökümü ve filestore izole projede geri yüklendi

## Sonuç
Kurulum, otomasyon, kabul sorguları ve canlı demo kılavuzu hazırlandı
Dört aşamadan 18 Odoo ekranı kaydedildi
Kaynaklar Odoo 18 Community kaynak ağacı ve Odoo 18 belgeleri
