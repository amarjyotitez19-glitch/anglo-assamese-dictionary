# অভিধান AI Pro (Online Anglo-Assamese Dictionary + OTA Updates)

## What Was Fixed for Online Reliability
1. **Native `CapacitorHttp` Enabled**: Routes `fetch()` through Android's native HTTP stack, eliminating Android WebView CORS errors.
2. **Removed Faulty `navigator.onLine` Blocker**: Lookups now attempt live multi-engine fetches immediately with local cache fallback.
3. **4-Engine Online Pipeline (Zero API Key Needed)**:
   - Google Translate GTX (`dt=t&dt=bd&dt=rm&dj=1`) for fast English ↔ Assamese translation, part-of-speech meanings, and romanized pronunciation.
   - Free Dictionary API for IPA, native audio MP3s, definitions, examples, synonyms, and antonyms.
   - English Wiktionary REST API fallback for rare/technical terms.
   - MyMemory backup translator + Datamuse/Assamese Wiktionary live autocomplete.
4. **Live Network Diagnostics**: Test all 4 endpoints with latency readouts right inside the **System** tab.

## How OTA Updates Work (Zero Reinstall!)
1. Upload all extracted files (`index.html`, `app.html`, `version.json`, and `.github/workflows/build-apk.yml`) to your GitHub repo.
2. GitHub Actions automatically bakes your exact `raw.githubusercontent.com/<user>/<repo>/main` URL (plus jsDelivr CDN fallback) into the APK.
3. To push an OTA update later from your phone: edit `app.html` on GitHub and bump `"version"` in `version.json` (e.g., `"2.0.1"`). The installed app detects and installs it over-the-air with crash-safe rollback!
