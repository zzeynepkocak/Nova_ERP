#!/usr/bin/env python3
"""Host-side password vault and ORM provisioning. Never print passwords."""
import json
import os
import secrets
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROLES = ROOT / "scripts/system_roles.json"


def prepare_credentials(path, logins):
    path = Path(path)
    logins = set(logins)
    if path.is_symlink():
        raise ValueError("Parola dosyası sembolik bağlantı olamaz.")
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        values = {login: secrets.token_urlsafe(32) for login in sorted(logins)}
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
            json.dump(values, stream, indent=2)
            stream.write("\n")
        return values
    with os.fdopen(fd) as stream:
        mode = os.fstat(stream.fileno()).st_mode
        if not stat.S_ISREG(mode) or mode & 0o077:
            raise ValueError("Parola dosyası düzenli dosya ve 0600 izinli olmalıdır.")
        values = json.load(stream)
    if not isinstance(values, dict) or set(values) != logins or any(
        not isinstance(value, str) or len(value) < 24 or "\n" in value or "\r" in value
        for value in values.values()
    ) or len(set(values.values())) != len(logins):
        raise ValueError("Parola dosyası geçersiz; hesaplar değiştirilmedi.")
    return values


def main():
    roles = json.loads(ROLES.read_text(encoding="utf-8"))
    credentials = prepare_credentials(ROOT / ".nova-users.json", [row["login"] for row in roles])
    command = (
        "exec(compile(open('/opt/nova/seed_system.py', encoding='utf-8').read(), "
        "'/opt/nova/seed_system.py', 'exec'), {**globals(), 'credentials': "
        + repr(credentials) + "})\n"
    )
    subprocess.run(
        ["docker", "compose", "exec", "-T", "odoo", "/entrypoint.sh", "odoo",
         "shell", "-d", "nova_mobilya", "--no-http", "--max-cron-threads=0"],
        cwd=ROOT, input=command, text=True, check=True,
    )
    print("Kullanıcı giriş bilgileri yerel .nova-users.json dosyasındadır. Paylaşmayın.")


if __name__ == "__main__":
    main()
