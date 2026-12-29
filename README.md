# অভিধান AI Pro v2.8.0 (Bug-Fix & Audio Optimization Release)

## Fixed in v2.8.0
1. **Top Dashboard Blackout on Scroll Fixed**: Removed the opaque dark `header::before` overlay that turned the top dashboard black when scrolling. The ambient gradient now stays seamlessly visible across the transparent status bar, header, and scrolling canvas, separated by a crisp 1px glass hairline.
2. **Speech Playback Fixed on Android WebView**:
   - **Works immediately via OTA (no APK reinstall needed)**: Uses gesture-unlocked Web Audio API (`AudioContext`) + native `CapacitorHttp` binary MP3 streaming with multi-engine fallback (FreeDict MP3 → Google TTS → Youdao EN, plus Assamese phonetic TTS mapping) and 30-clip 0ms memory cache.
   - **Native Offline Android TTS (when rebuilt as v2.8.0 APK)**: `setup-android.py` injects Android's native `TextToSpeech` engine + `setMediaPlaybackRequiresUserGesture(false)` into `MainActivity.java`.

## How to Install
- **Fast 10-Second OTA (Fixes BOTH bugs immediately on your v2.6.0 APK):** Upload **`app.html`** and **`version.json`** to your GitHub `main` branch, then tap **⬇ v2.8.0** inside the app.
- **Optional Full APK Build (adds native offline Android TTS):** Upload all files from this ZIP to GitHub and download the fresh APK from **Actions**.
