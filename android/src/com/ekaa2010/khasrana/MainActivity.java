package com.ekaa2010.khasrana;

import android.Manifest;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.Settings;
import android.view.View;
import android.view.WindowManager;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
    private WebView web;
    private PermissionRequest pendingAudioRequest;
    private static final int MIC_REQ = 42;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        web = new WebView(this);
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);

        // Bridge for Google sign-in: the page calls AndroidBridge.openGoogleLogin(url)
        // to open the Supabase authorize URL in the phone's real browser (Google
        // blocks OAuth inside WebViews). The browser returns via the
        // khasrana://auth-callback deep link handled below.
        web.addJavascriptInterface(new Object() {
            @JavascriptInterface
            public void openGoogleLogin(final String url) {
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        try {
                            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
                        } catch (Exception ignored) { }
                    }
                });
            }

            @JavascriptInterface
            public void downloadAndInstall(final String url) {
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        expectedSha256 = "";
                        startUpdateDownload(url);
                    }
                });
            }

            // v82 (audit SD-10): same update download, but the page also
            // passes the SHA-256 published in version.json; the downloaded
            // APK is hash-verified natively before it may be installed, so
            // a corrupted or swapped file can never reach the installer.
            @JavascriptInterface
            public void downloadAndInstallV2(final String url, final String sha256) {
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        expectedSha256 = sha256 == null ? "" : sha256.trim().toLowerCase();
                        startUpdateDownload(url);
                    }
                });
            }

            // Durable session storage: the page write-through saves its
            // account session here (SharedPreferences) so an app update —
            // whose reloads can drop the WebView session — never logs the
            // player out. The page restores from here on boot when its own
            // stored session is missing.
            @JavascriptInterface
            public void saveSession(String json) {
                try {
                    getSharedPreferences("khasrana_store", MODE_PRIVATE)
                            .edit().putString("session", json).apply();
                } catch (Exception ignored) { }
            }

            @JavascriptInterface
            public String getSession() {
                try {
                    return getSharedPreferences("khasrana_store", MODE_PRIVATE)
                            .getString("session", "");
                } catch (Exception ignored) {
                    return "";
                }
            }

            @JavascriptInterface
            public void clearSession() {
                try {
                    getSharedPreferences("khasrana_store", MODE_PRIVATE)
                            .edit().remove("session").apply();
                } catch (Exception ignored) { }
            }

            // Called by the update screen itself when the download hits 100% —
            // the reliable trigger for opening the installer (the download-
            // complete broadcast alone proved unreliable on some devices).
            @JavascriptInterface
            public void installUpdate() {
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        installDownloadedUpdate();
                    }
                });
            }

            // The real reason the last update attempt failed (Arabic, shown
            // by the update screen next to its generic error text). Empty
            // when there is nothing to report.
            @JavascriptInterface
            public String getUpdateError() {
                return updateError;
            }

            // Compact diagnostics for the update screen's error state, so
            // any future failure is self-diagnosing from one screenshot:
            // whether the bridge was ever called, the downloader state,
            // bytes moved, and the recorded reason.
            @JavascriptInterface
            public String getUpdateState() {
                return "calls=" + updateCallCount
                        + " state=" + fbState
                        + " bytes=" + fbDone + "/" + fbTotal
                        + " err=" + (updateError == null ? "" : updateError);
            }

            // Update-screen progress: 0-100 percent, -1 unknown/not started,
            // -2 install permission needed first, -3 download failed.
            // Since v50 the download is done ONLY by the app's own built-in
            // downloader — DownloadManager is no longer used at all (on the
            // user's phone it repeatedly sat at "not started" with no error:
            // it can queue for Wi-Fi / system policy outside our control).
            @JavascriptInterface
            public int getUpdateProgress() {
                if (updatePermissionNeeded) return -2;
                if (fbState == 1) {
                    // Stall watchdog: no bytes for 60s = a dead download,
                    // fail loudly with a reason instead of spinning forever.
                    if (fbLastByteAt > 0
                            && System.currentTimeMillis() - fbLastByteAt > 60000) {
                        updateError = "التحميل وقف — النت قطع أو ضعف";
                        fbState = 3;
                        return -3;
                    }
                    if (fbTotal > 0) return (int) Math.min(99, (fbDone * 100) / fbTotal);
                    return 0;
                }
                if (fbState == 2) return 100;
                if (fbState == 3) return -3;
                return -1;
            }
        }, "AndroidBridge");

        web.setWebViewClient(new WebViewClient());
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(PermissionRequest request) {
                boolean wantsAudio = false;
                for (String r : request.getResources()) {
                    if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) wantsAudio = true;
                }
                if (!wantsAudio) { request.deny(); return; }
                if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                    request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
                } else {
                    pendingAudioRequest = request;
                    requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, MIC_REQ);
                }
            }
        });
        web.setDownloadListener(new DownloadListener() {
            @Override
            public void onDownloadStart(String url, String userAgent, String contentDisposition, String mimeType, long contentLength) {
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
                } catch (Exception ignored) { }
            }
        });

        hideSystemBars();
        if (!handleAuthCallback(getIntent())) {
            web.loadUrl("file:///android_asset/www/index.html");
        }
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleAuthCallback(intent);
    }

    // khasrana://auth-callback#access_token=...&refresh_token=... — reload the
    // game page with the same fragment so the page's existing Google-return
    // handler (which parses location.hash) completes the sign-in. A cache-busting
    // query forces a FULL reload (same-URL fragment changes alone do not reload
    // a WebView page, which silently dropped the tokens in v29).
    private boolean handleAuthCallback(Intent intent) {
        if (intent == null || web == null) return false;
        Uri data = intent.getData();
        if (data == null || !"khasrana".equals(data.getScheme())) return false;
        String frag = data.getFragment();
        web.loadUrl("file:///android_asset/www/index.html?authcb=" + System.currentTimeMillis()
                + (frag != null ? "#" + frag : ""));
        return true;
    }

    // In-app update: download the new APK with the app's own built-in
    // downloader into the app's
    // own downloads folder, then open the system installer for it.
    private volatile boolean updatePermissionNeeded = false;
    private volatile String updateError = "";
    private volatile String updateUrl = "";
    private volatile int fbState = 0; // built-in downloader: 0 idle, 1 running, 2 done, 3 failed
    private volatile String expectedSha256 = ""; // v82: hash gate for the update APK (empty = legacy path, no check)
    private volatile long fbDone = 0;
    private volatile long fbTotal = -1;
    private volatile long fbLastByteAt = 0;
    private volatile int updateCallCount = 0;

    private void startUpdateDownload(String url) {
        updateCallCount++;
        updateUrl = url;
        updateError = "";
        fbState = 0;
        fbDone = 0;
        fbTotal = -1;
        fbLastByteAt = 0;
        try {
            if (Build.VERSION.SDK_INT >= 26 && !getPackageManager().canRequestPackageInstalls()) {
                // One-time Android requirement: allow installs from this app.
                updatePermissionNeeded = true;
                Intent s = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + getPackageName()));
                startActivity(s);
                return;
            }
        } catch (Exception ignored) { }
        updatePermissionNeeded = false;

        // v50: the built-in downloader is the ONLY download path.
        // DownloadManager was removed from the update flow entirely — on
        // the user's phone it repeatedly left updates at "not started"
        // forever with no error (it can silently queue for Wi-Fi or be
        // throttled by OEM battery policy, outside the app's control).
        // A plain HTTPS fetch has none of those policies.
        startFallback(url);
    }

    // The update downloader: a plain HTTPS fetch into the app's own
    // downloads folder, with its own progress counters (read by
    // getUpdateProgress) and a recorded Arabic reason for every failure.
    private void startFallback(final String url) {
        if (fbState == 1) return;
        fbState = 1;
        fbDone = 0;
        fbTotal = -1;
        fbLastByteAt = System.currentTimeMillis();
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    java.io.File dir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
                    if (dir == null) {
                        updateError = "مكان حفظ التحديث مش متاح على الموبايل";
                        fbState = 3;
                        return;
                    }
                    java.io.File target = new java.io.File(dir, "khasrana-update.apk");
                    if (target.exists()) target.delete();
                    java.net.HttpURLConnection conn =
                            (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
                    conn.setConnectTimeout(15000);
                    conn.setReadTimeout(30000);
                    conn.setInstanceFollowRedirects(true);
                    conn.setRequestProperty("User-Agent", "Khasrana-Updater");
                    int code = conn.getResponseCode();
                    if (code != 200) {
                        updateError = "سيرفر التحديث رد بخطأ " + code;
                        fbState = 3;
                        return;
                    }
                    fbTotal = conn.getContentLength();
                    java.io.InputStream in = conn.getInputStream();
                    java.io.FileOutputStream out = new java.io.FileOutputStream(target);
                    byte[] buf = new byte[16384];
                    int n;
                    while ((n = in.read(buf)) != -1) {
                        out.write(buf, 0, n);
                        fbDone += n;
                        fbLastByteAt = System.currentTimeMillis();
                    }
                    out.flush();
                    out.close();
                    in.close();
                    conn.disconnect();
                    if (target.length() < 100000) {
                        updateError = "الملف اللي نزل مش كامل";
                        fbState = 3;
                        return;
                    }
                    if (expectedSha256.length() > 0 && !expectedSha256.equals(sha256Of(target))) {
                        target.delete();
                        updateError = "بصمة الملف مش مطابقة للبصمة الرسمية — التحديث اترفض";
                        fbState = 3;
                        return;
                    }
                    updateError = "";
                    fbState = 2;
                } catch (Exception e) {
                    updateError = "التحميل قطع — اتأكد من النت وجرّب تاني";
                    fbState = 3;
                }
            }
        }).start();
    }

    // SHA-256 of a file as lowercase hex; "" on any error.
    private static String sha256Of(java.io.File f) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-256");
            java.io.FileInputStream in = new java.io.FileInputStream(f);
            byte[] buf = new byte[16384];
            int n;
            while ((n = in.read(buf)) != -1) md.update(buf, 0, n);
            in.close();
            byte[] d = md.digest();
            StringBuilder sb = new StringBuilder();
            for (byte b : d) sb.append(String.format("%02x", b));
            return sb.toString();
        } catch (Exception e) {
            return "";
        }
    }

    private void installDownloadedUpdate() {
        // The built-in downloader fetched the APK — install it through the
        // app's own provider URI.
        if (fbState != 2) return;
        // v82: re-verify the hash at install time too, in case the file
        // changed between the download finishing and the install tap.
        if (expectedSha256.length() > 0) {
            try {
                java.io.File dir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
                java.io.File target = dir == null ? null : new java.io.File(dir, "khasrana-update.apk");
                if (target == null || !expectedSha256.equals(sha256Of(target))) {
                    updateError = "بصمة الملف مش مطابقة للبصمة الرسمية — التحديث اترفض";
                    fbState = 3;
                    return;
                }
            } catch (Exception ignored) { }
        }
        try {
            Uri apkUri = Uri.parse("content://com.ekaa2010.khasrana.apkprovider/khasrana-update.apk");
            Intent install = new Intent(Intent.ACTION_VIEW);
            install.setDataAndType(apkUri, "application/vnd.android.package-archive");
            install.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            install.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(install);
        } catch (Exception ignored) { }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == MIC_REQ && pendingAudioRequest != null) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                pendingAudioRequest.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            } else {
                pendingAudioRequest.deny();
            }
            pendingAudioRequest = null;
        }
    }

    private void hideSystemBars() {
        View decor = getWindow().getDecorView();
        decor.setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                        | View.SYSTEM_UI_FLAG_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideSystemBars();
    }

    @Override
    protected void onResume() {
        super.onResume();
        // Returning from the system's unknown-sources settings: if the user
        // just granted the install permission, tell the page so the update
        // resumes by itself instead of waiting for a manual re-check.
        if (updatePermissionNeeded && web != null) {
            try {
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O
                        || getPackageManager().canRequestPackageInstalls()) {
                    updatePermissionNeeded = false;
                    web.evaluateJavascript(
                            "window.__khasranaPermGranted&&window.__khasranaPermGranted()", null);
                }
            } catch (Exception ignored) { }
        }
    }

    @Override
    public void onBackPressed() {
        // App-style back: let the page close its topmost screen/dialog first
        // (window.__khasranaBack returns true when it consumed the press);
        // only leave the app when nothing is open.
        if (web != null) {
            web.evaluateJavascript(
                    "window.__khasranaBack ? String(window.__khasranaBack()) : 'false'",
                    new android.webkit.ValueCallback<String>() {
                        @Override
                        public void onReceiveValue(String value) {
                            if (value == null || !value.contains("true")) {
                                MainActivity.super.onBackPressed();
                            }
                        }
                    });
        } else {
            super.onBackPressed();
        }
    }
}
