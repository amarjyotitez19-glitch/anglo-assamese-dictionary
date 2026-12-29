# অভিধান AI Pro v2.2.0 (Speed-Optimized Online + OTA Release)

## What's New & Optimized in v2.2.0
- **Parallel Multi-Engine Lookup**: Fires translation, Free Dictionary, and Wiktionary concurrently (`Promise.allSettled`) with race-condition guards, cutting search latency by ~40–60%.
- **0ms Instant LRU Cache**: 300-word quota-safe cache opens previously searched words instantly with one-tap live refresh (`↻`).
- **120Hz Android Scroll Optimization**: Removed per-card `backdrop-filter` scroll bottlenecks using `contain: layout style paint` and added a **120Hz Smooth / Full Blur / Eco Mode** switcher in System.
- **Bilingual Audio**: Listen to both English (`🔊`) and Assamese (`🗣`) pronunciations.
- **Power Tools**: Search clear (`✕`) & Paste-and-Lookup (`📋`), quick AI insight chips (`3 Assamese Examples`, `Formal vs Casual`, `Word Forms`), Vault search + JSON Export/Import backup, bidirectional `EN ↔ AS` Quiz, and native Share card.

## How to Upgrade (No APK Reinstall Needed!)
If you already installed the **v2.1.0** APK:
1. Extract `abhidhan-ai-pro-v2.2.zip` and upload just **`app.html`** and **`version.json`** to your GitHub `main` branch.
2. Open the app on your phone—an inline **Install v2.2.0 Now** banner appears automatically (or tap **System → Check & Install OTA**).

(Uploading all 5 files will also compile a fresh v2.2.0 APK via GitHub Actions if desired.)
