# Kurulum ve kurtarma

1. `docker compose version`, `docker context show`, `docker info`, `df -h .` ve `ss -ltn 'sport = :8069'` ile ön kontrol yapın.
2. `./scripts/setup.sh` çalıştırın. Dosya yoksa 0600 izinli .env oluşturulur. DB sağlıklı olunca Odoo modül yükleyicisi standart demo verileri kapalı olarak çalışır. HTTP servisi yönetici parolası ayarlandıktan sonra açılır.
3. `docker compose ps` çıktısında iki servisin sağlıklı olduğunu kontrol edin. Servis günlüğü logs/services.log dosyasına yazılır.
4. `NOVA_PAUSE=1 ./scripts/run_workflow.sh` ile geçici ekranları yakalayın. Sonra yedek ve kabul testlerini README sırasıyla çalıştırın.
5. `./scripts/restore.sh backups/nova-TARIH.tar.gz` ile SHA-256, PostgreSQL arşivi ve filestore'u ayrı Compose projesinde doğrulayın. Test veritabanına HTTP açılmaz. Proje adı logs/restore.log içindedir.

## Sorun giderme

- Soket hatasında mevcut Docker bağlamı ve kullanıcının normal terminal erişimi incelenir. 30 Kasım 2026'da onaylı sorgu, varsayılan bağlamda Nova servisi bulunmadığını ve kurulumun Desktop bağlamında olduğunu gösterdi.
- DB sağlıksızsa `docker compose logs db` çalıştırın. PostgreSQL ilk açılışta kullanıcı ve DB oluşturur. Mevcut PostgreSQL volume'unda .env dosyasını değiştirmenin DB parolasını güncellemediğini göz önünde bulundurun.
- Odoo başlatma veya simülasyon hata verirse traceback, logs/workflow.log ve ilgili aşama incelenir. Tekrar çalıştırma son başarılı aşamayı izler.
- 8069 başka bir servise aitse önce çakışan süreci belirleyin. Mevcut servisler proje tarafından durdurulmaz.
