# Windows Failed Logon Investigation

## Objective

Investigate Windows Security Event ID `4625` and determine whether the failed authentication was suspicious or explained by the controlled lab activity.

## Environment

- Operating System: Windows 11
- Host: [REDACTED HOSTNAME]
- Test Account: [LAB TEST ACCOUNT]
- Log Source: Windows Security Event Log
- Investigation Type: Controlled local authentication test

## Event Observed

- Event ID: `4625` (`An account failed to log on`)
- Logon Type: 2
- Account Name: [LAB TEST ACCOUNT]
- Source Network Address: 127.0.0.1
- Failure Reason: Unknown user name or bad password
- Status: `0xC000006D`
- Substatus: `0xC000006A`
- Caller Process: `C:\Windows\System32\svchost.exe`
- Logon Process: `User32`
- Authentication Package: `Negotiate`

## Analysis

Event ID `4625` records an unsuccessful logon; it does not establish malicious activity on its own. In this event, Logon Type `2` identifies an interactive sign-in at the computer. The target account matched the temporary account used in the test, and the event time matched the test window.

The source network address was `127.0.0.1`, the IPv4 loopback address. That supports a local origin, although network fields can be absent or of limited value for interactive logons and should not be used alone to classify the event.

Status `0xC000006D` is the general logon-failure code. Substatus `0xC000006A` is more specific: the account name was valid, but the password was incorrect. `User32` is consistent with an interactive Windows sign-in, while `Negotiate` means Windows selected an available authentication protocol rather than naming the final protocol in this field.

The account, timestamp, logon type, failure code, and local context all matched the controlled test. A production investigation would also compare nearby `4625` events, look for a subsequent successful logon (`4624`), and check for account lockouts (`4740`) before closing the alert.

## Assessment

**Risk Level: Informational / Benign**

The event was consistent with the controlled failed sign-in. The reviewed evidence did not indicate a remote attempt, password spraying, brute force, or lateral movement.

## Conclusion

This event was fully explained by intentional lab activity. No containment was required.

## Analyst Action

- Confirmed the failed authentication event was expected.
- Determined the activity was benign.
- No containment or remediation was required.
- Removed the temporary lab test account after testing.
- Investigation closed.

## Key Takeaways

- Event ID 4625 indicates a failed Windows logon attempt.
- Logon Type 2 represents an interactive/local sign-in.
- `127.0.0.1` is the IPv4 loopback address, but source data must be interpreted with the logon type and other evidence.
- Substatus `0xC000006A` indicates an incorrect password.
- A security event should be interpreted using context, not the Event ID alone.

See [windows-failed-logon-investigation-natural2.md](windows-failed-logon-investigation-natural2.md) for the investigation narrative and PowerShell queries.
