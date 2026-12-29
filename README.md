# অভিধান AI Pro v2.1.0 (Online Anglo-Assamese AI Dictionary + OTA)

## Fixed in v2.1.0
- Fixed `Maximum call stack size exceeded` network error caused by `document.write()` re-injecting Capacitor's `CapacitorHttp` fetch wrapper into an infinite loop.
- Replaced bootloader mounting with a safe `DOMParser` DOM swap.
- Disabled `CapacitorHttp` global fetch monkey-patching (`"enabled": false`) and routed live calls directly through Android's native `Capacitor.Plugins.CapacitorHttp.request()` with unpatched browser `fetch()` as fallback.
- Upgraded **System → Run Test** diagnostics to show the active HTTP bridge (`Native CapacitorHttp` vs `Web Fetch`) and test all 5 live APIs plus the OTA manifest server.

## One-Time Upgrade Note
Install the v2.1.0 APK once from GitHub Actions. All future updates (`v2.1.1+`) install directly over-the-air via **System → Check & Install OTA**.
