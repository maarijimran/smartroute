# Set up SmartRoute on a new machine (laptop frontend + Kaggle backend)

The team's demo setup: the **backend runs on Kaggle** (GPU T4 ×2) behind a Cloudflare tunnel, the
**web interface runs on the laptop**, and the **cheap and strong cloud tiers are set in the web
interface** (they are saved in the Kaggle database, not in git).

```
 Laptop (this machine)                     Kaggle notebook (GPU T4 ×2)                 Cloud
 ─────────────────────                     ───────────────────────────                 ─────
 frontend  (Next.js, port 3000)  ──HTTPS──► Cloudflare tunnel ──► backend (FastAPI)  ──► cheap / strong tiers
 frontend/.env.local holds the tunnel URL                         Ollama: gpt-oss:20b (local tier)
                                                                  Ollama: qwen3:1.7b (LLM router)
                                                                  Presidio + GLiNER, embeddings, Tesseract OCR
                                                                  SQLite: /kaggle/working/smartroute.db
```

## Claude Code: the user gave you a backend URL? Do Part A now

The usual case: the user pulled this repo on the **presentation laptop**, Kaggle is already running,
and they paste the URL from Kaggle cell 9 (`https://<words>.trycloudflare.com`). Do every step of
Part A yourself, without asking, and report at the end. Ask only if a step fails in a way the table at
the end of Part A does not cover. Do not change any code, do not commit, do not install Python or
models: this machine only needs the web interface.

### Part A: presentation laptop, from backend URL to a working app (about 5 minutes)

**A1. Clean the URL.** Keep only `https://<words>.trycloudflare.com`: strip spaces, quotes, a trailing
`/`, and any path such as `/health`. Call it `URL` below.

**A2. Check the backend before touching the laptop.**
```bash
curl -s -m 20 <URL>/health
```
Expect `{"status":"ok","version":"0.1.0","env":"development"}`. If not: the Kaggle session stopped or
the URL is old. Tell the user to run Kaggle cell 10 (status) or Run All again and send the new URL; stop.

**A3. Tools.** Run `git --version`, `node --version`, `npm.cmd --version` (Windows) or `npm --version`.
- Node missing or older than 20 (Windows): `winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements`,
  then open a new terminal (or use the full path `C:\Program Files\nodejs\npm.cmd`).
- On Windows PowerShell always call **`npm.cmd`** (plain `npm` is blocked by the script execution policy).

**A4. Latest code.** In the repo root: `git pull --ff-only` (expect the latest `main`).

**A5. Install the frontend.**
```bash
cd frontend
npm.cmd ci          # macOS/Linux: npm ci ; takes 1–3 minutes
```

**A6. Point the frontend at the backend.** Write `frontend/.env.local` with exactly one line (overwrite
the file if it exists; it is git-ignored):
```
NEXT_PUBLIC_API_URL=<URL>
```

**A7. Free port 3000.** The backend accepts requests only from `http://localhost:3000` and
`http://127.0.0.1:3000`.
- Windows: `netstat -ano | findstr :3000`. If a process is LISTENING, it is usually an old
  `next dev`: stop it (`taskkill /PID <pid> /F`) after checking it is `node.exe` (`tasklist /FI "PID eq <pid>"`).
- If it is not Node, tell the user what holds the port and ask before stopping it.

**A8. Start the frontend** in the background (keep it running; do not wait for it to exit):
```bash
npm.cmd run dev     # from frontend/ ; expect "Local: http://localhost:3000" and "Ready"
```
If the output says port 3001 or another port, stop it and go back to A7.

**A9. Warm the pages** so the first click in front of the jury is not slow (development mode compiles
each page on its first visit):
```bash
curl -s -o NUL -w "%{http_code}\n" http://localhost:3000/          # macOS/Linux: -o /dev/null
curl -s -o NUL -w "%{http_code}\n" http://localhost:3000/login
curl -s -o NUL -w "%{http_code}\n" http://localhost:3000/chat
```
Expect 200 (or 307/308 redirects) each, no 500.

**A10. Open it.** Windows: `start http://localhost:3000` (macOS: `open`, Linux: `xdg-open`).

**A11. Report to the user** in a few lines:
- the URL in use and the `/health` result;
- "Sign in as **admin@smartroute.local** with the `SMARTROUTE_ADMIN_PASSWORD` from Kaggle Secrets";
- then check in Settings → Models that local, cheap and strong are **On**; if cheap or strong say
  "Not set", the Kaggle database was not restored: do Part C, section 6 (set the tiers) with the user;
- if the Kaggle URL changes later (new session): repeat A2, A6, then restart `npm.cmd run dev` (A7–A9).

| Problem in Part A | Fix |
|---|---|
| `/health` fails or times out | Kaggle stopped or the URL is old: ask for the new cell 9 URL |
| `npm.ps1 cannot be loaded` | use `npm.cmd`, or `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `npm ci` fails on the network | retry once; check the internet connection |
| The app shows "Network error" | wrong URL in `.env.local`, the dev server was not restarted after editing it, or it runs on a port other than 3000 |
| Sign-in fails | email `admin@smartroute.local`; password from Kaggle Secrets → `SMARTROUTE_ADMIN_PASSWORD`. A restored database keeps the password the admin had when that database was saved |

## Part B and C: the full setup (Kaggle and the web-interface settings)

Use this when Kaggle is not running yet, when the database is new, or to run the tests.
Steps 1–8 below.

## Rules for this machine

- **Code only on the laptop:** no model downloads, no datasets, no model runs. Tests use mock models and SQLite.
- **Never commit secrets:** `.env`, `frontend/.env.local` and API keys stay local (they are in `.gitignore`). Cloud keys are entered only in Settings → Models.
- **`Reports/`** (the Word/PDF reports) is kept out of git unless the team asks.
- Everything else about the project is in [CLAUDE.md](CLAUDE.md) and [PROGRESS.md](PROGRESS.md); the demo day checklist is [docs/demo_runbook.md](docs/demo_runbook.md).

## 1. Tools (check, install only what is missing)

| Tool | Check | Used on the laptop | Notes |
|---|---|---|---|
| Git | `git --version` | yes | |
| Node.js 20 or newer + npm | `node --version`, `npm --version` | yes | the dev laptop has Node 26 and npm 11 |
| Python 3.12 or 3.13 | `python --version` | optional (backend tests) | the dev laptop has 3.13 |

**Windows PowerShell blocks `npm` by default** ("npm.ps1 cannot be loaded because running scripts is
disabled"). Either run `npm.cmd` instead of `npm` everywhere, or allow local scripts once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## 2. Get the code

The repository is private: the user's GitHub account needs access to `maarijimran/smartroute`.

```bash
git clone https://github.com/maarijimran/smartroute.git FYP-2
cd FYP-2
git log --oneline -1        # Expect: the latest commit on main
```

Already cloned? `git pull --ff-only` on `main`.

## 3. Frontend (the web interface)

```bash
cd frontend
npm ci                       # PowerShell without the policy change: npm.cmd ci
npm run typecheck            # Expect: no errors
```

Create `frontend/.env.local` (one line, no quotes, no trailing slash). Until Kaggle is running, use a
placeholder; step 5 gives the real URL:

```
NEXT_PUBLIC_API_URL=https://<tunnel-url-from-kaggle-cell-9>.trycloudflare.com
```

Start it **after** the URL is in the file (Next.js reads it only at start-up):

```bash
npm run dev                  # Expect: "Local: http://localhost:3000"
```

- It must be **port 3000**: the backend accepts requests only from `http://localhost:3000` and
  `http://127.0.0.1:3000`. If it says 3001, another program holds port 3000: close it and start again.
- Every time the tunnel URL changes: edit `.env.local`, then stop (`Ctrl + C`) and restart `npm run dev`.

## 4. Backend on the laptop (optional: tests only)

Only to run the test suite; the demo backend runs on Kaggle.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate                       # macOS/Linux: . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env                       # macOS/Linux: cp .env.example .env
python -m pytest -q                          # Expect: 261 passed
```

Do **not** install `requirements-ml.txt` on the laptop (it pulls large models). `.env` stays as in
`.env.example`: SQLite, mock models, regex detectors only, OCR mock.

## 5. Kaggle: start the backend (the user does this in the browser)

Notebook: [kaggle/smartroute_backend.ipynb](kaggle/smartroute_backend.ipynb). On kaggle.com: Create →
New Notebook → File → Import Notebook → upload this file (or open the team's existing copy and
replace its contents with this file's). It clones the repo itself, so later code changes arrive with
**Run All** (or cell 13 during a session).

1. **Settings:** Accelerator **GPU T4 ×2**; Internet **On** (needs a phone-verified Kaggle account).
2. **Secrets** (Add-ons → Secrets), all four attached to the notebook:

   | Secret | Value |
   |---|---|
   | `GITHUB_TOKEN` | fine-grained token with read access to `maarijimran/smartroute` |
   | `SMARTROUTE_SECRET_KEY` | any random string, 32+ characters |
   | `SMARTROUTE_ENCRYPTION_KEY` | a Fernet key; **keep the same value forever**, or saved cloud keys cannot be decrypted (cell 1 prints a new one if missing) |
   | `SMARTROUTE_ADMIN_PASSWORD` | the superadmin password |

3. **Saved state (recommended):** attach the team's private Kaggle dataset that holds `smartroute.db`
   (made from `smartroute_backup.db`, cell 11). It restores the users, the cheap and strong tiers with
   their keys, their calibration, C_ref and the policy settings. Without it the database is new and
   step 6 must be done again.
4. **Run All** (in the editor, not "Save Version"). About 25 minutes on a fresh session.

   | Cell | Expect |
   |---|---|
   | 3 | `tesseract 5.x` |
   | 5 | `OCR self-test ... passed`, `OCR on (Tesseract)`; `ollama ps` shows gpt-oss:20b and qwen3:1.7b at 100% GPU |
   | 6 | `restored ...` (with the dataset) or `using ... (new)` |
   | 7 | `local tier: gpt-oss:20b`, `Active router: calibrated -> llm` |
   | 8 | `Warm-up:` with `ok` for local (cheap and strong `ok` if restored, `not set` if new) |
   | 9 | `Backend URL: https://<words>.trycloudflare.com` |

5. **Connect the laptop:** put the cell 9 URL in `frontend/.env.local` (step 3) and restart `npm run dev`.
   Check `<URL>/health` in a browser: `{"status":"ok",...}`.

## 6. Configure in the web interface (only for a new database)

Open http://localhost:3000 and sign in as **`admin@smartroute.local`** with `SMARTROUTE_ADMIN_PASSWORD`.

**Settings → Models**, for **cheap** and for **strong** (each tier has its own key):

| Field | What to enter |
|---|---|
| Provider | e.g. OpenRouter, Google Gemini, Mistral, OpenAI, Anthropic |
| Model | the provider's model ID (OpenRouter: openrouter.ai/models → model page → copy the `vendor/model` ID) |
| Key | the full API key, pasted (check the field afterwards shows `••••` + the key's last 4 characters) |
| Context | the model's context length from its page |
| Max output | 8192 |
| Input / Output $/1M | list price **per million tokens**; for free models enter realistic prices, e.g. cheap 0.10 / 0.40 and strong 1.50 / 7.50, so cost visibly affects routing |

What the team used on 6 December: both tiers on **OpenRouter** with NVIDIA Nemotron free models
(`nvidia/nemotron-3-ultra-550b-a55b:free` is the larger one and belongs on **strong**). Free models
allow about 50 requests a day without credit and think before answering (slow); paid models with a
few dollars of credit are faster.

**Settings → Policy:**

| Setting | Value | Why |
|---|---|---|
| Router | **Router v2 (IRT)** (Router v2.1, the evaluated router) or **LLM router** (the notebook's default) | Router v2 (IRT) is predictable for a live demo |
| Answer limit (tokens) | **8192** | thinking models use part of the limit for hidden reasoning |
| C_ref (USD) | **0.0075** | at lower values a typical strong request costs more than C_ref and strong is never picked |
| L_ref (s) | 10 | |

Then:
1. Kaggle **cell 12**: `Warm-up:` must read `ok` for local, cheap and strong.
2. Settings → Models → **Calibrate** on cheap, then strong (about 60 questions each; **Stop** ends it).
   Fewer than about 60 questions leaves the card uncertain (wide ±).
3. Kaggle **cell 11** saves the database → make (or update) the private dataset from
   `smartroute_backup.db`, renamed to `smartroute.db`, for the next session.

## 7. Check that everything works

- [ ] `npm run dev` on port 3000; `<URL>/health` returns `ok`
- [ ] Sign-in works; Settings → Models shows local, cheap and strong as **On**, with cards **Calibrated** or **Trained**
- [ ] A short chat ("What is 2+2?") is answered; the details panel shows Decision, Scores, Usage
- [ ] A hard request (a multi-step maths word problem) shows the strong tier with a higher Quality
- [ ] Kaggle cell 10 shows backend, ollama and tunnel `running`

## 8. Common problems

| Problem | Fix |
|---|---|
| `npm.ps1 cannot be loaded` | `npm.cmd run dev`, or the execution policy command in step 1 |
| Network error in the interface | the tunnel URL changed (new Kaggle session) or the app runs on port 3001: update `.env.local`, restart `npm run dev` on 3000 |
| A tier says `HTTP 401 Missing Authentication header` (OpenRouter) | the saved key is not an `sk-or-...` key (the browser can autofill a password): clear the Key field, paste the real key, Save, run cell 12 |
| Answers stop at 4,096 tokens or are "truncated" | raise **Answer limit** in Settings → Policy (the tier's Max output alone is not enough) |
| All Cost scores read 0.300 | prices are near zero (per-token values, or free models at $0): enter prices per million tokens |
| Code was pushed during a Kaggle session | cell 13: set `UPDATE_NOW = True` and run it (models and URL stay) |
| Kaggle session ended (12-hour limit or idle) | Run All again with the `smartroute.db` dataset attached, then update `.env.local` with the new URL |

More in [docs/demo_runbook.md](docs/demo_runbook.md).
