#!/usr/bin/env python3
"""
setup-android.py — Configures Capacitor Android project for অভিধান AI Pro (v5.4.0+)
- Unlocks LIVE MICROPHONE inside Android WebView (RECORD_AUDIO + WebChromeClient.onPermissionRequest)
- Adds Native Android Google Speech Recognition bridge (AbhidhanNative.startNativeSpeech)
- Preserves Edge-to-Edge transparent system bars, Android TTS fallback, and Coral-Studio adaptive icon
"""
import os
import re
import glob
import xml.etree.ElementTree as ET

ANDROID_DIR = "android"
APP_DIR = os.path.join(ANDROID_DIR, "app")
MAIN_DIR = os.path.join(APP_DIR, "src", "main")
MANIFEST_PATH = os.path.join(MAIN_DIR, "AndroidManifest.xml")
RES_DIR = os.path.join(MAIN_DIR, "res")

MAIN_ACTIVITY_JAVA = r"""package com.abhidhan.aipro;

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
import android.webkit.PermissionRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import androidx.annotation.NonNull;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.BridgeWebChromeClient;
import java.util.ArrayList;
import java.util.Locale;
import org.json.JSONObject;

public class MainActivity extends BridgeActivity {
    private static final int REQ_AUDIO_PERM = 4011;
    private static final int REQ_NATIVE_SPEECH = 4012;

    private TextToSpeech tts;
    private boolean ttsReady = false;
    private int insetTop = 28;
    private int insetBottom = 16;
    private PermissionRequest pendingWebPermissionRequest = null;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Edge-to-edge transparent status & navigation bars
        Window window = getWindow();
        WindowCompat.setDecorFitsSystemWindows(window, false);
        window.setStatusBarColor(Color.TRANSPARENT);
        window.setNavigationBarColor(Color.TRANSPARENT);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            window.setNavigationBarContrastEnforced(false);
        }

        // Track real system bar insets in CSS dp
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

        // Initialize Android TTS (strictly for EN/HI fallback — Assamese uses neural engine)
        tts = new TextToSpeech(this, status -> {
            if (status == TextToSpeech.SUCCESS) {
                ttsReady = true;
            }
        });

        // Attach WebView live-mic permission handler & native JS bridge
        if (getBridge() != null && getBridge().getWebView() != null) {
            WebView wv = getBridge().getWebView();
            WebSettings ws = wv.getSettings();
            ws.setMediaPlaybackRequiresUserGesture(false);
            ws.setJavaScriptEnabled(true);
            ws.setDomStorageEnabled(true);

            wv.addJavascriptInterface(new AbhidhanNativeBridge(), "AbhidhanNative");

            // Extend Capacitor's BridgeWebChromeClient so file pickers + camera + LIVE MIC ALL work!
            wv.setWebChromeClient(new BridgeWebChromeClient(getBridge()) {
                @Override
                public void onPermissionRequest(final PermissionRequest request) {
                    runOnUiThread(() -> {
                        if (request == null) return;
                        String[] resources = request.getResources();
                        boolean needsAudio = false;
                        boolean needsCamera = false;
                        for (String r : resources) {
                            if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) needsAudio = true;
                            if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(r)) needsCamera = true;
                        }

                        ArrayList<String> missing = new ArrayList<>();
                        if (needsAudio && ContextCompat.checkSelfPermission(MainActivity.this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                            missing.add(Manifest.permission.RECORD_AUDIO);
                        }
                        if (needsCamera && ContextCompat.checkSelfPermission(MainActivity.this, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                            missing.add(Manifest.permission.CAMERA);
                        }

                        if (missing.isEmpty()) {
                            request.grant(resources);
                        } else {
                            if (pendingWebPermissionRequest != null) {
                                try { pendingWebPermissionRequest.deny(); } catch (Exception ignored) {}
                            }
                            pendingWebPermissionRequest = request;
                            ActivityCompat.requestPermissions(
                                MainActivity.this,
                                missing.toArray(new String[0]),
                                REQ_AUDIO_PERM
                            );
                        }
                    });
                }

                @Override
                public void onPermissionRequestCanceled(PermissionRequest request) {
                    if (pendingWebPermissionRequest == request) {
                        pendingWebPermissionRequest = null;
                    }
                    super.onPermissionRequestCanceled(request);
                }
            });
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_AUDIO_PERM && pendingWebPermissionRequest != null) {
            boolean allGranted = grantResults.length > 0;
            for (int r : grantResults) {
                if (r != PackageManager.PERMISSION_GRANTED) { allGranted = false; break; }
            }
            PermissionRequest req = pendingWebPermissionRequest;
            pendingWebPermissionRequest = null;
            runOnUiThread(() -> {
                try {
                    if (allGranted) req.grant(req.getResources());
                    else req.deny();
                } catch (Exception ignored) {}
            });
        }
    }

    @Override
    public void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == REQ_NATIVE_SPEECH) {
            String transcript = "";
            String errMsg = "";
            if (resultCode == Activity.RESULT_OK && data != null) {
                ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
                if (matches != null && !matches.isEmpty()) {
                    transcript = matches.get(0);
                }
            } else if (resultCode != Activity.RESULT_CANCELED) {
                errMsg = "Speech capture cancelled or unavailable";
            }
            final String jsCall = "if(window.__onAbhidhanNativeSpeech){window.__onAbhidhanNativeSpeech("
                + JSONObject.quote(transcript) + "," + JSONObject.quote(errMsg) + ");}";
            runOnUiThread(() -> {
                if (getBridge() != null && getBridge().getWebView() != null) {
                    getBridge().getWebView().evaluateJavascript(jsCall, null);
                }
            });
            return;
        }
        super.onActivityResult(requestCode, resultCode, data);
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
                runOnUiThread(() -> MainActivity.this.startActivityForResult(intent, REQ_NATIVE_SPEECH));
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
            // Never speak Bengali fallback for Assamese!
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
    target = os.path.join(MAIN_DIR, "java", "com", "abhidhan", "aipro", "MainActivity.java")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(MAIN_ACTIVITY_JAVA)
    print("Wrote upgraded MainActivity.java with WebView Live Mic & Native Speech Bridge:", target)

def write_adaptive_icon():
    drawable_dir = os.path.join(RES_DIR, "drawable")
    v26_dir = os.path.join(RES_DIR, "mipmap-anydpi-v26")
    os.makedirs(drawable_dir, exist_ok=True)
    os.makedirs(v26_dir, exist_ok=True)

    bg_xml = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="linear" android:startX="0" android:startY="0" android:endX="108" android:endY="108">
                <item android:offset="0" android:color="#FF3B6B"/>
                <item android:offset="0.55" android:color="#FF6B4A"/>
                <item android:offset="1" android:color="#FB923C"/>
            </gradient>
        </aapt:attr>
    </path>
</vector>
"""
    fg_xml = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#26FFFFFF" android:pathData="M54,22 A32,32 0 1,1 53.99,22 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M34,37h40v4.8h-40z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M43,45 C47,42 54,44 54,50 C54,55 49,57 46,57 C52,58 56,62 55,68 C54,74 47,77 40,75 C35,73 33,68 35,64 L39.5,65.5 C38.5,68 40,70.5 43,71 C46.5,71.5 49.5,69.5 50,66.5 C50.5,63 47.5,60.5 43.5,60.5 L42,60.5 L42,55.5 L43.5,55.5 C46.8,55.5 49,53.5 49,50.5 C49,47.8 46.8,46.8 44,48 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M61,40h5.5v34h-5.5z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M51,58h13v4.5h-13z"/>
    <path android:fillColor="#FFF59D" android:pathData="M78,26 L79.8,30.2 L84,32 L79.8,33.8 L78,38 L76.2,33.8 L72,32 L76.2,30.2 Z"/>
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
    print("Installed Coral-Studio adaptive launcher icon.")

def patch_gradle_version():
    bg = os.path.join(APP_DIR, "build.gradle")
    if not os.path.exists(bg):
        return
    with open(bg, "r", encoding="utf-8") as f:
        txt = f.read()
    txt = re.sub(r"versionCode\s+\d+", "versionCode 540", txt)
    txt = re.sub(r'versionName\s+"[^"]+"', 'versionName "5.4.0"', txt)
    with open(bg, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated app/build.gradle to versionCode 540 / versionName 5.4.0.")

if __name__ == "__main__":
    patch_manifest()
    write_main_activity()
    write_adaptive_icon()
    patch_gradle_version()
    print("Android setup completed successfully!")
