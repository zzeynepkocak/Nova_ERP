#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
lock_project
fail=0
report() {
    local status=$1 label=$2 detail=$3
    printf '%s | %s | %s\n' "$status" "$label" "$detail"
    [[ $status == PASS ]] || fail=1
}

# 1. Gizli değerler: .env var, 0600 izinli, değerleri dolu.
env_perms=$(stat -c '%a' .env 2>/dev/null || echo yok)
env_keys=$(grep -cE '^(POSTGRES_PASSWORD|ODOO_DB_PASSWORD|ODOO_ADMIN_PASSWORD)=..+' .env 2>/dev/null || true)
if [[ $env_perms == 600 && $env_keys -eq 3 ]]; then
    report PASS ".env gizli değerleri" "0600 izinli, 3 anahtar dolu"
else
    report FAIL ".env gizli değerleri" "izin $env_perms, dolu anahtar $env_keys/3"
fi

# 2. Odoo yalnız yerel döngüde yayınlanıyor.
odoo_port=$(docker compose port odoo 8069 || true)
if [[ $odoo_port == 127.0.0.1:8069 ]]; then
    report PASS "Odoo ağ bağlantısı" "yalnız 127.0.0.1:8069"
else
    report FAIL "Odoo ağ bağlantısı" "yayın: ${odoo_port:-yok}"
fi

# 3. PostgreSQL porta yayınlanmıyor.
db_port=$(docker compose port db 5432 || true)
if [[ -z $db_port || $db_port == invalid* ]]; then
    report PASS "PostgreSQL porta yayınlanmıyor" "$(docker compose port db 5432 2>&1 | head -1)"
else
    report FAIL "PostgreSQL porta yayınlanıyor" "$db_port"
fi

# 4. Veritabanı seçimi ve listesi kilitli.
list_db=$(grep -cE '^list_db *= *False' config/odoo.conf || true)
dbfilter=$(grep -cE '^dbfilter' config/odoo.conf || true)
if [[ $list_db -eq 1 && $dbfilter -ge 1 ]]; then
    report PASS "Veritabanı listesi kilitli" "list_db=False, dbfilter etkin"
else
    report FAIL "Veritabanı listesi kilitli" "list_db=$list_db, dbfilter=$dbfilter"
fi

# 5. Servisler sağlıklı ve yeniden başlatma politikası tanımlı.
health=$(docker compose ps --format '{{.Name}} {{.Health}}' | awk '{print $2}' | sort -u | tr '\n' ' ')
restarts=$(docker compose config --format json | python3 -c \
    "import json,sys; print(sorted({s.get('restart') for s in json.load(sys.stdin)['services'].values()}))")
if [[ $health == healthy && $restarts == "['unless-stopped']" ]]; then
    report PASS "Servis sağlığı ve restart politikası" "db+odoo healthy, unless-stopped"
else
    report FAIL "Servis sağlığı ve restart politikası" "health: $health restart: $restarts"
fi

# 6. Giriş sayfası erişilebilir.
http_code=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8069/web/login)
if [[ $http_code == 200 ]]; then
    report PASS "Odoo giriş sayfası" "HTTP 200"
else
    report FAIL "Odoo giriş sayfası" "HTTP $http_code"
fi

# 7. Harici veritabanı listeleme reddediliyor.
db_list=$(curl -s -H 'Content-Type: application/json' \
    -d '{"jsonrpc":"2.0","method":"call","params":{}}' \
    http://localhost:8069/web/database/list | grep -c AccessDenied || true)
if [[ $db_list -ge 1 ]]; then
    report PASS "Veritabanı yönetimi harici erişime kapalı" "AccessDenied"
else
    report FAIL "Veritabanı yönetimi harici erişime kapalı" "liste sorgusu engellenmedi"
fi

# 8. Yönetici parolası .env ile çalışıyor, hatalı parola reddediliyor.
admin_pass=$(grep '^ODOO_ADMIN_PASSWORD=' .env | cut -d= -f2-)
auth_ok=$(curl -s -H 'Content-Type: application/json' \
    -d "{\"jsonrpc\":\"2.0\",\"params\":{\"db\":\"nova_mobilya\",\"login\":\"admin\",\"password\":\"$admin_pass\"}}" \
    http://localhost:8069/web/session/authenticate | grep -c '"uid": 2' || true)
auth_bad=$(curl -s -H 'Content-Type: application/json' \
    -d '{"jsonrpc":"2.0","params":{"db":"nova_mobilya","login":"admin","password":"yanlis-parola"}}' \
    http://localhost:8069/web/session/authenticate | grep -c AccessDenied || true)
if [[ $auth_ok -ge 1 && $auth_bad -ge 1 ]]; then
    report PASS "Yönetici kimlik doğrulaması" ".env parolası geçerli, hatalı parola reddediliyor"
else
    report FAIL "Yönetici kimlik doğrulaması" "geçerli: $auth_ok, reddedilen: $auth_bad"
fi

# 9. Taze yedek var ve bütünlüğü doğrulanıyor.
newest=$(ls -t backups/nova-*.tar.gz 2>/dev/null | head -1 || true)
if [[ -n $newest ]]; then
    age_days=$(( ( $(date +%s) - $(stat -c %Y "$newest") ) / 86400 ))
    temp=$(mktemp -d)
    tar -xzf "$newest" -C "$temp" SHA256SUMS database.dump filestore.tar 2>/dev/null
    if (cd "$temp" && sha256sum -c SHA256SUMS >/dev/null 2>&1); then
        checksum="SHA256 doğrulandı"
    else
        checksum="SHA256 DOĞRULANAMADI"; fail=1
    fi
    rm -rf "$temp"
    report "$( [[ $checksum == SHA256*doğrulandı* ]] && echo PASS || echo FAIL )" "Yedek bütünlüğü" \
        "$newest (${age_days} gün) $checksum"
else
    report FAIL "Yedek bütünlüğü" "backups/ altında arşiv yok"
fi

printf 'OZET | güvenlik denetimi | %s\n' "$( (( fail )) && echo 'FAIL: düzeltme gerekli' || echo 'PASS: tüm kontroller geçti' )"
exit "$fail"
