# İş Paketi 3: CRM, Satış ve Sevkiyat

Betik: `scripts/person3.py` (Odoo 18 CE, ORM/XML-RPC, idempotent).

## Sıra
```bash
python3 scripts/person2.py setup      # ürün + BoM + stok (2. kişi)
python3 scripts/person3.py prepare    # müşteri, aşamalar, fırsat (Yeni->Nitelikli->Teklif), teklif
python3 scripts/person3.py confirm    # SO onayı -> MTO ile MO + teslimat emri
python3 scripts/person2.py produce    # MO tamamlanır
python3 scripts/person3.py deliver    # teslimat tamamlanır, fırsat Kazanıldı
python3 scripts/person3.py verify     # PASS/FAIL
```
Ara ekran görüntüleri için `prepare` ile `confirm` arasında ve `confirm` ile `deliver` arasında durup ekranları alın.

## Ekran görüntüleri
| Dosya | Menü |
|---|---|
| 08-crm-firsati | CRM > Satış Hattı > Atlas fırsatı (aşama çubuğu + beklenen gelir) |
| 09-satis-teklifi | Satış > Teklifler > NOVA-ATLAS-001 (durum Teklif; `prepare` sonrası) |
| 10-satis-siparisi | Aynı kayıt onaylandıktan sonra (Satış Siparişi; Teslimat ve Üretim akıllı butonları) |
| 14-sevkiyat-emri | Envanter > Operasyonlar > Teslimatlar (Hazır durumu, üretim sonrası) |
| 15-tamamlanan-sevkiyat | Aynı teslimat, durum Tamamlandı |
| (ara) kazanıldı | CRM aşama çubuğu Kazanıldı |

## Vergi
`prepare` çıktısındaki "KDV" ve "toplam" değerlerini rapora yazın. Vergi 0 çıkarsa şirkette Türkiye hesap planı yok demektir; l10n_tr kurmak sistem genelinde değişikliktir, ekiple karar verip onayla yapın. Odoo'da l10n_tr kurulu ve %20 KDV tanımlıysa beklenen toplam 54.000 TL (45.000 + 9.000) olur; bunu betik çıktısıyla doğrulamadan yazmayın.

## Olası hoca soruları
- **Fırsat teklife nasıl bağlı?** `sale.order.opportunity_id`; fırsatta Teklifler akıllı butonu.
- **Üretim nasıl tetiklendi?** Ürün rotaları MTO + Manufacture; SO onayı MO'yu (origin = SO adı) ve bekleyen teslimatı oluşturur.
- **Teslimat neden hemen hazır değildi?** Mamul stoğu 0 idi; MO bitince teslimat rezerve edilebildi.
- **Fırsat neden kendiliğinden kazanılmadı?** Odoo siparişi onaylasa da kazanıldıyı otomatik yapmaz; teslimattan sonra `action_set_won` (arayüzde "Kazanıldı" düğmesi) kullanıldı.
