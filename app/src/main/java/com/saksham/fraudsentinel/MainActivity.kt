package com.saksham.fraudsentinel

import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.WindowInsets
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.TextView
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.core.view.WindowCompat
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewStartUpConfig
import java.util.concurrent.Executors

class MainActivity : ComponentActivity() {
    private var webView: WebView? = null
    private var pendingWebState: Bundle? = null

    @androidx.annotation.OptIn(markerClass = [WebViewCompat.ExperimentalAsyncStartUp::class])
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        pendingWebState = savedInstanceState

        val container = FrameLayout(this).apply {
            setBackgroundColor(getColor(android.R.color.white))
            addView(
                TextView(context).apply { setText(R.string.loading_app) },
                FrameLayout.LayoutParams(-2, -2, Gravity.CENTER)
            )
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowCompat.setDecorFitsSystemWindows(window, false)
            container.setOnApplyWindowInsetsListener { view, insets ->
                val safeArea = insets.getInsets(
                    WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime()
                )
                view.setPadding(safeArea.left, safeArea.top, safeArea.right, safeArea.bottom)
                WindowInsets.CONSUMED
            }
        }
        setContentView(container)
        WindowCompat.getInsetsController(window, container).isAppearanceLightNavigationBars = true

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                val view = webView
                if (view != null && view.canGoBack()) view.goBack() else finish()
            }
        })

        val config = WebViewStartUpConfig.Builder(webStartupExecutor).build()
        WebViewCompat.startUpWebView(applicationContext, config) {
            if (!isDestroyed && !isFinishing) openWebApp(container)
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun openWebApp(container: FrameLayout) {
        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler(ASSET_PATH, WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG)
        val view = WebView(this).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            settings.mixedContentMode = if (BuildConfig.DEBUG) {
                WebSettings.MIXED_CONTENT_ALWAYS_ALLOW
            } else {
                WebSettings.MIXED_CONTENT_NEVER_ALLOW
            }
            webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(
                    view: WebView,
                    request: WebResourceRequest
                ): WebResourceResponse? = assetLoader.shouldInterceptRequest(request.url)

                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    val url = request.url
                    if (url.scheme == "https" &&
                        url.encodedAuthority == WebViewAssetLoader.DEFAULT_DOMAIN &&
                        url.path == START_PATH
                    ) {
                        return false
                    }
                    if (request.isForMainFrame && request.hasGesture() &&
                        (url.scheme == "https" || url.scheme == "http")
                    ) {
                        openInBrowser(url)
                    }
                    return true
                }
            }
        }

        webView = view
        container.removeAllViews()
        container.addView(view, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT
        ))
        if (pendingWebState?.let(view::restoreState) == null) {
            view.loadUrl("https://${WebViewAssetLoader.DEFAULT_DOMAIN}$START_PATH")
        }
        pendingWebState = null
    }

    private fun openInBrowser(url: Uri) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, url))
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(this, R.string.no_browser, Toast.LENGTH_SHORT).show()
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        webView?.saveState(outState) ?: pendingWebState?.let(outState::putAll)
    }

    override fun onDestroy() {
        webView?.let { view ->
            (view.parent as? FrameLayout)?.removeView(view)
            view.destroy()
        }
        webView = null
        super.onDestroy()
    }

    private companion object {
        const val ASSET_PATH = "/app/"
        const val START_PATH = ASSET_PATH + "index.html"
        val webStartupExecutor = Executors.newSingleThreadExecutor()
    }
}
