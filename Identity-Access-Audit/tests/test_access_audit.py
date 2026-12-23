import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "access_audit.py"
HR = "employee_id,employment_status\n"
ACCOUNTS = "system,account_id,employee_id,enabled,privileged,account_type\n"


class AuditTests(unittest.TestCase):
    def run_audit(self, hr, accounts, *args):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            hr_file = directory / "hr.csv"
            account_file = directory / "accounts.csv"
            hr_file.write_text(hr, encoding="utf-8")
            account_file.write_text(accounts, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(hr_file), str(account_file), *args],
                capture_output=True, text=True, check=False,
            )

    def test_sample_expected_findings(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(ROOT / "samples/hr.csv"),
             str(ROOT / "samples/accounts.csv")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["summary"], {
            "employees": 4, "accounts": 8, "human_accounts": 7,
            "service_accounts_excluded": 1, "disabled_human_accounts": 2,
            "enabled_human_accounts": 5, "findings": 3,
        })
        self.assertEqual(
            [(f["rule"], f["severity"], f["account_id"]) for f in report["findings"]],
            [("OFFBOARDING", "critical", "e002-admin"),
             ("OFFBOARDING", "high", "e003-vpn"),
             ("UNMATCHED", "medium", "unknown")],
        )

    def test_active_and_disabled_terminated_are_not_findings(self):
        result = self.run_audit(
            HR + "E1,active\nE2,terminated\n",
            ACCOUNTS + "vpn,u1,e1,true,false,human\nvpn,u2,e2,false,true,human\n",
            "--fail-on-findings",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["findings"], [])

    def test_missing_owner_and_unmatched_privileged(self):
        result = self.run_audit(
            HR + "E1,active\n",
            ACCOUNTS + "vpn,admin,,true,true,human\nemail,unknown,E9,true,false,human\n",
            "--fail-on-findings",
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        findings = json.loads(result.stdout)["findings"]
        self.assertEqual([(f["severity"], f["employee_id"]) for f in findings],
                         [("high", ""), ("medium", "E9")])

    def test_duplicate_employee_is_rejected(self):
        result = self.run_audit(
            HR + "E1,active\ne1,terminated\n",
            ACCOUNTS + "vpn,u1,E1,true,false,human\n",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate employee_id", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_duplicate_account_within_system_is_rejected(self):
        result = self.run_audit(
            HR + "E1,active\n",
            ACCOUNTS + "VPN,U1,E1,true,false,human\nvpn,u1,E1,false,false,human\n",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate account", result.stderr)

    def test_same_account_id_different_systems_allowed(self):
        result = self.run_audit(
            HR + "E1,terminated\n",
            ACCOUNTS + "vpn,u1,E1,true,false,human\nemail,u1,E1,true,false,human\n",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["findings"]), 2)

    def test_bad_flags_and_unknown_status_fail_closed(self):
        for hr, account in [
            (HR + "E1,unknown\n", "vpn,u1,E1,true,false,human\n"),
            (HR + "E1,active\n", "vpn,u1,E1,maybe,false,human\n"),
            (HR + "E1,active\n", "vpn,u1,E1,true,false,unknown\n"),
        ]:
            with self.subTest(hr=hr, account=account):
                result = self.run_audit(hr, ACCOUNTS + account)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

    def test_empty_inputs_and_malformed_rows_fail(self):
        cases = [
            (HR, ACCOUNTS + "vpn,u1,E1,true,false,human\n"),
            (HR + "E1,active\n", ACCOUNTS),
            (HR + "E1,active\n", ACCOUNTS + "vpn,u1,E1,true,false\n"),
            (HR + "E1,active\n", ACCOUNTS + "vpn,u1,E1,true,false,human,extra\n"),
        ]
        for hr, accounts in cases:
            with self.subTest(hr=hr, accounts=accounts):
                result = self.run_audit(hr, accounts)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

    def test_service_account_excluded_not_certified(self):
        result = self.run_audit(
            HR + "E1,terminated\n",
            ACCOUNTS + "vpn,svc,E1,true,true,service\n",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["summary"]["service_accounts_excluded"], 1)
        self.assertEqual(report["findings"], [])


if __name__ == "__main__":
    unittest.main()
