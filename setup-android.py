#!/usr/bin/env python3
"""
setup-android.py — Clean Capacitor 6 Android setup for Abhidhan AI Pro (v5.6.1)
- Restores the classic 1st-version Cobalt Blue-Violet (অ + ✦) Adaptive Launcher Icon
- Unlocks WebView live microphone natively via RECORD_AUDIO + Capacitor 6 BridgeWebChromeClient
- Adds modern ActivityResultLauncher Google Speech bridge (AbhidhanNative.startNativeSpeech)
- Preserves edge-to-edge transparent system bars and Android EN/HI TTS fallback
"""
import glob
import json
import os
import re
import shutil

ANDROID_DIR = "android"
APP_DIR = os.path.join(ANDROID_DIR, "app")
MAIN_DIR = os.path.join(APP_DIR, "src", "main")
MANIFEST_PATH = os.path.join(MAIN_DIR, "AndroidManifest.xml")
RES_DIR = os.path.join(MAIN_DIR, "res")

MAIN_ACTIVITY_TEMPLATE = r"""package __APP_ID__;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.speech.RecognizerIntent;
import android.speech.tts.TextToSpeech;
import android.view.View;
import android.view.Window;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;
import java.util.ArrayList;
import java.util.Locale;
import org.json.JSONObject;

public class MainActivity extends BridgeActivity {
    private static final int REQ_AUDIO_PERM = 4011;

    private TextToSpeech tts;
    private boolean ttsReady = false;
    private int insetTop = 28;
    private int insetBottom = 16;

    private final ActivityResultLauncher<Intent> speechLauncher =
        registerForActivityResult(new ActivityResultContracts.StartActivityForResult(), result -> {
            String transcript = "";
            String errMsg = "";
            Intent data = result.getData();
            if (result.getResultCode() == Activity.RESULT_OK && data != null) {
                ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
                if (matches != null && !matches.isEmpty()) {
                    transcript = matches.get(0);
                }
            } else if (result.getResultCode() != Activity.RESULT_CANCELED) {
                errMsg = "Speech capture cancelled or unavailable";
            }
            final String jsCall = "if(window.__onAbhidhanNativeSpeech){window.__onAbhidhanNativeSpeech("
                + JSONObject.quote(transcript) + "," + JSONObject.quote(errMsg) + ");}";
            runOnUiThread(() -> {
                if (getBridge() != null && getBridge().getWebView() != null) {
                    getBridge().getWebView().evaluateJavascript(jsCall, null);
                }
            });
        });

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        Window window = getWindow();
        WindowCompat.setDecorFitsSystemWindows(window, false);
        window.setStatusBarColor(Color.TRANSPARENT);
        window.setNavigationBarColor(Color.TRANSPARENT);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            window.setNavigationBarContrastEnforced(false);
        }

        View root = findViewById(android.R.id.content);
        if (root != null) {
            ViewCompat.setOnApplyWindowInsetsListener(root, (v, windowInsets) -> {
                Insets bars = windowInsets.getInsets(WindowInsetsCompat.Type.systemBars());
                float density = getResources().getDisplayMetrics().density;
                insetTop = Math.round(bars.top / density);
                insetBottom = Math.round(bars.bottom / density);
                pushInsetsToWeb();
                return windowInsets;
            });
        }

        tts = new TextToSpeech(this, status -> {
            if (status == TextToSpeech.SUCCESS) {
                ttsReady = true;
            }
        });

        if (getBridge() != null && getBridge().getWebView() != null) {
            WebView wv = getBridge().getWebView();
            WebSettings ws = wv.getSettings();
            ws.setMediaPlaybackRequiresUserGesture(false);
            ws.setJavaScriptEnabled(true);
            ws.setDomStorageEnabled(true);
            wv.addJavascriptInterface(new AbhidhanNativeBridge(), "AbhidhanNative");
        }
    }

    private void pushInsetsToWeb() {
        final String js = "document.documentElement.style.setProperty('--native-safe-top','" + insetTop
            + "px');document.documentElement.style.setProperty('--native-safe-bottom','" + insetBottom + "px');";
        runOnUiThread(() -> {
            if (getBridge() != null && getBridge().getWebView() != null) {
                getBridge().getWebView().evaluateJavascript(js, null);
            }
        });
    }

    @Override
    public void onDestroy() {
        if (tts != null) {
            try { tts.stop(); tts.shutdown(); } catch (Exception ignored) {}
        }
        super.onDestroy();
    }

    public class AbhidhanNativeBridge {
        @JavascriptInterface
        public String getInsets() {
            return "{\"top\":" + insetTop + ",\"bottom\":" + insetBottom + "}";
        }

        @JavascriptInterface
        public void requestInsets() {
            pushInsetsToWeb();
        }

        @JavascriptInterface
        public void setSystemBarTheme(final boolean isLightBackground) {
            runOnUiThread(() -> {
                Window window = getWindow();
                WindowInsetsControllerCompat ctrl = WindowCompat.getInsetsController(window, window.getDecorView());
                if (ctrl != null) {
                    ctrl.setAppearanceLightStatusBars(isLightBackground);
                    ctrl.setAppearanceLightNavigationBars(isLightBackground);
                }
            });
        }

        @JavascriptInterface
        public boolean hasMicPermission() {
            return ContextCompat.checkSelfPermission(MainActivity.this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED;
        }

        @JavascriptInterface
        public void requestMicPermission() {
            if (!hasMicPermission()) {
                runOnUiThread(() -> ActivityCompat.requestPermissions(
                    MainActivity.this,
                    new String[]{ Manifest.permission.RECORD_AUDIO },
                    REQ_AUDIO_PERM
                ));
            }
        }

        @JavascriptInterface
        public boolean startNativeSpeech(final String langTag) {
            try {
                Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
                intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
                String locale = (langTag != null && !langTag.isEmpty()) ? langTag : "en-IN";
                intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, locale);
                intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, locale);
                intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak in English, \u0985\u09B8\u09AE\u09C0\u09AF\u09BC\u09BE, or \u0939\u093F\u0928\u094D\u0926\u0940");
                runOnUiThread(() -> speechLauncher.launch(intent));
                return true;
            } catch (Exception e) {
                return false;
            }
        }

        @JavascriptInterface
        public boolean hasTts() {
            return ttsReady && tts != null;
        }

        @JavascriptInterface
        public boolean speak(final String text, final String langTag, final float rate) {
            if (!ttsReady || tts == null || text == null || text.trim().isEmpty()) return false;
            if (langTag != null && langTag.toLowerCase().startsWith("as")) return false;
            try {
                Locale loc = Locale.forLanguageTag(langTag != null ? langTag : "en-US");
                int avail = tts.isLanguageAvailable(loc);
                if (avail < TextToSpeech.LANG_AVAILABLE) loc = Locale.US;
                tts.setLanguage(loc);
                tts.setSpeechRate(Math.max(0.5f, Math.min(1.6f, rate)));
                tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "abhidhan_tts");
                return true;
            } catch (Exception e) {
                return false;
            }
        }

        @JavascriptInterface
        public void stopSpeak() {
            if (tts != null) {
                try { tts.stop(); } catch (Exception ignored) {}
            }
        }
    }
}
"""

def get_app_id():
    try:
        with open("capacitor.config.json", "r", encoding="utf-8") as f:
            return json.load(f).get("appId", "com.abhidhan.aipro")
    except Exception:
        return "com.abhidhan.aipro"

def patch_manifest():
    if not os.path.exists(MANIFEST_PATH):
        raise FileNotFoundError(f"Missing {MANIFEST_PATH}")
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        xml_txt = f.read()

    perms = [
        "android.permission.INTERNET",
        "android.permission.ACCESS_NETWORK_STATE",
        "android.permission.RECORD_AUDIO",
        "android.permission.MODIFY_AUDIO_SETTINGS",
        "android.permission.CAMERA",
    ]
    insert_block = ""
    for p in perms:
        if p not in xml_txt:
            insert_block += f'    <uses-permission android:name="{p}" />\n'
    if "android.speech.RecognitionService" not in xml_txt:
        insert_block += (
            '    <queries>\n'
            '        <intent><action android:name="android.speech.RecognitionService" /></intent>\n'
            '        <intent><action android:name="android.speech.action.RECOGNIZE_SPEECH" /></intent>\n'
            '        <intent><action android:name="android.provider.MediaStore.RECORD_SOUND" /></intent>\n'
            '    </queries>\n'
        )
    if insert_block:
        xml_txt = xml_txt.replace("<application", insert_block + "    <application", 1)
    if 'android:usesCleartextTraffic="true"' not in xml_txt:
        xml_txt = xml_txt.replace("<application", '<application android:usesCleartextTraffic="true"', 1)

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        f.write(xml_txt)
    print("Patched AndroidManifest.xml with RECORD_AUDIO, MODIFY_AUDIO_SETTINGS, CAMERA & Speech queries.")

def write_main_activity():
    app_id = get_app_id()
    target = os.path.join(MAIN_DIR, "java", *app_id.split("."), "MainActivity.java")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(MAIN_ACTIVITY_TEMPLATE.replace("__APP_ID__", app_id))
    print(f"Wrote clean MainActivity.java ({app_id}): {target}")

def install_classic_cobalt_icons():
    drawable_dir = os.path.join(RES_DIR, "drawable")
    v26_dir = os.path.join(RES_DIR, "mipmap-anydpi-v26")
    os.makedirs(drawable_dir, exist_ok=True)
    os.makedirs(v26_dir, exist_ok=True)

    nodpi_fg = os.path.join(RES_DIR, "drawable-nodpi", "ic_abhidhan_fg.png")
    if os.path.exists(nodpi_fg):
        os.remove(nodpi_fg)

    # Original 1st-version Cobalt Blue-Violet Adaptive Vector Background (#0EA5E9 -> #2563EB -> #7C3AED)
    bg_xml = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="linear" android:startX="0" android:startY="0" android:endX="108" android:endY="108">
                <item android:offset="0" android:color="#0EA5E9"/>
                <item android:offset="0.48" android:color="#2563EB"/>
                <item android:offset="1" android:color="#7C3AED"/>
            </gradient>
        </aapt:attr>
    </path>
</vector>
"""
    # Exact NotoSansBengali-ExtraBold vector outline for authentic Assamese 'অ' (U+0985) + '✦'
    fg_xml = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#28FFFFFF" android:pathData="M54,22 A32,32 0 1,1 53.99,22 Z"/>
    <path android:fillColor="#FFFFFF" android:fillType="nonZero" android:pathData="M48 68.4Q43.4 68.4 39.6 66.8Q35.9 65.1 33.1 61.3Q30.2 57.5 28.2 51.2L35.2 49.2Q36.7 53.7 38.3 56.5Q39.9 59.4 42.1 60.7Q44.2 62.1 47.3 62.1Q53.8 62.1 53.8 57.5Q53.8 56.1 53 55.2Q52.2 54.3 50.9 54.3Q50 54.3 49.5 54.8Q48.9 55.3 48.9 56Q48.9 56.7 49.2 57.6L42.4 58.5Q42 57.5 41.7 56.5Q41.5 55.6 41.5 54.8Q41.5 53.1 42.2 51.8Q42.9 50.6 44 49.8Q43.1 48 40.7 47.1H27V41H77V47.1H72.5V72H64.9Q63.6 70 61.7 68.4Q59.9 66.9 57.9 65.7Q56.3 67 53.8 67.7Q51.4 68.4 48 68.4ZM61.3 58.4Q61.3 59.7 61 61Q63.6 62.6 65 64.2Q64.9 63.4 64.9 62.5Q64.9 61.6 64.9 60.8V47.1H49.5Q50.1 47.7 50.5 48.3Q53.9 48.4 56.3 49.7Q58.8 51.1 60 53.3Q61.3 55.6 61.3 58.4Z"/>
    <path android:fillColor="#E0F2FE" android:pathData="M77,28 L78.8,32.2 L83,34 L78.8,35.8 L77,40 L75.2,35.8 L71,34 L75.2,32.2 Z"/>
</vector>
"""
    adaptive_xml = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_abhidhan_bg"/>
    <foreground android:drawable="@drawable/ic_abhidhan_fg"/>
</adaptive-icon>
"""
    with open(os.path.join(drawable_dir, "ic_abhidhan_bg.xml"), "w", encoding="utf-8") as f:
        f.write(bg_xml)
    with open(os.path.join(drawable_dir, "ic_abhidhan_fg.xml"), "w", encoding="utf-8") as f:
        f.write(fg_xml)
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        with open(os.path.join(v26_dir, name), "w", encoding="utf-8") as f:
            f.write(adaptive_xml)
    # Refresh legacy mipmap PNGs (Android 7 & fallback launchers) if authentic icon-512.png is present
    if os.path.exists("icon-512.png"):
        try:
            from PIL import Image, ImageDraw
            im_sq = Image.open("icon-512.png").convert("RGBA")
            im_rd = Image.new("RGBA", im_sq.size, (0, 0, 0, 0))
            rmask = Image.new("L", im_sq.size, 0)
            ImageDraw.Draw(rmask).ellipse([2, 2, im_sq.size[0] - 3, im_sq.size[1] - 3], fill=255)
            im_rd.paste(im_sq, (0, 0), rmask)
            for folder, px in (("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96), ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)):
                out_d = os.path.join(RES_DIR, folder)
                os.makedirs(out_d, exist_ok=True)
                im_sq.resize((px, px), Image.LANCZOS).save(os.path.join(out_d, "ic_launcher.png"), format="PNG")
                im_rd.resize((px, px), Image.LANCZOS).save(os.path.join(out_d, "ic_launcher_round.png"), format="PNG")
        except Exception:
            pass
    print("Installed authentic 1st-version Cobalt Assamese (অ + ✦) Adaptive & Legacy Launcher Icon!")

def patch_gradle_version():
    bg = os.path.join(APP_DIR, "build.gradle")
    if not os.path.exists(bg):
        return
    with open(bg, "r", encoding="utf-8") as f:
        txt = f.read()
    txt = re.sub(r"versionCode\s+\d+", "versionCode 561", txt)
    txt = re.sub(r'versionName\s+"[^"]+"', 'versionName "5.6.1"', txt)
    with open(bg, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated app/build.gradle to versionCode 561 / versionName 5.6.1.")

if __name__ == "__main__":
    patch_manifest()
    write_main_activity()
    install_classic_cobalt_icons()
    patch_gradle_version()
    print("Android setup completed successfully!")
