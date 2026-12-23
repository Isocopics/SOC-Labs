<div align="center">

#  SOC Labs

A collection of the Windows, networking, and SOC labs I'm working through while I build toward an entry-level security role.

</div>

## About this repo

I'm using this repo to keep track of the hands-on side of what I'm learning.

Instead of only reading about logs, networking, and security concepts, I want to actually generate activity, look at what Windows or the network records, and figure out what the evidence is telling me.

Some of these labs are pretty simple right now. That's intentional. I'm building up from the basics and making the investigations more involved as I get better with Windows, networking, PowerShell, Splunk, Linux, and SOC work.

## Labs

| Lab | What I worked on |
|---|---|
| [Windows Authentication Event Log Analysis](./Windows-Authentication-Event-Log-Analysis/) | Looked through successful Windows logons and worked out what the different logon types, accounts, and processes meant |
| [Windows Failed Logon](./Windows-Failed-Logon/) | Generated Event ID 4625 failures and investigated why the logons failed and whether the activity looked suspicious |

## Reproducible practice labs

| Lab | What it demonstrates |
|---|---|
| [Identity Access Audit](./Identity-Access-Audit/) | Read-only Python reconciliation of synthetic HR and account exports to flag offboarding gaps and unmatched enabled identities; includes sample findings and automated tests |

## What I'm working on now

- Windows Security logs
- Networking fundamentals
- SMB traffic and unusual SMB behavior
- Authentication events
- PowerShell
- Splunk / SIEM basics
- SOC alert triage

## How I'm approaching the labs

I'm trying to get into the habit of asking a few basic questions whenever I look at an event or alert:

- What happened?
- Which fields actually tell me that?
- Does the activity make sense?
- What would make it suspicious?
- What would I want to check next?

I'm also leaving in useful mistakes and things that confused me when they helped me understand the event better.

## Next up

Things I want to get into next:

- SMB activity investigation
- Network traffic analysis
- Linux authentication logs
- Splunk investigation
- Suspicious PowerShell activity
- Windows process relationships
- Active Directory
- Authentication timelines across multiple events

> Hostnames, account names, SIDs, and other identifying information are sanitized before anything is published here.
