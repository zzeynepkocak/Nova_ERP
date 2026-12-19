#!/usr/bin/env python3
"""Local, standard-library-only checks. No Docker or network required."""
import ast
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("provision", ROOT / "scripts/provision_system.py")
provision = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(provision)


class SystemTests(unittest.TestCase):
    def test_sources_parse(self):
        for path in [*ROOT.glob("scripts/*.py"), *ROOT.glob("tests/*.py")]:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for path in [*ROOT.glob("scripts/*.sh"), *ROOT.glob("tests/*.sh"), *ROOT.glob("config/*.sh")]:
            subprocess.run(["bash", "-n", str(path)], check=True)

    def test_roles_match_employee_definitions(self):
        roles = json.loads((ROOT / "scripts/system_roles.json").read_text())
        tree = ast.parse((ROOT / "scripts/seed_data.py").read_text())
        constants = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                if node.targets[0].id in {"EMPLOYEES", "DEPARTMENTS"}:
                    constants[node.targets[0].id] = ast.literal_eval(node.value)
        employees = constants["EMPLOYEES"]
        self.assertEqual(len(constants["DEPARTMENTS"]), 6)
        self.assertEqual(len(employees), 10)
        self.assertEqual(len(roles), 10)
        self.assertEqual({r["employee"] for r in roles}, {r[0] for r in employees})
        self.assertEqual(len({r["login"] for r in roles}), 10)
        for row in roles:
            self.assertTrue(row["login"].endswith("@novamobilya.example"))
            self.assertNotIn("base.group_system", row["groups"])
            self.assertNotIn("base.group_erp_manager", row["groups"])
            self.assertTrue(row["groups"] and row["allow"])
            self.assertFalse(set(row["allow"]) & set(row["deny"]))

    def test_password_file_secure_and_reusable(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "private.json"
            logins = ["a@example.invalid", "b@example.invalid"]
            first = provision.prepare_credentials(path, logins)
            self.assertEqual(set(first), set(logins))
            self.assertEqual(len(set(first.values())), 2)
            self.assertTrue(all(len(value) >= 24 for value in first.values()))
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(first, provision.prepare_credentials(path, logins))
            with self.assertRaises(ValueError):
                provision.prepare_credentials(path, ["unexpected@example.invalid"])
            os.chmod(path, 0o644)
            with self.assertRaises(ValueError):
                provision.prepare_credentials(path, logins)

    def test_password_file_symlink_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "target"
            link = Path(folder) / "link"
            target.write_text("{}")
            link.symlink_to(target)
            with self.assertRaises(ValueError):
                provision.prepare_credentials(link, ["a@example.invalid"])

    def test_local_security_configuration(self):
        compose = (ROOT / "docker-compose.yml").read_text()
        config = (ROOT / "config/odoo.conf").read_text()
        ignored = (ROOT / ".gitignore").read_text().splitlines()
        self.assertIn('"127.0.0.1:8069:8069"', compose)
        self.assertNotIn("5432:5432", compose)
        self.assertIn("list_db = False", config)
        self.assertIn("dbfilter = ^nova_mobilya$", config)
        self.assertIn(".env", ignored)
        self.assertIn(".nova-users.json", ignored)
        self.assertIn("backups/*", ignored)
        self.assertIn("logs/*", ignored)


if __name__ == "__main__":
    unittest.main(verbosity=2)
