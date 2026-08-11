<div align="center">

# 🛡️ SOC Labs

### Hands-on blue-team investigations, Windows telemetry, networking, and SOC triage

Building practical security skills by generating activity, collecting evidence, investigating what happened, and documenting the result.

</div>

---

## About This Repository

This repository documents hands-on SOC and blue-team labs as I build practical investigation skills.

The focus is not just completing coursework. Each lab is meant to show how I approach security telemetry:

**Generate activity → collect evidence → investigate → assess risk → document findings**

As the repository grows, I plan to add investigations involving Windows and Linux logs, network traffic, SMB behavior, Splunk/SIEM queries, PowerShell activity, authentication events, and other common SOC alert types.

## Investigations

| Lab | Focus | Tools / Concepts | Status |
|---|---|---|---|
| [Windows Failed Logon](./Windows-Failed-Logon/) | Investigated a controlled Windows authentication failure and determined whether the event was suspicious or benign | Event ID 4625, PowerShell, Windows Security Log, Logon Types, status/substatus codes | ✅ Complete |

## Current Focus

- Windows Security Event analysis
- Networking fundamentals and traffic interpretation
- SMB alerts and unusual SMB behavior
- Authentication and account activity
- PowerShell investigation
- Splunk / SIEM fundamentals
- SOC alert triage and documentation

## Skills Being Developed

- Security log analysis
- Windows Event ID interpretation
- Network protocol analysis
- Alert triage
- Authentication investigation
- SMB traffic analysis
- PowerShell
- Splunk / SIEM querying
- Incident scoping
- Risk assessment
- Technical investigation write-ups
- Git / GitHub documentation

## Lab Approach

For each investigation, I try to answer a few basic questions:

1. **What happened?**
2. **What evidence supports that conclusion?**
3. **Is the activity expected, suspicious, or malicious?**
4. **What additional data would I check in a production environment?**
5. **What action, if any, should the analyst take?**

## Roadmap

Planned additions include:

- SMB activity investigation
- Network traffic investigation
- Linux authentication investigation
- Splunk-based alert investigation
- Suspicious PowerShell investigation
- Windows process / parent-child process analysis
- Basic Active Directory lab
- Multi-event authentication timeline analysis

---

> This is a learning portfolio. Lab systems, accounts, hostnames, and other identifying information are sanitized before publication.
