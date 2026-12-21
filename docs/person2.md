# İş Paketi 2: Üretim ve Malzeme Yönetimi

Sorumlu: 2. Kişi. Betik: `scripts/person2.py` (Odoo 18 CE, XML-RPC/ORM, SQL yok, idempotent).

## Çalıştırma sırası
```bash
cd ~/nova-mobilya-erp
docker compose up -d --wait
python3 scripts/person2.py setup     # 1) ürün, hammadde, stok, iş merkezleri, BoM
# 3. kişi satış siparişini onaylayınca (MTO) MO kendiliğinden oluşur
python3 scripts/person2.py produce   # 2) rezerve -> iş emirleri -> tüket -> mamul üret
python3 scripts/person2.py verify    # 3) PASS/FAIL
```
SO henüz yoksa yalnızca deneme için `produce --standalone` (ana senaryoyu bozar; sonra ayrı DB'de deneyin).

## Yapılanlar (betik çalıştırılıp `verify` PASS verince rapora yazın)
- Work Orders ayarı (Community: `group_mrp_routings`) ve MTO rotasının etkinleştirilmesi.
- Kategoriler: Nova Mobilya / Hammadde, Mamul. Birimler: Adet, Litre.
- 5 hammadde (HM-001..005) ve maliyetleri; başlangıç stokları **Stok Sayımı (action_apply_inventory)** ile.
- Ana ürün NOVA-MASA-001, 4.500 TL, rotalar: Make To Order + Manufacture.
- 6 iş merkezi, BoM (1/4/16/0,25/1) ve 6 operasyon.
- MO: onay -> rezerve -> iş emirleri başlat/bitir -> üretim tamamla.

## Maliyet analizi (hesaplanmış, raporda kullanılabilir)
| Kalem | Birim | 10 adet |
|---|---:|---:|
| Ahşap tabla | 850 | 8.500 |
| Metal ayak (4) | 1.000 | 10.000 |
| Vida (16) | 80 | 800 |
| Vernik (0,25 L) | 25 | 250 |
| Ambalaj | 75 | 750 |
| **Malzeme** | **2.030** | **20.300** |
Satış (vergi hariç) 45.000 TL -> malzeme sonrası brüt fark 24.700 TL (%54,9). İşçilik/iş merkezi maliyeti `verify` çıktısındaki "INFO" satırından alınır (süreler: 10+15+30+20+10+10 = 95 dk/adet; dakikalar örnek kabuldür, kurgusaldır).
Beklenen stok: tabla 90, ayak 360, vida 1840, vernik 97,5, kutu 90, mamul 10 (teslimat sonrası 0).

## Ekran görüntüleri (kendiniz alın, sahte üretmeyin)
| Dosya | Menü |
|---|---|
| 05-urun-karti | Envanter > Ürünler > Nova Ahşap Çalışma Masası (Envanter sekmesinde rotalar görünsün) |
| 06-hammadde-stoklari | Envanter > Raporlama > Stok (hammadde filtresi) |
| 07-urun-agaci | Üretim > Operasyonlar > Ürün Ağaçları (Bileşenler + Operasyonlar sekmesi) |
| (ara) iş merkezleri | Üretim > Yapılandırma > İş Merkezleri |
| 11-uretim-emri | Üretim > Operasyonlar > Üretim Emirleri (onaylı, rezerve) |
| 12-hammadde-tuketimi | MO > Bileşenler sekmesi (tüketilen miktarlar) |
| 13-tamamlanan-uretim | MO durumu "Tamamlandı" + İş Emirleri sekmesi |
| 16-son-stok-durumu | Envanter > Raporlama > Stok Hareketleri / Stok |

## Olası hoca soruları
- **MTO nedir?** Satış onayında stok yerine doğrudan tedarik (burada üretim) tetikler. Odoo 18'de MTO rotası arşivlidir, açıkça etkinleştirdik.
- **Community'de iş emri var mı?** Evet, iş merkezleri + operasyonlar var; tablet/iş emri ekranı (mrp_workorder) Enterprise'dır.
- **Stok neden doğrudan DB'ye yazılmadı?** Stok sayımı Odoo'nun desteklenen işlemidir, hareket kaydı oluşur.
- **Maliyet nasıl?** Malzeme: standart maliyet x BoM; işçilik: iş emri süresi x iş merkezi saatlik maliyet. Muhasebe bağlantısı (mrp_account) kurulmadığı için otomatik değerleme yoktur.
