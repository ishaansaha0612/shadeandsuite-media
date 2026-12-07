# Reel Lab watcher: retired (2026-12-07)

The Windows VM watcher is retired. The reel watcher now runs natively on the Mac
(`~/claude-bridge/watcher/reel_watcher.py`, nightly at 2:13 AM via launchd) and pushes results to
the private jobs repo. A cloud "Reel ingest" task files them into the CRM at 3:07 AM.

If a Claude session on the VM opens this file: do nothing. Do not run the old steps.
