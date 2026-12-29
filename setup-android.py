#!/usr/bin/env python3
"""
Abhidhan AI Pro — Automated Capacitor 6 Android Setup, Adaptive Icon Pack,
True Edge-to-Edge Transparent System Bars & Post-Build APK Auditor.
"""
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile


def run(cmd):
    print(f"\n>>> {cmd}")
    subprocess.run(cmd, shell=True, check=True)


def verify_apk():
    apk = "android/app/build/outputs/apk/debug/app-debug.apk"
    if not os.path.exists(apk):
        raise SystemExit(f"ERROR: APK not found at {apk}")
    with zipfile.ZipFile(apk, "r") as zf:
        names = zf.namelist()
        ic_files = sorted([n for n in names if "ic_launcher" in n])
        print(f"Found {len(ic_files)} launcher icon entries inside APK:")
        for n in ic_files:
            print(f"  {n} ({zf.getinfo(n).file_size} B)")
        assert any("ic_launcher_foreground" in n for n in ic_files), "Missing adaptive foreground icon!"
        assert any("ic_launcher_background" in n for n in ic_files), "Missing adaptive background icon!"
        assert any("mipmap-anydpi-v26/ic_launcher.xml" in n for n in ic_files), "Missing adaptive XML!"
        assert "res/layout/capacitor_bridge_layout_main.xml" in names, "Missing edge-to-edge bridge layout!"
    print("APK icon & edge-to-edge verification PASSED!")


def prepare_web_assets():
    os.makedirs("www", exist_ok=True)
    for fn in ("index.html", "app.html", "version.json"):
        shutil.copy2(fn, os.path.join("www", fn))
    if os.path.exists("icon-512.png"):
        shutil.copy2("icon-512.png", "www/icon-512.png")
    elif os.path.exists("assets/icons/icon-512.png"):
        shutil.copy2("assets/icons/icon-512.png", "www/icon-512.png")

    repo = os.environ.get("GH_REPO", "").strip()
    if repo:
        for fname in ("www/index.html", "www/app.html"):
            with open(fname, "r", encoding="utf-8") as f:
                txt = f.read()
            txt = txt.replace("__GITHUB_REPO__", repo)
            with open(fname, "w", encoding="utf-8") as f:
                f.write(txt)
        print("Configured OTA repo:", repo)


def init_capacitor():
    run("npm init -y")
    run("npm install @capacitor/core@6 @capacitor/cli@6 @capacitor/android@6 @capacitor/app@6")
    cfg = {
        "appId": "com.abhidhan.ai.pro",
        "appName": "Abhidhan AI Pro",
        "webDir": "www",
        "plugins": {"CapacitorHttp": {"enabled": False}},
        "android": {"allowMixedContent": True},
    }
    with open("capacitor.config.json", "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    run("npx cap add android")
    run("npx cap copy android")


def bump_gradle_version():
    ver_name = "2.8.0"
    if os.path.exists("version.json"):
        try:
            ver_name = json.load(open("version.json", encoding="utf-8")).get("version", ver_name)
        except Exception:
            pass
    ver_code = 280 + int(os.environ.get("RUN_NUM", "1"))
    gradle_path = "android/app/build.gradle"
    with open(gradle_path, "r", encoding="utf-8") as f:
        txt = f.read()
    txt = re.sub(r"versionCode\s+\d+", f"versionCode {ver_code}", txt)
    txt = re.sub(r'versionName\s+"[^"]+"', f'versionName "{ver_name}"', txt)
    with open(gradle_path, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"Set Android versionCode={ver_code}, versionName={ver_name}")


def install_icon_pack():
    res_dir = "android/app/src/main/res"
    for p in glob.glob(os.path.join(res_dir, "mipmap-*")):
        shutil.rmtree(p, ignore_errors=True)
    for stale in (
        "drawable/ic_launcher_background.xml",
        "drawable-v24/ic_launcher_foreground.xml",
        "values/ic_launcher_background.xml",
    ):
        fp = os.path.join(res_dir, stale)
        if os.path.exists(fp):
            os.remove(fp)

    if (
        os.path.exists("assets/icons/mipmap-xxxhdpi/ic_launcher.png")
        and os.path.exists("assets/icons/mipmap-anydpi-v26/ic_launcher.xml")
    ):
        print("Installing pre-built adaptive icon pack from assets/icons/...")
        for src in glob.glob("assets/icons/mipmap-*"):
            dst = os.path.join(res_dir, os.path.basename(src))
            shutil.copytree(src, dst)
        return

    print("Generating full adaptive + monochrome icon pack in CI...")
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
    except ImportError:
        run("sudo apt-get update -qq && sudo apt-get install -y -qq fonts-noto-core python3-pil")
        from PIL import Image, ImageDraw, ImageFilter, ImageFont

    if not glob.glob("/usr/share/fonts/**/NotoSansBengali*.ttf", recursive=True):
        try:
            run("sudo apt-get update -qq && sudo apt-get install -y -qq fonts-noto-core")
        except Exception:
            pass

    DENSITIES = {
        "mdpi": (48, 108),
        "hdpi": (72, 162),
        "xhdpi": (96, 216),
        "xxhdpi": (144, 324),
        "xxxhdpi": (192, 432),
    }

    def make_grad(size):
        img = Image.new("RGBA", (size, size), (0, 0, 0, 255))
        px = img.load()
        for y in range(size):
            ny = y / (size - 1)
            for x in range(size):
                nx = x / (size - 1)
                t = 0.55 * nx + 0.45 * ny
                r = int(11 + 48 * (t ** 1.2) + 52 * max(0.0, 1.0 - math.hypot(nx - 0.85, ny - 0.18) * 1.45))
                g = int(18 + 68 * (1.0 - abs(t - 0.35)) * 0.65 + 70 * max(0.0, 1.0 - math.hypot(nx - 0.18, ny - 0.15) * 1.5))
                b = int(42 + 178 * (0.45 + 0.55 * (1.0 - abs(t - 0.5))) + 40 * max(0.0, 1.0 - math.hypot(nx - 0.82, ny - 0.82) * 1.4))
                g1 = max(0.0, 1.0 - math.hypot(nx - 0.20, ny - 0.16) * 1.65) ** 2
                g2 = max(0.0, 1.0 - math.hypot(nx - 0.84, ny - 0.82) * 1.55) ** 2
                px[x, y] = (
                    min(255, int(r + 18 * g1 + 120 * g2)),
                    min(255, int(g + 125 * g1 + 15 * g2)),
                    min(255, int(b + 165 * g1 + 115 * g2)),
                    255,
                )
        return img

    def draw_star(draw, cx, cy, r_o, r_i, color):
        pts = []
        for i in range(8):
            a = i * (math.pi / 4.0) - math.pi / 2.0
            rad = r_o if i % 2 == 0 else r_i
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        draw.polygon(pts, fill=color)

    cands = sorted(glob.glob("/usr/share/fonts/**/NotoSansBengali*Bold*.ttf", recursive=True))
    cands += sorted(glob.glob("/usr/share/fonts/**/NotoSansBengali*.ttf", recursive=True))
    cands += sorted(glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True))
    font_path = cands[0] if cands else None
    bg_master = make_grad(512)

    def build_fg(size, safe_scale, mono=False):
        c = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        bs = int(size * safe_scale)
        x0 = (size - bs) // 2
        y0 = (size - bs) // 2
        x1, y1 = x0 + bs, y0 + bs
        rad = int(bs * 0.27)
        if not mono:
            sh = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 8, x1, y1 + 8], radius=rad, fill=(5, 8, 22, 118))
            c = Image.alpha_composite(c, sh.filter(ImageFilter.GaussianBlur(12)))
            tl = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            td = ImageDraw.Draw(tl)
            td.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=(255, 255, 255, 42), outline=(255, 255, 255, 145), width=4)
            td.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y0 + int(bs * 0.43)], radius=int(rad * 0.84), fill=(255, 255, 255, 30))
            c = Image.alpha_composite(c, tl)
        glyph = "অ" if (font_path and "Bengali" in font_path) else "A"
        font = ImageFont.truetype(font_path, int(bs * 0.59)) if font_path else ImageFont.load_default()
        bb = font.getbbox(glyph)
        gx = x0 + (bs - (bb[2] - bb[0])) / 2 - bb[0] - bs * 0.05
        gy = y0 + (bs - (bb[3] - bb[1])) / 2 - bb[1] + bs * 0.07
        tx = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ImageDraw.Draw(tx).text((gx, gy), glyph, font=font, fill=(255, 255, 255, 255))
        c = Image.alpha_composite(c, tx)
        sp = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw_star(ImageDraw.Draw(sp), x1 - bs * 0.21, y0 + bs * 0.20, bs * 0.135, bs * 0.036, (255, 255, 255, 255))
        c = Image.alpha_composite(c, sp)
        return c

    mono_master = build_fg(512, 0.58, mono=True)
    if os.path.exists("icon-512.png"):
        sq_master = Image.open("icon-512.png").convert("RGBA").resize((512, 512), Image.Resampling.LANCZOS)
        if font_path and "Bengali" in font_path:
            fg_master = build_fg(512, 0.60, mono=False)
        else:
            fg_master = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
            inner = sq_master.resize((332, 332), Image.Resampling.LANCZOS)
            fg_master.paste(inner, (90, 90), inner)
    else:
        fg_master = build_fg(512, 0.60, mono=False)
        comp = Image.alpha_composite(bg_master, build_fg(512, 0.76, mono=False))
        m_sq = Image.new("L", (512, 512), 0)
        ImageDraw.Draw(m_sq).rounded_rectangle([0, 0, 511, 511], radius=115, fill=255)
        sq_master = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        sq_master.paste(comp, (0, 0), m_sq)

    m_rd = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(m_rd).ellipse([0, 0, 511, 511], fill=255)
    rd_master = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    rd_master.paste(sq_master, (0, 0), m_rd)

    for d, (lpx, apx) in DENSITIES.items():
        mdir = os.path.join(res_dir, f"mipmap-{d}")
        os.makedirs(mdir, exist_ok=True)
        sq_master.resize((lpx, lpx), Image.Resampling.LANCZOS).save(os.path.join(mdir, "ic_launcher.png"), optimize=True)
        rd_master.resize((lpx, lpx), Image.Resampling.LANCZOS).save(os.path.join(mdir, "ic_launcher_round.png"), optimize=True)
        fg_master.resize((apx, apx), Image.Resampling.LANCZOS).save(os.path.join(mdir, "ic_launcher_foreground.png"), optimize=True)
        bg_master.resize((apx, apx), Image.Resampling.LANCZOS).save(os.path.join(mdir, "ic_launcher_background.png"), optimize=True)
        mono_master.resize((apx, apx), Image.Resampling.LANCZOS).save(os.path.join(mdir, "ic_launcher_monochrome.png"), optimize=True)

    any_dir = os.path.join(res_dir, "mipmap-anydpi-v26")
    os.makedirs(any_dir, exist_ok=True)
    axml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@mipmap/ic_launcher_background" />\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
        '    <monochrome android:drawable="@mipmap/ic_launcher_monochrome" />\n'
        '</adaptive-icon>\n'
    )
    for fn in ("ic_launcher.xml", "ic_launcher_round.xml"):
        with open(os.path.join(any_dir, fn), "w", encoding="utf-8") as f:
            f.write(axml)
    print("Generated full adaptive + monochrome icon pack successfully.")


def configure_native_edge_to_edge():
    mf_path = "android/app/src/main/AndroidManifest.xml"
    ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
    tree = ET.parse(mf_path)
    root = tree.getroot()
    ns = "{http://schemas.android.com/apk/res/android}"

    existing = {el.get(ns + "name") for el in root.findall("uses-permission")}
    for perm in ("android.permission.INTERNET", "android.permission.ACCESS_NETWORK_STATE"):
        if perm not in existing:
            root.append(ET.Element("uses-permission", {ns + "name": perm}))

    app = root.find("application")
    if app is not None:
        app.set(ns + "usesCleartextTraffic", "true")
        app.set(ns + "hardwareAccelerated", "true")
        app.set(ns + "icon", "@mipmap/ic_launcher")
        app.set(ns + "roundIcon", "@mipmap/ic_launcher_round")

    ET.indent(tree, space="    ")
    tree.write(mf_path, encoding="utf-8", xml_declaration=True)

    os.makedirs("android/app/src/main/res/layout", exist_ok=True)
    with open("android/app/src/main/res/layout/capacitor_bridge_layout_main.xml", "w", encoding="utf-8") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<androidx.coordinatorlayout.widget.CoordinatorLayout xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:layout_width="match_parent"\n'
            '    android:layout_height="match_parent"\n'
            '    android:fitsSystemWindows="false">\n'
            '    <WebView\n'
            '        android:id="@+id/webview"\n'
            '        android:layout_width="match_parent"\n'
            '        android:layout_height="match_parent" />\n'
            '</androidx.coordinatorlayout.widget.CoordinatorLayout>\n'
        )

    java_path = "android/app/src/main/java/com/abhidhan/ai/pro/MainActivity.java"
    os.makedirs(os.path.dirname(java_path), exist_ok=True)
    with open(java_path, "w", encoding="utf-8") as f:
        f.write(r"""package com.abhidhan.ai.pro;

import android.content.res.Configuration;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.speech.tts.TextToSpeech;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import java.util.Locale;

import androidx.coordinatorlayout.widget.CoordinatorLayout;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    private int safeTopDp = 28;
    private int safeBottomDp = 16;
    private boolean imeVisible = false;
    private boolean currentLightBars = false;
    private TextToSpeech tts = null;
    private boolean ttsReady = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        boolean nightMode = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        currentLightBars = !nightMode;
        configureTransparentEdgeToEdge();
        setupEdgeToEdgeWebViewAndInsets();
        initNativeTts();
    }

    @Override
    public void onDestroy() {
        if (tts != null) {
            try { tts.stop(); tts.shutdown(); } catch (Exception ignored) {}
            tts = null;
        }
        super.onDestroy();
    }

    private void initNativeTts() {
        try {
            tts = new TextToSpeech(this, status -> {
                if (status == TextToSpeech.SUCCESS) {
                    ttsReady = true;
                }
            });
        } catch (Exception ignored) {}
    }

    @Override
    public void onResume() {
        super.onResume();
        configureTransparentEdgeToEdge();
        stripFitsSystemWindows(findViewById(android.R.id.content));
        pushInsetsToWebView();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            configureTransparentEdgeToEdge();
        }
    }

    private void configureTransparentEdgeToEdge() {
        Window window = getWindow();
        WindowCompat.setDecorFitsSystemWindows(window, false);
        window.clearFlags(
                WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS
                        | WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION
        );
        window.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
        window.setStatusBarColor(Color.TRANSPARENT);
        window.setNavigationBarColor(Color.TRANSPARENT);

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            WindowManager.LayoutParams lp = window.getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            window.setAttributes(lp);
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            window.setStatusBarContrastEnforced(false);
            window.setNavigationBarContrastEnforced(false);
        }
        applySystemBarIcons(currentLightBars);
    }

    private void applySystemBarIcons(boolean isLightBackground) {
        currentLightBars = isLightBackground;
        Window window = getWindow();
        View decor = window.getDecorView();
        WindowInsetsControllerCompat ctrl = WindowCompat.getInsetsController(window, decor);
        if (ctrl != null) {
            ctrl.setAppearanceLightStatusBars(isLightBackground);
            ctrl.setAppearanceLightNavigationBars(isLightBackground);
        }
    }

    private void stripFitsSystemWindows(View view) {
        if (view == null) return;
        view.setFitsSystemWindows(false);
        view.setPadding(0, 0, 0, 0);
        if (view instanceof CoordinatorLayout) {
            ((CoordinatorLayout) view).setStatusBarBackground(null);
        }
        if (view instanceof ViewGroup) {
            ViewGroup vg = (ViewGroup) view;
            for (int i = 0; i < vg.getChildCount(); i++) {
                stripFitsSystemWindows(vg.getChildAt(i));
            }
        }
    }

    private void pushInsetsToWebView() {
        if (getBridge() == null || getBridge().getWebView() == null) return;
        final WebView wv = getBridge().getWebView();
        final String js = "try{"
                + "document.documentElement.style.setProperty('--native-safe-top','" + safeTopDp + "px');"
                + "document.documentElement.style.setProperty('--native-safe-bottom','" + safeBottomDp + "px');"
                + "if(window.__onNativeInsets){window.__onNativeInsets(" + safeTopDp + "," + safeBottomDp + "," + (imeVisible ? "true" : "false") + ");}"
                + "}catch(e){}";
        wv.post(() -> wv.evaluateJavascript(js, null));
    }

    private void setupEdgeToEdgeWebViewAndInsets() {
        View contentRoot = findViewById(android.R.id.content);
        stripFitsSystemWindows(contentRoot);

        if (getBridge() != null && getBridge().getWebView() != null) {
            WebView wv = getBridge().getWebView();
            wv.setBackgroundColor(Color.TRANSPARENT);
            wv.setOverScrollMode(View.OVER_SCROLL_ALWAYS);
            wv.setVerticalScrollBarEnabled(false);
            wv.setHorizontalScrollBarEnabled(false);
            wv.getSettings().setMediaPlaybackRequiresUserGesture(false);
            wv.addJavascriptInterface(new SystemBarBridge(), "AbhidhanNative");
            wv.postDelayed(this::pushInsetsToWebView, 350);
            wv.postDelayed(this::pushInsetsToWebView, 900);
        }

        if (contentRoot != null) {
            ViewCompat.setOnApplyWindowInsetsListener(contentRoot, (v, windowInsets) -> {
                float density = getResources().getDisplayMetrics().density;
                if (density <= 0f) density = 1f;
                Insets bars = windowInsets.getInsets(
                        WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout()
                );
                Insets ime = windowInsets.getInsets(WindowInsetsCompat.Type.ime());
                safeTopDp = Math.round(bars.top / density);
                safeBottomDp = Math.round(bars.bottom / density);
                imeVisible = windowInsets.isVisible(WindowInsetsCompat.Type.ime());

                stripFitsSystemWindows(v);
                v.setPadding(0, 0, 0, imeVisible ? ime.bottom : 0);
                pushInsetsToWebView();
                return WindowInsetsCompat.CONSUMED;
            });
            ViewCompat.requestApplyInsets(contentRoot);
        }
    }

    public class SystemBarBridge {
        @JavascriptInterface
        public String getInsets() {
            return "{\"top\":" + safeTopDp
                    + ",\"bottom\":" + safeBottomDp
                    + ",\"ime\":" + (imeVisible ? "true" : "false")
                    + ",\"edgeToEdge\":true}";
        }

        @JavascriptInterface
        public void requestInsets() {
            runOnUiThread(() -> {
                View root = findViewById(android.R.id.content);
                if (root != null) ViewCompat.requestApplyInsets(root);
                pushInsetsToWebView();
            });
        }

        @JavascriptInterface
        public void setSystemBarTheme(final boolean isLightBackground) {
            runOnUiThread(() -> {
                applySystemBarIcons(isLightBackground);
                configureTransparentEdgeToEdge();
            });
        }

        @JavascriptInterface
        public boolean hasTts() {
            return ttsReady && tts != null;
        }

        @JavascriptInterface
        public boolean speak(final String text, final String langTag, final float rate) {
            if (!ttsReady || tts == null || text == null || text.trim().isEmpty()) return false;
            runOnUiThread(() -> {
                try {
                    Locale loc = "as-IN".equalsIgnoreCase(langTag) ? new Locale("as", "IN") : Locale.US;
                    int res = tts.setLanguage(loc);
                    String toSpeak = text;
                    if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
                        if ("as-IN".equalsIgnoreCase(langTag)) {
                            int bnRes = tts.setLanguage(new Locale("bn", "IN"));
                            if (bnRes == TextToSpeech.LANG_MISSING_DATA || bnRes == TextToSpeech.LANG_NOT_SUPPORTED) {
                                return;
                            }
                            toSpeak = text.replace('\u09F0', '\u09B0').replace('\u09F1', '\u09AC');
                        } else {
                            tts.setLanguage(Locale.US);
                        }
                    }
                    tts.setSpeechRate(rate > 0.2f ? rate : 1.0f);
                    tts.speak(toSpeak, TextToSpeech.QUEUE_FLUSH, null, "abhidhan_tts");
                } catch (Exception ignored) {}
            });
            return true;
        }

        @JavascriptInterface
        public void stopSpeak() {
            if (tts != null) {
                runOnUiThread(() -> {
                    try { tts.stop(); } catch (Exception ignored) {}
                });
            }
        }
    }
}
""")

    styles = {
        "values": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme" parent="Theme.AppCompat.DayNight.NoActionBar">
        <item name="colorPrimary">@color/colorPrimary</item>
        <item name="colorPrimaryDark">@color/colorPrimaryDark</item>
        <item name="colorAccent">@color/colorAccent</item>
    </style>
    <style name="AppTheme.Base" parent="AppTheme">
        <item name="windowActionBar">false</item>
        <item name="windowNoTitle">true</item>
        <item name="android:windowBackground">#F1F4F9</item>
        <item name="android:statusBarColor">@android:color/transparent</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:windowDrawsSystemBarBackgrounds">true</item>
        <item name="android:windowTranslucentStatus">false</item>
        <item name="android:windowTranslucentNavigation">false</item>
    </style>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base" />
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
        "values-night": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.Base" parent="AppTheme">
        <item name="windowActionBar">false</item>
        <item name="windowNoTitle">true</item>
        <item name="android:windowBackground">#05070C</item>
        <item name="android:statusBarColor">@android:color/transparent</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:windowDrawsSystemBarBackgrounds">true</item>
        <item name="android:windowTranslucentStatus">false</item>
        <item name="android:windowTranslucentNavigation">false</item>
    </style>
</resources>
""",
        "values-v23": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base">
        <item name="android:windowLightStatusBar">true</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
        "values-night-v23": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base">
        <item name="android:windowLightStatusBar">false</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
        "values-v28": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base">
        <item name="android:windowLightStatusBar">true</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
        "values-night-v28": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base">
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
        "values-v29": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base">
        <item name="android:windowLightStatusBar">true</item>
        <item name="android:windowLightNavigationBar">true</item>
        <item name="android:enforceStatusBarContrast">false</item>
        <item name="android:enforceNavigationBarContrast">false</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
        "values-night-v29": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="AppTheme.Base">
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:windowLightNavigationBar">false</item>
        <item name="android:enforceStatusBarContrast">false</item>
        <item name="android:enforceNavigationBarContrast">false</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
    <style name="AppTheme.NoActionBarLaunch" parent="AppTheme.NoActionBar" />
</resources>
""",
    }
    for folder, xml_txt in styles.items():
        d = os.path.join("android/app/src/main/res", folder)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "styles.xml"), "w", encoding="utf-8") as f:
            f.write(xml_txt)
    print("Configured native edge-to-edge transparent status & navigation bars cleanly.")


if __name__ == "__main__":
    if "--verify" in sys.argv:
        verify_apk()
    else:
        prepare_web_assets()
        init_capacitor()
        bump_gradle_version()
        install_icon_pack()
        configure_native_edge_to_edge()
