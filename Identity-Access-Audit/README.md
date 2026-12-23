# Identity access audit — employee offboarding

A reproducible, synthetic identity-and-access-management (IAM) lab and a small
read-only Python utility. It models a problem common to IT operations: the HR
roster says an employee has left, but their VPN, email or directory account is
still enabled.

This is a practice scenario, not evidence of a real incident or production
system access.

## Workflow

1. Export or generate an HR roster and an account inventory.
2. Reconcile records using stable employee IDs, not display names.
3. Flag enabled human accounts belonging to terminated employees or with no
   match in the roster.
4. Prioritize privileged accounts and produce a machine-readable review report.
5. Validate the export dates and account ownership, obtain authorization, and
   document remediation through the organization's normal process.

## Run it

Requires Python 3.10+ and no third-party packages. From this directory:

```sh
python access_audit.py samples/hr.csv samples/accounts.csv
python -m unittest discover -s tests -v
```

For automated checks, optionally use `--fail-on-findings`. Exit codes are
0 for a completed audit (or no findings in gate mode), 1 for findings in gate
mode, and 2 for invalid input. JSON is emitted only after successful parsing.

Use shell redirection to save the report somewhere private. Never redirect
into either input file. Do not commit production exports or reports.

## Sample investigation

The included data represents four employees and eight accounts across
synthetic systems. The expected result is three review findings:

| Priority | Account | System | Reason |
| --- | --- | --- | --- |
| Critical | e002-admin | directory | Privileged account of a terminated employee |
| High | e003-vpn | vpn | Enabled account of a terminated employee |
| Medium | unknown | directory | Human account without an HR roster match |

Two disabled human accounts generate no finding; one service account is
explicitly excluded and counted. The remaining two enabled human accounts
belong to active employees. See [the example JSON report](samples/example-report.json).

### Analyst exercise

- Why is `unknown` not automatically treated as a terminated employee?
- What would you check to distinguish an incomplete HR export from an orphaned
  account?
- Compare the privileged directory account with the VPN account. What additional
  evidence would you obtain before escalating each?
- Make a private copy of the samples, set `e002-admin` to disabled and rerun
  the audit. Confirm that the critical finding disappears while the other two
  remain. This models verification after authorized remediation.

## Input contract

| File | Required columns | Accepted values |
| --- | --- | --- |
| HR roster | employee_id, employment_status | Unique, nonempty employee ID; active or terminated |
| Account inventory | system, account_id, employee_id, enabled, privileged, account_type | Unique system/account pair; true or false for both flags; human or service |

A blank account employee ID is allowed and produces an unmatched finding for
enabled human accounts. IDs and enum values are matched case-insensitively after
trimming whitespace. CSV headers must match the listed column names exactly;
additional columns are ignored. Both exports must contain at least one record.
Duplicate keys, invalid flags, missing fields and invalid statuses fail the audit
instead of silently producing a clean report.

## Security and limitations

- Runs locally with no network access, external dependencies, credentials or
  account modifications.
- The example identities are fictional. Real input and output can contain
  sensitive identifiers; keep them outside the repository and restrict access.
- Severity labels are transparent lab defaults, not proof of compromise.
- Service accounts, contractors absent from HR, recently changed access,
  shared identities, stale exports, ambiguous IDs and actual session/token
  revocation need separate review.
- The tool checks snapshots only; it does not verify real directory settings,
  establish policy compliance, or replace an IAM platform.

## Business use case

A small managed service provider could adapt this into a recurring access
review service for clients, with normalized read-only exports, evidence
retention, an approval workflow, and remediation tracking. Validate that
customers actually need the workflow before building live integrations.
