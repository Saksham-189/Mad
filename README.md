# FraudSentinel

FraudSentinel analyzes suspicious text messages and conversations using a FastAPI backend. The Android app uses a Kotlin activity to run the bundled React interface.

## Run in Android Studio

1. Install Node.js 22.12+ (or Node.js 24) and make sure `node` and `npm` are on your PATH. Restart Android Studio if you updated PATH while it was open.
2. Open this repository root in Android Studio. Use Android Studio 2026.2.2 or later, a Gradle JDK of 17 or later, and install **Android SDK Platform 37** and **Android SDK Build-Tools 36.0.0** from SDK Manager.
3. Start the API on your computer. On Windows with Python installed, run these commands from the repository root and leave the server running.

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   .\.venv\Scripts\python.exe -m uvicorn api.main:app --app-dir backend --host 127.0.0.1 --port 8000
   ```

4. Select **Sync Project with Gradle Files**, choose the **app** run configuration and an Android emulator, then click **Run**. The first Android build installs the locked frontend dependencies and packages the web assets automatically. Register a test account, open **Analyze**, and submit a sample message.

The debug app uses `http://10.0.2.2:8000` by default. From the emulator, this address reaches port 8000 on the development computer. The app supports Android 8.0 and later and needs an up-to-date Android System WebView.

For a USB-connected phone, run `adb reverse tcp:8000 tcp:8000`, set `VITE_ANDROID_API_URL=http://127.0.0.1:8000` in `frontend/.env.android-debug.local`, and rebuild. For a release build, set `VITE_ANDROID_API_URL` to the deployed HTTPS API URL in `frontend/.env.android-release.local`. Sign the release using **Generate Signed App Bundle or APK** in Android Studio.

Build from the repository root on Windows with `.\gradlew.bat :app:assembleDebug`. The debug APK is generated at `app/build/outputs/apk/debug/app-debug.apk`.

The trained model files are excluded from the repository. A fresh checkout uses the backend’s existing fallback scores and behavioral rules until the trained artifacts are added.

## Check a suspicious link

In **Analyze → URL**, paste an HTTP or HTTPS link or type a domain. The report shows the destination hostname and any warning signs, such as a shortened link, an IP address, an internationalized spelling, or wording that asks you to sign in. Message and conversation scans also report links written with `http://`, `https://`, or `www.`.

The check analyzes the URL text without visiting the destination or consulting a reputation service. Few warning signs do not guarantee a link is safe. Standalone link reports save the hostname and findings to History.
