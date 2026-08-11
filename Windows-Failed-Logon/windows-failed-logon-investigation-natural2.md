# Windows Failed Logon Investigation

> Public portfolio note: hostname and test-account details have been sanitized.

## Goal

I wanted to generate a real Windows failed-logon event, find it in the Security log, and work through the fields the way I would during basic SOC triage.

## Lab Setup

- Windows 11
- Local test account: `[LAB TEST ACCOUNT]`
- Log source: Windows Security log
- Event investigated: `4625` - failed logon

## What I Did

I created a temporary local account, locked the workstation, and intentionally entered the wrong password several times. After signing back in, I used PowerShell to pull the recent `4625` events from the Security log.

I first matched the hostname, target account, and timestamp to the test. I then reviewed the logon type, source address, status and substatus codes, logon process, authentication package, and caller process. To scope the activity, I checked the same time window for other failures, successful logons, and account lockouts. I removed the temporary account after the test was finished.

## Event Details

- Event ID: `4625`
- Logon Type: `2`
- Account Name: `[LAB TEST ACCOUNT]`
- Source Network Address: `127.0.0.1`
- Failure Reason: Unknown user name or bad password
- Status: `0xC000006D`
- Substatus: `0xC000006A`
- Caller Process: `C:\Windows\System32\svchost.exe`
- Logon Process: `User32`
- Authentication Package: `Negotiate`

## Analysis

Event ID `4625` means that a logon attempt failed. It is a starting point for investigation, not proof of an attack.

`Logon Type 2` identifies an interactive sign-in at the computer. The source address was `127.0.0.1`, the IPv4 loopback address, which supported a local origin in this test. Source network fields are not always populated for interactive logons, however, so this field should be weighed with the logon type, account, timestamp, and process data.

Status `0xC000006D` is a general logon-failure code. Substatus `0xC000006A` narrows the reason to a valid account with an incorrect password. The failure-reason text is deliberately broad, so the substatus provides the more useful explanation. `User32` is consistent with a Windows interactive sign-in. `Negotiate` indicates that Windows negotiated an authentication protocol; it does not, by itself, identify the final protocol used.

The target account and event time matched the controlled test. The Type `2` logon, incorrect-password substatus, and local context were consistent with that explanation. After scoping the surrounding authentication events, I found no pattern suggesting a remote attempt, password spray, brute force, or lateral movement.

## Assessment

**Risk: Informational / Benign**

This was expected lab activity. The failed logon was fully explained by the controlled test, so no containment or remediation was needed.

## Commands Used

```powershell
# Check whether failed logons are being audited
auditpol /get /subcategory:"Logon"

# Pull recent failed-logon events and expose the event fields
Get-WinEvent -FilterHashtable @{
    LogName='Security'
    Id=4625
    StartTime=(Get-Date).AddMinutes(-15)
} | Select-Object TimeCreated, MachineName, Id, Message

# Scope failures, successes, and account lockouts in the same window
Get-WinEvent -FilterHashtable @{
    LogName='Security'
    Id=4624,4625,4740
    StartTime=(Get-Date).AddMinutes(-15)
} | Sort-Object TimeCreated |
    Select-Object TimeCreated, Id, MachineName, Message

# Remove the temporary account after testing
Remove-LocalUser -Name "[LAB TEST ACCOUNT]"
```

## What I Learned

The main takeaway was that a `4625` by itself does not mean an attack. The useful evidence is the context around it: the target account, logon type, source, status codes, timing, process data, volume, and nearby authentication events.

In this case, those details made the event easy to classify as benign.

## Skills Practiced

- Windows Security log analysis
- Event ID `4625` interpretation
- Authentication-failure triage
- Windows logon types
- Status and substatus code interpretation
- PowerShell log querying with `Get-WinEvent`
- Basic SOC-style scoping and documentation
- Lab cleanup with PowerShell
