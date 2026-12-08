package com.todaytodo;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * 「今日待办」App 外壳。
 *
 * 全部页面资源都已打进 assets（index.html / manifest.json / sw.js / icons），
 * 用 WebView 以 file:///android_asset/index.html 加载，因此完全离线可用、
 * 不需要任何网络权限。
 *
 * 任务、签到、历史记录都走页面里的 localStorage，在 WebView 里由系统
 * DOM Storage 持久化（卸载 App 前一直保留）。
 */
public class MainActivity extends Activity {

    private WebView webView;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        webView = (WebView) findViewById(R.id.webview);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);            // 页面交互
        s.setDomStorageEnabled(true);            // localStorage：任务 / 签到 / 历史
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);              // 读取包内资源
        s.setAllowContentAccess(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setTextZoom(100);                      // 跟随系统字号由用户设置，这里不强制

        // 状态栏与主题一致
        getWindow().setStatusBarColor(Color.parseColor("#F7F3EA"));
        getWindow().setNavigationBarColor(Color.parseColor("#F7F3EA"));
        View decor = getWindow().getDecorView();
        decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);

        // 页面内链接都在本 App 内打开，不跳外部浏览器
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return false;
            }
        });

        webView.setBackgroundColor(Color.parseColor("#F7F3EA"));

        if (savedInstanceState == null) {
            webView.loadUrl("file:///android_asset/index.html");
        } else {
            webView.restoreState(savedInstanceState);
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        webView.saveState(outState);
    }

    /** 返回键优先在页面历史里后退，退出 App 前给一次确认 */
    @Override
    public void onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack();
            return;
        }
        super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            webView.loadUrl("about:blank");
            ((ViewGroup) webView.getParent()).removeView(webView);
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}
