const mode = import.meta.env.MODE;
export const isAndroid = mode === "android-debug" || mode === "android-release";
export const apiBase = (isAndroid
  ? import.meta.env.VITE_ANDROID_API_URL?.trim() ||
    (mode === "android-debug" ? "http://10.0.2.2:8000" : "")
  : import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL || "/api"
).replace(/\/+$/, "");

export const apiUnavailable = isAndroid
  ? "FraudSentinel could not reach its API. Check that the server is running and the app has the correct API URL."
  : "Server not reachable. Start the API (uvicorn) or check the URL.";
