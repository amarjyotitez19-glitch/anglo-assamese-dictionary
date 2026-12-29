# অভিধান AI Pro v2.6.0 (Mobile-Friendly Build + True Transparent Bars + Custom APK Icon)

## Why Your Screenshot Showed Old Icon & Solid Bars
In your screenshot, the subtitle read **`v2.5.0 • OTA Live`** — meaning your phone was still running the **old APK shell** and only loaded `app.html` over-the-air (OTA). OTA can update UI/JS, but **cannot** change the Android launcher icon or native `MainActivity.java` transparent bars.

## Effortless Mobile Setup (One-Time Tiny Workflow)
1. On GitHub, open **`.github/workflows/build-apk.yml`** → tap Edit (pencil) → replace with the tiny 36-line workflow from this ZIP and commit.
2. Upload **`setup-android.py`**, **`index.html`**, **`app.html`**, **`version.json`**, and **`icon-512.png`** to your repo root.
3. Wait ~3 minutes in **Actions** → download **`Abhidhan-AI-Pro-APK`**.
4. **Uninstall the old app once** (clears launcher icon cache) and install the new `app-debug.apk`.
5. Confirm inside the app: subtitle says **`v2.6.0 • APK`** (not `OTA Live`) and **System → Android Native Shell** says **`Edge-to-Edge Active`**.
