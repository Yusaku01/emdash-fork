---
"@emdash-cms/sandbox-workerd": patch
---

Fixes a `kill EPERM` error that could be thrown when the process exits after a workerd child process failed to start. EmDash no longer sends a signal to a workerd process that never spawned.
