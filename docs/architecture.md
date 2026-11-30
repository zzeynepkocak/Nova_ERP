# Sistem mimarisi

```mermaid
flowchart LR
    U["Yerel tarayıcı"] -->|"127.0.0.1:8069"| O["Odoo 18 Community"]
    O -->|"ERP özel ağı"| P["PostgreSQL 16"]
    O --> F["Filestore volume"]
    P --> D["PostgreSQL volume"]
```

Odoo tek uygulama sürecinde iş nesnelerini ORM ile yönetir. PostgreSQL yalnızca Compose ağında dinler. Proje kapsamında ayrı PostgreSQL kümesi kullanılır. Odoo rolü kendi çalışma veritabanının sahibidir. PostgreSQL küme yöneticisinin ve Odoo'nun parolaları ayrıdır. Veritabanı listeleme kapalıdır. Odoo 127.0.0.1 adresinde yayımlanır.

Standart modüller `crm`, `sale_management`, `sale_crm`, `sale_mrp`, `stock`, `mrp`, `purchase` (bağımlılık), `purchase_stock`, `hr` ve `contacts`. Bağımlılıkları Odoo çözer. Üretim, Community iş emri nesnelerini kullanır. Son kontrol operasyonu iş emri olarak modellenir. Kalite sertifikası veya ölçüm kaydı üretilmez.

Kaynaklar [Odoo 18 belgeleri](https://www.odoo.com/documentation/18.0/) ve [Odoo 18 Community kaynak ağacı](https://github.com/odoo/odoo/tree/18.0).
