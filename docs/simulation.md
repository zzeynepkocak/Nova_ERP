# Simülasyon tasarımı

```mermaid
flowchart LR
    A[CRM fırsatı] --> B[Satış teklifi]
    B --> C[Satış siparişi]
    C --> D[Üretim emri ve çıkış transferi]
    D --> E[Hammadde rezervasyonu]
    E --> F[Altı iş emri ve üretim]
    F --> G[10 adet mamul stok girişi]
    G --> H[Rezervasyon ve sevkiyat]
    H --> I[10 teslim ve kazanılan fırsat]
```

Referans `NOVA-DEMO-001`, ürün `NOVA-MASA-001`, fırsat Atlas Teknoloji Ofis Mobilyası Siparişi. Birim fiyat 4.500 TL. Akademik senaryoda %20 hariç vergi ile hedef ara toplam 45.000 TL, vergi 9.000 TL ve genel toplam 54.000 TL. Reçetede vernik litre, diğer ürünler adet biriminde izlenir.

| Kod | Başlangıç | Bir masada | 10 masada | Son stok | Birim maliyet |
|---|---:|---:|---:|---:|---:|
| HM-001 | 100 | 1 | 10 | 90 | 850 TL |
| HM-002 | 400 | 4 | 40 | 360 | 250 TL |
| HM-003 | 2.000 | 16 | 160 | 1.840 | 5 TL |
| HM-004 | 100 L | 0,25 L | 2,50 L | 97,50 L | 100 TL/L |
| HM-005 | 100 | 1 | 10 | 90 | 75 TL |

Beklenen doğrudan malzeme maliyeti 2.030 TL/adet ve 20.300 TL/sipariş. Ara toplamdan bu tutar çıkarıldığında 24.700 TL kalır. İşçilik, genel üretim giderleri ve lojistik bu hesaplamanın dışındadır. Mamul stok hedefi 0 → 10 → 0.

İş merkezlerinde sırasıyla malzeme hazırlama, ahşap yüzey işleme, montaj, vernikleme, son kontrol ve ambalajlama yürütülür. Satış onayında MTO ve Manufacture birlikte tedarik talebi oluşturur. Otomasyon, bağlantıyı üretim çıktı hareketi ile teslimatın öncül hareketi üzerinden sınar. Açılış bakiyesi ayrı depo girişi, tüketim üretim hareketi ve müşteri çıkışı teslimat transferidir.

## Satın Alma örneği

Satın Alma → Siparişler → Teklif Talepleri → Yeni. Açılış stok tedarikçisini seçin, HM-001 için 5 adet ve 850 TL yazıp taslak kaydedin. Beklenen satın alma teklif maliyeti 4.250 TL vergi hariçtir. Taslak aşaması ana senaryoda stok hareketi yaratmaz. Teslim alma uygulaması izole bir test veritabanında yapılabilir.

Kaynaklar [Siparişe bağlı tedarik](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory/warehouses_storage/replenishment/mto.html) ve [Tek adımlı üretim](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/manufacturing/basic_setup/one_step_manufacturing.html).
