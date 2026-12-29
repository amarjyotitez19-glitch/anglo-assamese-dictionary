# অভিধান AI Pro v2.5.0 (Deep-Fixed Transparent Bars, Guaranteed APK Icon & 120Hz Smooth Scroll)

## Root Causes Fixed in v2.5.0
1. **Why Top & Bottom System Bars Weren't Transparent Before**:
   - Capacitor's root `CoordinatorLayout` sets `android:fitsSystemWindows="true"` and draws an opaque `statusBarBackground`, shrinking the WebView between the two bars even when `WindowCompat.setDecorFitsSystemWindows(window, false)` is called.
   - **Fixed**: `MainActivity.java` now recursively strips `fitsSystemWindows` and `statusBarBackground` from `android.R.id.content` (plus overrides `capacitor_bridge_layout_main.xml`), consumes `WindowInsets` (`WindowInsetsCompat.CONSUMED`), clears `FLAG_TRANSLUCENT_*`, disables Android 10+ contrast scrims (`enforceStatusBarContrast=false`, `enforceNavigationBarContrast=false`), and pushes exact dp insets to CSS `--native-safe-top` & `--native-safe-bottom`.
2. **Why APK Launcher Icon Didn't Change Before**:
   - Every previous APK compiled with `versionCode 1`, causing Realme UI / Android launchers to keep the cached Capacitor icon from the first install. Also, mobile uploads frequently miss `.github/workflows/build-apk.yml` (hidden folder).
   - **Fixed**: Auto-bumps `versionCode` (`250 + run_number`) & `versionName` (`2.5.0`), deletes Capacitor's default launcher drawables, builds adaptive + monochrome icons right inside GitHub Actions, and verifies the final APK contents post-build.
3. **120Hz Ultra-Smooth Scrolling**:
   - Removed synchronous `scrollHeight`/`clientHeight` layout reads inside `touchmove`.
   - Removed mid-scroll `backdrop-filter` toggling on the header and removed the oversized `#scrollStage` `will-change` layer.
   - Enabled native Android GPU overscroll (`OVER_SCROLL_ALWAYS`), a static GPU-promoted `.bg-canvas` layer, and `content-visibility: auto` on list cards.

## IMPORTANT: How to Make Sure GitHub Runs v2.5.0 From Mobile
1. In your GitHub repo on your phone, open `.github/workflows/build-apk.yml` → tap the **pencil (Edit)** icon → replace its full contents with the new `.github/workflows/build-apk.yml` from this ZIP and commit. (Uploading files to the repo root does NOT overwrite `.github/workflows/build-apk.yml`!)
2. Upload `index.html`, `app.html`, `version.json`, and `icon-512.png` to the repo root.
3. Wait for **Build Abhidhan AI Pro APK** in the **Actions** tab (you will see `Verify Custom Icons & Edge-to-Edge Inside Built APK` pass in green), download `Abhidhan-AI-Pro-APK`, and install.
4. Open **System** inside the app — **Android Native Shell** should now read **`Edge-to-Edge Active (Top XXdp • Nav XXdp)`**.
