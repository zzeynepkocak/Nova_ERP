from pathlib import Path

from odoo.exceptions import UserError


def post_init_hook(env):
    """Run the reusable role/workspace reconciliation after fresh install."""
    script = Path("/opt/nova/configure_role_dashboard.py")
    if not script.is_file():
        raise UserError(
            "Nova rol yapılandırma betiği bulunamadı: "
            "/opt/nova/configure_role_dashboard.py"
        )
    exec(compile(script.read_text(encoding="utf-8"), str(script), "exec"), {"env": env})
