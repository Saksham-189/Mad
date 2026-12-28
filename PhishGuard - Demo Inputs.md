# PhishGuard classroom demo

## Start the app

From the project folder, start the local API in PowerShell and leave it running.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open the project in Android Studio, select the **app** configuration and an emulator, then click **Run**. If you need an account, register as **Demo Student** with `demo@example.test` and `demo123`. Use the same email and password to sign in afterward. Use these credentials only for the local classroom demo.

## Three-minute walkthrough

1. In **Analyze → Text → One message**, run **T1** and **T2** to compare a normal message with an urgent request for credentials. Open **View Detailed Insights** on the second result.
2. In **Analyze → URL**, run **U1** and **U3** to compare a standard example domain with a numeric HTTP address.
3. Open **History**, search for `192.0.2.10`, and tap the saved link report to reopen it.
4. If you have time, run **C2** to show how the app analyzes a conversation line by line.

Wait at least two seconds between submissions. If the app says **Too many requests**, wait a moment and try again.

## Text → One message

**T1 · Normal lab reminder**

```text
The lab starts at 10 tomorrow. Please bring your notebook.
```

**T2 · Urgent OTP and password request**

```text
URGENT: Your bank account will be suspended. Send your OTP and password immediately to verify your account.
```

**T3 · Delivery message with an embedded link**

```text
Your delivery is on hold. Pay the fee today at http://192.0.2.10/verify.
```

## Text → Conversation

Paste the whole block and keep one message per line. Tap the up-arrow to submit.

**C1 · Normal group-project conversation**

```text
Are we meeting in the library today?
Yes, at 3 PM.
I will bring the project notes.
```

**C2 · Conversation that escalates to a credential request**

```text
Hello, I am from bank support.
Your account will be blocked today.
Send your OTP and password immediately to verify your account.
```

## URL

Paste each sample into PhishGuard. The app checks the URL text and never opens the destination. A **Few warning signs** result means the URL text had few detectable signals.

| ID | Input | What to show |
| --- | --- | --- |
| U1 | `https://example.com/help` | Ordinary HTTPS example domain |
| U2 | `https://xn--bcher-kva.example/` | Warning about internationalized spelling |
| U3 | `http://192.0.2.10/verify` | Numeric IP, HTTP, and verification wording |
| U4 | `https://example.com@destination.invalid/verify` | The destination shown is `destination.invalid` |
| U5 | `not a link` | Input validation message |

## Results on the Android emulator

| Sample | Result |
| --- | --- |
| T1 | SAFE · 35% |
| T2 | MEDIUM RISK · 65% |
| T3 | HIGH RISK · 90%, plus a separate high-risk link report |
| C1 | SAFE · 35% |
| C2 | MEDIUM RISK · 56% |
| U1 | Few warning signs |
| U2 | Review before opening |
| U3 | High risk · destination `192.0.2.10` |
| U4 | High risk · destination `destination.invalid` |
| U5 | Rejected with “Enter a valid HTTP or HTTPS URL.” |

The API 36 emulator also passed native swipe scrolling and taps on **View Demo**, **Login**, the email field, the navigation menu, the **URL** tab, the analyze button, and **History**. I verified registration, sign-in, wrong-password rejection, logout, empty-input prevention, the detailed risk panel, History search and report reopening, report deletion, and Android Back. All six backend URL unit tests passed.

## Current demo limits

- The fresh checkout uses fallback text scoring because the trained model files are absent. The percentages are scores from the current app, so present them as indicators of risk.
- The File tab displays a placeholder. Use **Text** for pasted document excerpts.
- PDF and JSON export display a confirmation, but the emulator received no download. Forgot Password displayed a confirmation without sending a request to the API.
