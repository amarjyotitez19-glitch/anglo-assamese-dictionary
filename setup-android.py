#!/usr/bin/env python3
"""
setup-android.py — Clean Capacitor 6 Native Android v6.6.1 Setup for Abhidhan AI Pro
- Authentic 1st-version Cobalt Blue-Violet Assamese (অ + ✦) Adaptive & Legacy Icon
- System-Wide Share-to-Lookup & Highlight-to-Define (ACTION_SEND + ACTION_PROCESS_TEXT)
- Resizable Cobalt Home Screen Widget (Bhaskarabda Panjika + Tithi + Holiday + WOTD)
- Daily Local Morning Panjika & Streak Notifications (AlarmManager + NotificationChannel)
- Native WebView Live Mic (RECORD_AUDIO) + ActivityResultLauncher Google Speech Bridge
"""
import base64
import json
import os
import re

ANDROID_DIR = "android"
APP_DIR = os.path.join(ANDROID_DIR, "app")
MAIN_DIR = os.path.join(APP_DIR, "src", "main")
MANIFEST_PATH = os.path.join(MAIN_DIR, "AndroidManifest.xml")
RES_DIR = os.path.join(MAIN_DIR, "res")

MAIN_ACTIVITY_TEMPLATE = r"""package __APP_ID__;

import android.Manifest;
import android.app.Activity;
import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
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
import java.util.Calendar;
import java.util.Locale;
import org.json.JSONObject;

public class MainActivity extends BridgeActivity {
    private static final int REQ_AUDIO_PERM = 4011;
    private static final int REQ_NOTIF_PERM = 4013;
    private static final int ALARM_REQ_CODE = 6021;

    private TextToSpeech tts;
    private boolean ttsReady = false;
    private int insetTop = 28;
    private int insetBottom = 16;
    private String pendingSharedText = "";
    private String pendingShortcutTarget = "";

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

        extractSharedIntent(getIntent(), false);
    }

    @Override
    public void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        extractSharedIntent(intent, true);
    }

    private void extractSharedIntent(Intent intent, boolean pushNow) {
        if (intent == null) return;
        String action = intent.getAction();

        // 1. Handle Long-Press Home-Screen App Icon Shortcuts (res/xml/shortcuts.xml)
        String scTarget = intent.getStringExtra("shortcut_target");
        if ((scTarget == null || scTarget.trim().isEmpty()) && action != null && action.startsWith("com.abhidhan.shortcut.")) {
            scTarget = action.substring("com.abhidhan.shortcut.".length());
        }
        if (scTarget != null && !scTarget.trim().isEmpty()) {
            pendingShortcutTarget = scTarget.trim();
            if (pushNow) {
                final String jsSc = "if(window.__onAbhidhanShortcut){window.__onAbhidhanShortcut("
                    + JSONObject.quote(pendingShortcutTarget) + ");}";
                pendingShortcutTarget = "";
                runOnUiThread(() -> {
                    if (getBridge() != null && getBridge().getWebView() != null) {
                        getBridge().getWebView().evaluateJavascript(jsSc, null);
                    }
                });
            }
            return;
        }

        // 2. Handle System-Wide Share-to-Lookup & Highlight-to-Define
        String text = null;
        if (Intent.ACTION_SEND.equals(action) && "text/plain".equals(intent.getType())) {
            text = intent.getStringExtra(Intent.EXTRA_TEXT);
        } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && Intent.ACTION_PROCESS_TEXT.equals(action)) {
            CharSequence cs = intent.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT);
            if (cs != null) text = cs.toString();
        }
        if (text != null && !text.trim().isEmpty()) {
            pendingSharedText = text.trim();
            if (pushNow) {
                final String js = "if(window.__onAbhidhanSharedText){window.__onAbhidhanSharedText("
                    + JSONObject.quote(pendingSharedText) + ");}";
                pendingSharedText = "";
                runOnUiThread(() -> {
                    if (getBridge() != null && getBridge().getWebView() != null) {
                        getBridge().getWebView().evaluateJavascript(js, null);
                    }
                });
            }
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
        public String consumePendingSharedText() {
            String out = pendingSharedText;
            pendingSharedText = "";
            return out != null ? out : "";
        }

        @JavascriptInterface
        public String consumePendingShortcut() {
            String out = pendingShortcutTarget;
            pendingShortcutTarget = "";
            return out != null ? out : "";
        }

        @JavascriptInterface
        public void updateWidgetData(final String jsonStr) {
            if (jsonStr == null || jsonStr.trim().isEmpty()) return;
            try {
                JSONObject obj = new JSONObject(jsonStr);
                SharedPreferences prefs = getSharedPreferences("abhidhan_widget", Context.MODE_PRIVATE);
                prefs.edit()
                    .putString("asDate", obj.optString("asDate", ""))
                    .putString("tithi", obj.optString("tithi", ""))
                    .putString("holiday", obj.optString("holiday", ""))
                    .putString("wotdEn", obj.optString("wotdEn", ""))
                    .putString("wotdAs", obj.optString("wotdAs", ""))
                    .apply();
                AbhidhanWidgetProvider.updateAllWidgets(MainActivity.this);
            } catch (Exception ignored) {}
        }

        @JavascriptInterface
        public void scheduleDailyAlert(final boolean enabled, final int hour, final int minute, final String title, final String body) {
            try {
                SharedPreferences prefs = getSharedPreferences("abhidhan_alerts", Context.MODE_PRIVATE);
                prefs.edit()
                    .putBoolean("enabled", enabled)
                    .putInt("hour", hour)
                    .putInt("minute", minute)
                    .putString("title", title != null ? title : "Abhidhan AI Pro")
                    .putString("body", body != null ? body : "")
                    .apply();

                if (enabled && Build.VERSION.SDK_INT >= 33) {
                    if (ContextCompat.checkSelfPermission(MainActivity.this, "android.permission.POST_NOTIFICATIONS") != PackageManager.PERMISSION_GRANTED) {
                        runOnUiThread(() -> ActivityCompat.requestPermissions(
                            MainActivity.this,
                            new String[]{ "android.permission.POST_NOTIFICATIONS" },
                            REQ_NOTIF_PERM
                        ));
                    }
                }

                AlarmManager am = (AlarmManager) getSystemService(Context.ALARM_SERVICE);
                Intent intent = new Intent(MainActivity.this, AbhidhanNotificationReceiver.class);
                intent.putExtra("title", title);
                intent.putExtra("body", body);
                int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M ? PendingIntent.FLAG_IMMUTABLE : 0);
                PendingIntent pi = PendingIntent.getBroadcast(MainActivity.this, ALARM_REQ_CODE, intent, flags);
                if (am == null) return;
                if (!enabled) {
                    am.cancel(pi);
                    return;
                }
                Calendar cal = Calendar.getInstance();
                cal.set(Calendar.HOUR_OF_DAY, Math.max(0, Math.min(23, hour)));
                cal.set(Calendar.MINUTE, Math.max(0, Math.min(59, minute)));
                cal.set(Calendar.SECOND, 0);
                if (cal.getTimeInMillis() <= System.currentTimeMillis()) {
                    cal.add(Calendar.DAY_OF_YEAR, 1);
                }
                am.setInexactRepeating(AlarmManager.RTC_WAKEUP, cal.getTimeInMillis(), AlarmManager.INTERVAL_DAY, pi);
            } catch (Exception ignored) {}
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

WIDGET_PROVIDER_TEMPLATE = r"""package __APP_ID__;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.widget.RemoteViews;

public class AbhidhanWidgetProvider extends AppWidgetProvider {
    @Override
    public void onUpdate(Context context, AppWidgetManager appWidgetManager, int[] appWidgetIds) {
        for (int appWidgetId : appWidgetIds) {
            updateWidget(context, appWidgetManager, appWidgetId);
        }
    }

    public static void updateAllWidgets(Context context) {
        try {
            AppWidgetManager mgr = AppWidgetManager.getInstance(context);
            int[] ids = mgr.getAppWidgetIds(new ComponentName(context, AbhidhanWidgetProvider.class));
            for (int id : ids) {
                updateWidget(context, mgr, id);
            }
        } catch (Exception ignored) {}
    }

    private static void updateWidget(Context context, AppWidgetManager mgr, int widgetId) {
        SharedPreferences prefs = context.getSharedPreferences("abhidhan_widget", Context.MODE_PRIVATE);
        String asDate = prefs.getString("asDate", "\u0985\u09B8\u09AE\u09C0\u09AF\u09BC\u09BE \u09AA\u099E\u09CD\u099C\u09BF\u0995\u09BE");
        String tithi = prefs.getString("tithi", "Open app to sync today's Tithi");
        String holiday = prefs.getString("holiday", "Assam Holidays & Panjika");
        String wotdEn = prefs.getString("wotdEn", "Resilience");
        String wotdAs = prefs.getString("wotdAs", "\u09B8\u09CD\u09A5\u09BF\u09A4\u09BF\u09B8\u09CD\u09A5\u09BE\u09AA\u0995\u09A4\u09BE");

        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.abhidhan_widget);
        views.setTextViewText(R.id.wAsDate, asDate);
        views.setTextViewText(R.id.wTithi, tithi);
        views.setTextViewText(R.id.wHoliday, holiday);
        views.setTextViewText(R.id.wWotd, wotdEn + " \u2022 " + wotdAs);

        Intent launch = new Intent(context, MainActivity.class);
        launch.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M ? PendingIntent.FLAG_IMMUTABLE : 0);
        PendingIntent pi = PendingIntent.getActivity(context, 0, launch, flags);
        views.setOnClickPendingIntent(R.id.widgetRoot, pi);

        mgr.updateAppWidget(widgetId, views);
    }
}
"""

NOTIFICATION_RECEIVER_TEMPLATE = r"""package __APP_ID__;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

public class AbhidhanNotificationReceiver extends BroadcastReceiver {
    private static final String CHANNEL_ID = "abhidhan_daily_panjika";

    @Override
    public void onReceive(Context context, Intent intent) {
        try {
            SharedPreferences prefs = context.getSharedPreferences("abhidhan_alerts", Context.MODE_PRIVATE);
            String title = intent != null && intent.getStringExtra("title") != null
                ? intent.getStringExtra("title")
                : prefs.getString("title", "Abhidhan AI Pro");
            String body = intent != null && intent.getStringExtra("body") != null
                ? intent.getStringExtra("body")
                : prefs.getString("body", "Check today's Assamese Panjika & daily fluency mission.");

            NotificationManager nm = (NotificationManager) context.getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm == null) return;

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                NotificationChannel ch = new NotificationChannel(CHANNEL_ID, "Daily Panjika & Streak", NotificationManager.IMPORTANCE_DEFAULT);
                ch.setDescription("Morning Assamese Panjika, Holiday & Fluency Streak alerts");
                nm.createNotificationChannel(ch);
            }

            Intent launch = new Intent(context, MainActivity.class);
            launch.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M ? PendingIntent.FLAG_IMMUTABLE : 0);
            PendingIntent pi = PendingIntent.getActivity(context, 6022, launch, flags);

            Notification.Builder nb = (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O)
                ? new Notification.Builder(context, CHANNEL_ID)
                : new Notification.Builder(context);

            Notification notif = nb
                .setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(title)
                .setContentText(body)
                .setStyle(new Notification.BigTextStyle().bigText(body))
                .setAutoCancel(true)
                .setContentIntent(pi)
                .build();

            nm.notify(6022, notif);
            AbhidhanWidgetProvider.updateAllWidgets(context);
        } catch (Exception ignored) {}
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
        "android.permission.POST_NOTIFICATIONS",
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

    # Add Share-to-Lookup (ACTION_SEND) & Highlight-to-Define (ACTION_PROCESS_TEXT) intent filters on MainActivity
    if "android.intent.action.PROCESS_TEXT" not in xml_txt:
        share_filters = """
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
            <intent-filter android:label="Lookup in Abhidhan AI">
                <action android:name="android.intent.action.PROCESS_TEXT" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
            <meta-data
                android:name="android.app.shortcuts"
                android:resource="@xml/shortcuts" />
        </activity>"""
        xml_txt = xml_txt.replace("</activity>", share_filters, 1)

    # Register Home Screen Widget Provider & Daily Notification Receiver
    if "AbhidhanWidgetProvider" not in xml_txt:
        receivers_xml = """
        <receiver
            android:name=".AbhidhanWidgetProvider"
            android:exported="true"
            android:label="Abhidhan Panjika &amp; Word">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/abhidhan_widget_info" />
        </receiver>
        <receiver
            android:name=".AbhidhanNotificationReceiver"
            android:exported="false" />
    </application>"""
        xml_txt = xml_txt.replace("</application>", receivers_xml, 1)

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        f.write(xml_txt)
    print("Patched AndroidManifest.xml with Share-to-Lookup, Widget, Notifications & Live Mic.")

def write_java_sources():
    app_id = get_app_id()
    pkg_dir = os.path.join(MAIN_DIR, "java", *app_id.split("."))
    os.makedirs(pkg_dir, exist_ok=True)
    for fname, tpl in (
        ("MainActivity.java", MAIN_ACTIVITY_TEMPLATE),
        ("AbhidhanWidgetProvider.java", WIDGET_PROVIDER_TEMPLATE),
        ("AbhidhanNotificationReceiver.java", NOTIFICATION_RECEIVER_TEMPLATE),
    ):
        with open(os.path.join(pkg_dir, fname), "w", encoding="utf-8") as f:
            f.write(tpl.replace("__APP_ID__", app_id))
    print(f"Wrote v6.6.1 Java sources into {pkg_dir}")

def write_widget_resources():
    layout_dir = os.path.join(RES_DIR, "layout")
    drawable_dir = os.path.join(RES_DIR, "drawable")
    xml_dir = os.path.join(RES_DIR, "xml")
    for d in (layout_dir, drawable_dir, xml_dir):
        os.makedirs(d, exist_ok=True)

    widget_bg = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient
        android:angle="135"
        android:startColor="#0EA5E9"
        android:centerColor="#2563EB"
        android:endColor="#7C3AED"
        android:type="linear" />
    <corners android:radius="22dp" />
</shape>
"""
    widget_layout = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widgetRoot"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/abhidhan_widget_bg"
    android:orientation="vertical"
    android:padding="14dp">

    <TextView
        android:id="@+id/wAsDate"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Abhidhan AI Pro"
        android:textColor="#FFFFFF"
        android:textSize="16sp"
        android:textStyle="bold"
        android:maxLines="1"
        android:ellipsize="end" />

    <TextView
        android:id="@+id/wTithi"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="2dp"
        android:textColor="#E0F2FE"
        android:textSize="12sp"
        android:maxLines="1"
        android:ellipsize="end" />

    <TextView
        android:id="@+id/wHoliday"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="6dp"
        android:textColor="#FEF08A"
        android:textSize="12sp"
        android:textStyle="bold"
        android:maxLines="1"
        android:ellipsize="end" />

    <TextView
        android:id="@+id/wWotd"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="6dp"
        android:textColor="#FFFFFF"
        android:textSize="12sp"
        android:maxLines="1"
        android:ellipsize="end" />
</LinearLayout>
"""
    widget_info = """<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="250dp"
    android:minHeight="110dp"
    android:targetCellWidth="4"
    android:targetCellHeight="2"
    android:updatePeriodMillis="7200000"
    android:initialLayout="@layout/abhidhan_widget"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen" />
"""
    with open(os.path.join(drawable_dir, "abhidhan_widget_bg.xml"), "w", encoding="utf-8") as f:
        f.write(widget_bg)
    with open(os.path.join(layout_dir, "abhidhan_widget.xml"), "w", encoding="utf-8") as f:
        f.write(widget_layout)
    with open(os.path.join(xml_dir, "abhidhan_widget_info.xml"), "w", encoding="utf-8") as f:
        f.write(widget_info)
    print("Installed Cobalt Home Screen Widget layout & provider metadata.")

def install_classic_cobalt_icons():
    drawable_dir = os.path.join(RES_DIR, "drawable")
    v26_dir = os.path.join(RES_DIR, "mipmap-anydpi-v26")
    os.makedirs(drawable_dir, exist_ok=True)
    os.makedirs(v26_dir, exist_ok=True)

    nodpi_fg = os.path.join(RES_DIR, "drawable-nodpi", "ic_abhidhan_fg.png")
    if os.path.exists(nodpi_fg):
        os.remove(nodpi_fg)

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

def write_app_shortcuts():
    app_id = get_app_id()
    xml_dir = os.path.join(RES_DIR, "xml")
    values_dir = os.path.join(RES_DIR, "values")
    drawable_dir = os.path.join(RES_DIR, "drawable")
    for d in (xml_dir, values_dir, drawable_dir):
        os.makedirs(d, exist_ok=True)

    # Strings required by Android shortcuts.xml (must use @string/ resources!)
    strings_xml = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="sc_voice_short">Voice Lookup</string>
    <string name="sc_voice_long">Voice &amp; Dictionary Lookup</string>
    <string name="sc_trans_short">Translate</string>
    <string name="sc_trans_long">Trilingual Translator</string>
    <string name="sc_panjika_short">অসমীয়া পঞ্জিকা</string>
    <string name="sc_panjika_long">Assamese Panjika &amp; Holidays</string>
    <string name="sc_news_short">Assam News</string>
    <string name="sc_news_long">The Assam Tribune &amp; Live News</string>
</resources>
"""
    with open(os.path.join(values_dir, "abhidhan_shortcuts.xml"), "w", encoding="utf-8") as f:
        f.write(strings_xml)

    # 4 crisp Cobalt circular vector icons for long-press launcher menu
    sc_icons = {
        "ic_sc_lookup.xml": """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#2563EB" android:pathData="M24,4 A20,20 0 1,1 23.99,4 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M24,13 C21.8,13 20,14.8 20,17 L20,24 C20,26.2 21.8,28 24,28 C26.2,28 28,26.2 28,24 L28,17 C28,14.8 26.2,13 24,13 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2.4" android:strokeLineCap="round" android:pathData="M16,23 C16,27.4 19.6,31 24,31 C28.4,31 32,27.4 32,23 M24,31 L24,35 M20,35 L28,35"/>
</vector>
""",
        "ic_sc_translate.xml": """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#0EA5E9" android:pathData="M24,4 A20,20 0 1,1 23.99,4 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2.6" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M14,19 L33,19 M28,14 L33,19 L28,24 M34,29 L15,29 M20,24 L15,29 L20,34"/>
</vector>
""",
        "ic_sc_panjika.xml": """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#7C3AED" android:pathData="M24,4 A20,20 0 1,1 23.99,4 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2.4" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M14,17 L34,17 L34,34 L14,34 Z M14,22 L34,22 M19,13 L19,18 M29,13 L29,18"/>
    <path android:fillColor="#FFFFFF" android:pathData="M20,27 A2.2,2.2 0 1,1 19.99,27 Z"/>
</vector>
""",
        "ic_sc_news.xml": """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#2563EB" android:pathData="M24,4 A20,20 0 1,1 23.99,4 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2.4" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M14,15 L34,15 L34,33 L14,33 Z M18,20 L30,20 M18,25 L26,25 M18,29 L28,29"/>
</vector>
"""
    }
    for fn, content in sc_icons.items():
        with open(os.path.join(drawable_dir, fn), "w", encoding="utf-8") as f:
            f.write(content)

    shortcuts_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<shortcuts xmlns:android="http://schemas.android.com/apk/res/android">
    <shortcut
        android:shortcutId="sc_voice_lookup"
        android:enabled="true"
        android:icon="@drawable/ic_sc_lookup"
        android:shortcutShortLabel="@string/sc_voice_short"
        android:shortcutLongLabel="@string/sc_voice_long">
        <intent
            android:action="com.abhidhan.shortcut.voice_lookup"
            android:targetPackage="{app_id}"
            android:targetClass="{app_id}.MainActivity">
            <extra android:name="shortcut_target" android:value="voice_lookup" />
        </intent>
    </shortcut>
    <shortcut
        android:shortcutId="sc_translate"
        android:enabled="true"
        android:icon="@drawable/ic_sc_translate"
        android:shortcutShortLabel="@string/sc_trans_short"
        android:shortcutLongLabel="@string/sc_trans_long">
        <intent
            android:action="com.abhidhan.shortcut.translate"
            android:targetPackage="{app_id}"
            android:targetClass="{app_id}.MainActivity">
            <extra android:name="shortcut_target" android:value="translate" />
        </intent>
    </shortcut>
    <shortcut
        android:shortcutId="sc_panjika"
        android:enabled="true"
        android:icon="@drawable/ic_sc_panjika"
        android:shortcutShortLabel="@string/sc_panjika_short"
        android:shortcutLongLabel="@string/sc_panjika_long">
        <intent
            android:action="com.abhidhan.shortcut.panjika"
            android:targetPackage="{app_id}"
            android:targetClass="{app_id}.MainActivity">
            <extra android:name="shortcut_target" android:value="panjika" />
        </intent>
    </shortcut>
    <shortcut
        android:shortcutId="sc_live_news"
        android:enabled="true"
        android:icon="@drawable/ic_sc_news"
        android:shortcutShortLabel="@string/sc_news_short"
        android:shortcutLongLabel="@string/sc_news_long">
        <intent
            android:action="com.abhidhan.shortcut.live_news"
            android:targetPackage="{app_id}"
            android:targetClass="{app_id}.MainActivity">
            <extra android:name="shortcut_target" android:value="live_news" />
        </intent>
    </shortcut>
</shortcuts>
"""
    with open(os.path.join(xml_dir, "shortcuts.xml"), "w", encoding="utf-8") as f:
        f.write(shortcuts_xml)
    print("Installed 4 Android Long-Press App Icon Shortcuts (res/xml/shortcuts.xml).")


# Permanent 27-year fixed Android signing keystore (valid until May 2054).
# Eliminates GitHub Actions random debug.keystore signature mismatch so Android
# ALWAYS allows in-place "Update" installs without ever uninstalling the app!
FIXED_KEYSTORE_B64 = """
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
""".strip()

def install_persistent_signing_keystore():
    env_b64 = (os.environ.get("KEYSTORE_BASE64") or "").strip()
    if env_b64:
        ks_data = base64.b64decode(env_b64)
        src_lbl = "GitHub Secret KEYSTORE_BASE64"
    elif os.path.exists("abhidhan-debug.keystore"):
        with open("abhidhan-debug.keystore", "rb") as f:
            ks_data = f.read()
        src_lbl = "repo abhidhan-debug.keystore"
    else:
        ks_data = base64.b64decode(FIXED_KEYSTORE_B64)
        src_lbl = "built-in permanent Abhidhan keystore (valid until 2054)"

    # 1. Write to ~/.android/debug.keystore (AGP default debug signing location)
    home_android = os.path.join(os.path.expanduser("~"), ".android")
    os.makedirs(home_android, exist_ok=True)
    home_ks = os.path.join(home_android, "debug.keystore")
    with open(home_ks, "wb") as f:
        f.write(ks_data)

    # 2. Write to android/app/abhidhan-debug.keystore & lock signingConfigs.debug in app/build.gradle
    app_ks = os.path.join(APP_DIR, "abhidhan-debug.keystore")
    os.makedirs(APP_DIR, exist_ok=True)
    with open(app_ks, "wb") as f:
        f.write(ks_data)

    bg = os.path.join(APP_DIR, "build.gradle")
    if os.path.exists(bg):
        with open(bg, "r", encoding="utf-8") as f:
            txt = f.read()
        if "abhidhan-debug.keystore" not in txt and "buildTypes {" in txt:
            signing_block = (
                "signingConfigs {\n"
                "        debug {\n"
                "            storeFile file(\"abhidhan-debug.keystore\")\n"
                "            storePassword \"android\"\n"
                "            keyAlias \"androiddebugkey\"\n"
                "            keyPassword \"android\"\n"
                "        }\n"
                "    }\n"
                "    buildTypes {"
            )
            txt = txt.replace("buildTypes {", signing_block, 1)
            bt_pos = txt.index("buildTypes {")
            if "debug {" not in txt[bt_pos:]:
                txt = txt.replace(
                    "buildTypes {",
                    "buildTypes {\n        debug {\n            signingConfig signingConfigs.debug\n        }",
                    1
                )
            with open(bg, "w", encoding="utf-8") as f:
                f.write(txt)
    print(f"Installed permanent signing keystore from {src_lbl} (in-place APK updates enabled!).")

def patch_gradle_version():
    bg = os.path.join(APP_DIR, "build.gradle")
    if not os.path.exists(bg):
        return
    with open(bg, "r", encoding="utf-8") as f:
        txt = f.read()
    txt = re.sub(r"versionCode\s+\d+", "versionCode 661", txt)
    txt = re.sub(r'versionName\s+"[^"]+"', 'versionName "6.6.1"', txt)
    with open(bg, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated app/build.gradle to versionCode 661 / versionName 6.6.1.")

if __name__ == "__main__":
    patch_manifest()
    write_java_sources()
    write_widget_resources()
    write_app_shortcuts()
    install_classic_cobalt_icons()
    install_persistent_signing_keystore()
    patch_gradle_version()
    print("Android v6.6.1 setup completed successfully!")
