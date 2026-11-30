# Canlı demo ve öğretim elemanı soruları

## Canlı anlatım

1. Odoo'da Uygulamalar, Nova firma ayarları ve Çalışanlar listesini açın. Hiyerarşiyi Mehmet Demir, Can Arslan ve Ece Koç üzerinden gösterin.
2. CRM fırsatında Atlas müşterisini, 45.000 TL beklentiyi ve Teklif aşamasını gösterin.
3. İlk simülasyonda terminal duraklamasından yararlanın. Taslak teklifte 10 × 4.500 TL ve 9.000 TL vergiyi gösterin. Devam ettirip satış siparişine geçin.
4. Üretim düğmesinden bağlı üretim emrini açın. Reçetedeki litre ölçüsünü ve rezervasyonları açıklayın.
5. Üretimden sonra Bileşenler ve İş Emirleri sekmelerini açın. Mamul stoku 10 ve teslimat açık durumdayken miktarları gösterin.
6. Sevkiyat sonrası satış satırında 10 teslimi, fırsatta kazanılmayı ve envanterde son mamul miktarını gösterin.
7. Kabul günlüklerini, yedeğin adını ve izole geri yükleme sonucunu gösterin.

Tamamlanmış demo veritabanında aynı kayıtlar üzerinden son durum gezilebilir. Geçmiş ara durumlar canlı prova sırasında kaydedilmiş ekran görüntüleriyle anlatılır.

## Sorular ve kısa cevaplar

**MTO hangi problemi çözer?** Satış talebini tedarik zincirine iletir. Manufacture kuralıyla birlikte sıfır mamul stokundan 10 adetlik üretim talebi doğurması beklenir.

**Üretim siparişle nasıl ilişkilidir?** Teslimat hareketinin öncülü üretimin bitmiş ürün hareketidir. Satış satırı ve CRM fırsatı da ilgili siparişte izlenir.

**Vernik tüketimi neden 2,5 litre?** Bir masa için 0,25 L gereken reçete on adet için 2,5 L üretim talebi doğurur.

**2.030 TL nasıl bulundu?** 850 + 4 × 250 + 16 × 5 + 0,25 × 100 + 75 ile doğrudan malzeme maliyeti hesaplanır.

**Community iş emirleri yeterli mi?** Bağımsız iş merkezlerine bağlı altı operasyon, Community MRP iş emri modeliyle planlanır ve kapatılır.

**Yedek neden filestore içerir?** PostgreSQL kayıtları dosya sistemindeki eklere başvurabilir. Döküm ve filestore aynı servis duraklamasında alınır.

**Betik tekrar çalışırsa ne olur?** İş kayıtları senaryo anahtarlarıyla bulunur. Bitmiş açılış girişi, üretim ve sevkiyat yeniden uygulanmaz.
