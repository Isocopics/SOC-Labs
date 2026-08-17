# Windows Hard Freeze Investigation

## Overview

This mini-lab documents a real troubleshooting investigation of a Windows laptop that experienced a complete hard freeze requiring a forced shutdown.

The goal was to investigate methodically, preserve evidence, avoid premature conclusions, and narrow the likely cause using Windows logs and Dell hardware diagnostics.

## Incident Summary

**Date:** 2026-08-16  
**Device:** Dell Inspiron 15 3520  
**Symptom:** Complete system freeze requiring forced power-off

During the incident:

- the display stopped responding
- mouse and keyboard input stopped responding
- closing the laptop lid did not trigger the expected display/power behavior
- the system required a forced shutdown
- the laptop was connected to AC power

## Investigation Steps

### 1. Reliability Monitor
Reliability Monitor confirmed an improper Windows shutdown but did not identify the root cause.

### 2. Event Viewer
System logs were reviewed around the incident.

Notable events included:

- **Kernel-Power 41**
- **EventLog 6008**
- **Kernel-PnP 219 / WUDFRd warnings**

The Kernel-PnP warnings occurred during the reboot sequence and were not treated as confirmed causes of the freeze.

### 3. Crash Dump Review
The following locations were checked:

```text
C:\Windows\LiveKernelReports
C:\Windows\Minidump
```

No dump associated with the incident was generated.

### 4. Device Manager
Device Manager showed no active warnings or reported device faults after reboot.

### 5. Dell Pre-Boot Diagnostics
Dell SupportAssist pre-boot hardware diagnostics were run outside Windows.

Results:

| Test | Result |
|---|---|
| Quick hardware diagnostic | PASS |
| Advanced hardware diagnostic | PASS |
| AC charger test | PASS |
| Keyboard test | PASS |
| Dell result code | 000 |
| Reported hardware issues | None |

## Assessment

The investigation did **not identify a confirmed root cause**.

The absence of a crash dump and the complete system lock indicate that Windows was unable to record a normal bugcheck or useful crash artifact before power was forcibly removed.

Because Dell's pre-boot hardware diagnostics passed, no obvious hardware failure was identified during testing.

Remaining possibilities include:

- intermittent driver/kernel deadlock
- graphics subsystem or driver issue
- firmware or power-management issue
- intermittent RAM or storage problem that did not reproduce during diagnostics

## Response / Next Steps

If the issue recurs:

1. Attempt `Win + Ctrl + Shift + B` before forcing shutdown to test whether the graphics driver can recover.
2. Record:
   - applications running
   - memory usage
   - AC/battery state
   - peripherals connected
   - system temperature/fan behavior
3. Recheck Event Viewer and crash-report directories immediately after reboot.
4. Compare the second incident against this baseline before changing drivers or firmware.

## Evidence

- `evidence/dell_supportassist_preboot_pass_redacted.png`
- `evidence/event_viewer_system_overview.png`
- `evidence/kernel_pnp_219_pci.txt`
- `evidence/kernel_pnp_219_intel_audio.txt`
- `notes/investigation_timeline.md`

## Skills Demonstrated

- Windows Event Viewer analysis
- Reliability Monitor review
- endpoint troubleshooting
- hardware/software fault isolation
- evidence preservation
- hypothesis-driven investigation
- conservative incident documentation

## Conclusion

No hardware fault was identified during pre-boot diagnostics, and Windows did not generate a crash dump. The incident remains unresolved pending recurrence or additional evidence.

This investigation demonstrates a structured troubleshooting process rather than assuming that the first warning observed was the root cause.
