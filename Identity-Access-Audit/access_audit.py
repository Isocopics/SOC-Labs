"""Read-only comparison of HR employee and identity inventory CSV exports."""
import argparse
import csv
import json
from pathlib import Path
import sys

HR_COLUMNS = ("employee_id", "employment_status")
ACCOUNT_COLUMNS = (
    "system", "account_id", "employee_id", "enabled", "privileged", "account_type",
)
SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2}


def rows(path, columns):
    """Load required fields, rejecting ambiguous or incomplete exports."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or not set(columns) <= set(headers):
            raise ValueError(f"{path.name}: expected unique headers including {', '.join(columns)}")
        count = 0
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path.name}:{reader.line_num}: wrong number of fields")
            count += 1
            yield reader.line_num, {key: row[key].strip() for key in columns}
        if not count:
            raise ValueError(f"{path.name}: export has no data rows")


def load_employees(path):
    employees = {}
    for line, row in rows(path, HR_COLUMNS):
        employee_id = row["employee_id"].casefold()
        status = row["employment_status"].casefold()
        if not employee_id or status not in {"active", "terminated"}:
            raise ValueError(f"{path.name}:{line}: invalid employee ID or employment_status")
        if employee_id in employees:
            raise ValueError(f"{path.name}:{line}: duplicate employee_id")
        employees[employee_id] = status
    return employees


def load_accounts(path):
    seen = set()
    for line, row in rows(path, ACCOUNT_COLUMNS):
        key = (row["system"].casefold(), row["account_id"].casefold())
        enabled, privileged, kind = (
            row["enabled"].casefold(), row["privileged"].casefold(),
            row["account_type"].casefold(),
        )
        if not all(key) or enabled not in {"true", "false"} or privileged not in {"true", "false"}:
            raise ValueError(f"{path.name}:{line}: invalid system, account ID, or boolean")
        if kind not in {"human", "service"}:
            raise ValueError(f"{path.name}:{line}: invalid account_type")
        if key in seen:
            raise ValueError(f"{path.name}:{line}: duplicate account within system")
        seen.add(key)
        yield {
            **row, "enabled": enabled == "true",
            "privileged": privileged == "true", "account_type": kind,
        }


def audit(hr_path, inventory_path):
    employees = load_employees(hr_path)
    summary = {
        "employees": len(employees), "accounts": 0, "human_accounts": 0,
        "service_accounts_excluded": 0, "disabled_human_accounts": 0,
        "enabled_human_accounts": 0, "findings": 0,
    }
    findings = []
    for account in load_accounts(inventory_path):
        summary["accounts"] += 1
        if account["account_type"] == "service":
            summary["service_accounts_excluded"] += 1
            continue
        summary["human_accounts"] += 1
        if not account["enabled"]:
            summary["disabled_human_accounts"] += 1
            continue

        summary["enabled_human_accounts"] += 1
        status = employees.get(account["employee_id"].casefold())
        if status == "active":
            continue
        if status == "terminated":
            rule = "OFFBOARDING"
            severity = "critical" if account["privileged"] else "high"
            evidence = "Enabled human account mapped to a terminated employee."
            action = "Verify departure and account owner; request authorized access revocation."
        else:
            rule = "UNMATCHED"
            severity = "high" if account["privileged"] else "medium"
            evidence = "Enabled human account has no matching employee ID in the supplied roster."
            action = "Verify ownership and roster completeness before changing access."
        findings.append({
            "rule": rule, "severity": severity,
            "system": account["system"], "account_id": account["account_id"],
            "employee_id": account["employee_id"], "privileged": account["privileged"],
            "evidence": evidence, "recommended_action": action,
        })

    findings.sort(key=lambda f: (
        SEVERITY_ORDER[f["severity"]], f["system"].casefold(), f["account_id"].casefold()
    ))
    summary["findings"] = len(findings)
    return {"schema_version": 1, "summary": summary, "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hr", type=Path, help="HR roster CSV")
    parser.add_argument("inventory", type=Path, help="Account inventory CSV")
    parser.add_argument("--fail-on-findings", action="store_true",
                        help="Return exit code 1 when review findings exist")
    args = parser.parse_args()
    try:
        report = audit(args.hr, args.inventory)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Audit input error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(args.fail_on_findings and bool(report["findings"]))


if __name__ == "__main__":
    sys.exit(main())
