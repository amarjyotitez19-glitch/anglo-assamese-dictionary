# অভিধান AI Pro v2.3.0 (Icon Pack, Scrolling Physics & Navbar Motion)

## What's New in v2.3.0
- **Complete App Icon Pack**:
  - **Native Android Adaptive Launcher Icons** (`assets/icons/mipmap-*` for `mdpi` through `xxxhdpi` + `mipmap-anydpi-v26` adaptive XMLs) featuring a frosted liquid-glass Assamese `অ` + AI sparkle emblem.
  - **Crisp In-App SVG Icon Pack**: Replaced generic emojis with custom SF-style vector icons across the navbar, search bar, lookup actions, translator, and settings.
  - **4 Selectable In-App Brand Icon Styles** in **System**: *Cobalt*, *Titanium*, *Assam Gold*, and *Emerald*.
- **Realme UI / iPhone 18 Pro Scrolling Effects**:
  - Elastic rubber-band overscroll physics on top & bottom edges with spring snap-back.
  - Pull-to-Refresh live lookup gesture on Lookup cards.
  - Scroll-reactive frosted header compression, Dynamic Island compact mode, staggered GPU card reveals, and a floating Scroll-to-Top pill.
- **Liquid-Glass Navbar Tap Effects**:
  - Fluid sliding glass pill indicator (`translate3d` + elastic spring stretch), radial touch ripple burst, icon spring pop animation, and haptic feedback.
- **Performance & UX Optimizations**:
  - DNS/TLS `<link rel="preconnect">` hints for faster first lookups.
  - Per-tab scroll position memory & delegated keyboard events.
  - Android hardware back-button support via `@capacitor/app`.

## Two Ways to Update
1. **Instant OTA (UI Icon Pack + Scroll FX + Navbar Tap FX)**: Upload `app.html` and `version.json` to your GitHub `main` branch, then tap the update banner inside the app.
2. **Full APK Rebuild (also installs the Native Android Launcher Icon & Hardware Back Button)**: Upload all extracted files (including `assets/icons/`, `index.html`, and `.github/workflows/build-apk.yml`) and install the fresh APK from GitHub Actions.
