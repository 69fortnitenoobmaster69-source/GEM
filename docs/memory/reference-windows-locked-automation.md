---
name: reference-windows-locked-automation
description: A locked Windows workstation blocks ALL UI automation — the one root cause behind three different misleading error messages
metadata: 
  node_type: memory
  type: reference
  originSessionId: 843c6d7b-688e-474b-b2f1-52612cd68b24
  modified: 2026-08-14T19:22:56.734Z
---

When the workstation is locked, Windows denies input injection, clipboard access
and screen capture to **every** process, regardless of elevation. One cause, three
unrelated-looking symptoms:

- `SendKeys::SendWait` → `Win32Exception: "Access is denied"`
- `OpenClipboard` → `(5, 'OpenClipboard', 'Access is denied.')`
- windows-mcp `Snapshot` → `"Error capturing desktop state: screen grab failed"`

"Access is denied" reads like an elevation problem and sends you chasing UIPI /
integrity levels. It usually is not. **Check the lock first — it is one line:**

```powershell
if (Get-Process LogonUI -ErrorAction SilentlyContinue) { "LOCKED" }
```

`LogonUI.exe` owns the secure desktop while locked. Note `OpenInputDesktop` still
reports `Default` and both processes can report `normal` integrity, so neither of
those disproves a lock.

Two consequences worth building in:

1. **A script that cannot type must not report success.** PowerShell's default
   `$ErrorActionPreference = "Continue"` lets a failed `SendWait` print an
   exception and then fall straight through to `Write-Host "sent"`. Set
   `ErrorActionPreference = "Stop"` and wrap the send in try/catch.
2. **Anything that waits on a human should not count locked time against a
   give-up limit**, or an overnight lock exhausts the retry budget before anyone
   logs back in.

The fix for unattended work is a `-WaitForUnlock` mode: poll `LogonUI` every 15 s,
sleep ~8 s after it clears (the shell needs a moment before it accepts injected
input), then act. Used by [[project-gem-continuous-run]].
