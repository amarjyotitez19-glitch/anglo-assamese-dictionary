# অভিধান AI Pro v2.4.0 (Fixed APK Icon, True Transparent Bars & Bug-Free UI)

## Fixed & Upgraded in v2.4.0
1. **Guaranteed Custom APK Launcher Icon**:
   - Removes Capacitor's default `mipmap-*` and `drawable-v24/ic_launcher_foreground.xml` / `drawable/ic_launcher_background.xml`.
   - Uses `assets/icons/` when uploaded **OR automatically generates the full adaptive icon pack (`mdpi`–`xxxhdpi` + `mipmap-anydpi-v26`) inside GitHub Actions**—so the custom icon is always set even if you upload only the root files from your phone!
2. **Removed "Online • Fast Engine" Pill Button**:
   - Replaced with a clean, zero-height 3px top shimmer progress bar that only appears during live requests.
3. **True Transparent Top Status Bar & Bottom System Navigation Bar**:
   - Native `MainActivity.java` enables `WindowCompat.setDecorFitsSystemWindows(window, false)`, disables Android 10+ contrast scrims (`enforceStatusBarContrast=false`, `enforceNavigationBarContrast=false`), injects exact Android system-bar insets (`--native-safe-top` / `--native-safe-bottom`), and syncs status/nav icon light/dark contrast automatically when you switch themes.
4. **Bug Fixes & UI Smoothness**:
   - Removed `IntersectionObserver` card invisibility glitches (replaced with GPU keyframe reveals).
   - Auto-hides floating navbar when Android soft keyboard opens.
   - Elastic pull-to-refresh ignores horizontal chip swipes and textareas.
   - Jitter-free navbar slider & tap ripple on rapid taps.

## Upgrade Instructions (APK Rebuild Required for Icon & Transparent System Bars)
Upload `index.html`, `app.html`, `version.json`, `icon-512.png`, and `.github/workflows/build-apk.yml` (uploading `assets/icons/` is optional because GitHub Actions auto-generates them if missing!), wait ~3 minutes in **Actions**, and install the new `Abhidhan-AI-Pro-APK`.
