# Demo run-sheet: FYP-I evaluation, Monday 7 December 2026

The live demo runs the backend on Kaggle and the web interface on the laptop.

**What runs where:**
- **Kaggle:** gpt-oss:20b is the local tier, qwen3:1.7b is the router model, and Tesseract (a small OCR program on the CPU) reads images. The privacy detectors also run here.
- **Cloud:** the cheap and strong tiers, set by the superadmin in Settings → Models (provider, model, key and prices; each tier has its own key). The notebook does not set them.
- **Laptop:** the web interface only.

## Sunday: one full rehearsal run

1. **Kaggle secrets:** in Add-ons → Secrets, check that all four are attached to `smartroute_backend.ipynb`:
   - `GITHUB_TOKEN`
   - `SMARTROUTE_SECRET_KEY`
   - `SMARTROUTE_ENCRYPTION_KEY` (must be the same value every time)
   - `SMARTROUTE_ADMIN_PASSWORD`
2. **Start it:** Settings → Accelerator **GPU T4 ×2**, Internet **On**, then **Run All**. It takes about 25 minutes. Check:
   - **Cell 3** prints a `tesseract 5.x` version line.
   - **Cell 5** prints `OCR self-test ... passed` and `OCR on (Tesseract)`. If it prints `OCR stays OFF`, the rest still works; send the cell's output to Claude.
   - **Cell 7** prints `local tier: gpt-oss:20b` and `Active router: calibrated -> llm`.
   - **Cell 8** prints `Warm-up:` with `ok` for local; cheap and strong read `not set` until you set them. It sends "hi" to each tier through the gateway and deletes those chats afterwards.
3. **Connect the laptop:** cell 9 prints the tunnel URL. Give it to Claude, or put it in `frontend/.env.local` as `NEXT_PUBLIC_API_URL=<url>` and run `npm run dev` in `frontend/`.
4. **Set the cloud tiers:** sign in as `admin@smartroute.local`, open Settings → Models, and for cheap and for strong choose the provider (for example Google Gemini, Mistral or OpenRouter), the model ID, the API key and the prices per million tokens. Save.
   - **C_ref:** in Settings → Policy, set C_ref to $0.0075 × (strong price in + strong price out) / 24. For example, Gemini Flash at $0.75/$3.75 gives 0.0014 and Mistral Medium at $1.50/$7.50 gives 0.0028.
   - **Check them:** run Kaggle cell 12. Its `Warm-up:` lines should read `ok` for local, cheap and strong.
5. **Calibration:** in Settings → Models, press **Calibrate** on cheap, then on strong.
   - **Nothing starts by itself:** it runs only when you press the button, and **Stop** ends it early.
   - **How long:** about 10 minutes each, until the card shows **calibrated**.
   - **Avoid chatting meanwhile:** it uses the providers' free-plan quota.
6. **Save the calibrated state:**
   - Run cell 11 (it saves the database), then **Save Version** (Quick save).
   - Make a private Kaggle dataset from `smartroute_backup.db`, renamed to `smartroute.db`.
   - On Monday, attach that dataset: the tiers, keys, calibration and C_ref come back, and nothing is repeated.
7. **Rehearse the script below once,** end to end.

## Monday: 45 minutes before the slot

1. **Start Kaggle:** open the notebook, attach the `smartroute.db` dataset, and **Run All**.
2. **Point the laptop at it:** when cell 9 prints the new URL, update `frontend/.env.local` and restart `npm run dev`. The URL changes every session.
3. **Check the warm-up:** cell 8's `Warm-up:` lines read `ok` for local, cheap and strong (restored from the dataset). Then sign in as `admin@smartroute.local`. (For an hour, pinning a tier and typing exactly `hi` returns the cached warm-up reply; type something else.)
4. **Keep open:**
   - a browser tab on the chat;
   - a second tab on Settings → Models;
   - Kaggle cell 10 (status), in case anything needs checking.

## Demo script (about 8 minutes)

| # | Show | Type or click | Point out |
|---|---|---|---|
| 1 | **Tiers** | Settings → Models | Local, cheap and strong: one model each, set only by the superadmin. Each card is **calibrated**: Router v2 learned the new cloud models from about 60 scored questions, without retraining. |
| 2 | **Easy request** | `What is the capital of France?` | Details → Decision: the LLM router's one-line reason. Score table: Q, cost and speed per model. A cheap or local model wins. |
| 3 | **Hard request** | `Find all positive integers n such that n^2 + 12n - 2007 is a perfect square. Show every step.` | The router model raises Q for the stronger models. The status line reads Routing → Thinking → Writing. |
| 4 | **Router v2.1 vs LLM router** | Settings → Policy → Router: **Router v2 (IRT)**, then send the hard request again | The same score table, now from Router v2.1's learned difficulty × ability model (the evaluated router). Switch back to **LLM router** afterwards. |
| 5 | **Privacy** | `My CNIC is 42101-1234567-1, draft a cover letter for a bank job.` | Only the local model was eligible, so the router model was not even asked ("one eligible model"). Settings → Audit: entity types, SHA-256 hash and masked preview; the raw text is never stored. |
| 6 | **OCR** | "+" → upload a photo of a printed page (or a SPECIMEN card; never a real CNIC), then ask `What does this document say?` | The text was read on Kaggle by Tesseract (local, on the CPU) and EXIF/GPS was stripped. Detected personal data keeps it local. Use a clear, flat, well-lit photo: Tesseract is weaker on angled or handwritten text. |
| 7 | **Router API** | Settings → API → create an `sr-` key, then show the quick-start `curl` | The OpenAI-compatible `/v1/chat/completions` uses the same routing and privacy gate. |
| 8 | **Results** | `FYP Prototypes/SmartRoute_Jury_Demo.html#results` (or the slides) | Router v2.1: highest quality of any router (0.706), +0.041 reward over Router v1 (CI excludes 0). With a swapped-in model, 60 calibration questions recover most of a full retrain. |

## The LLM router in one paragraph (for the slides)

A small model on our own server, `qwen3:1.7b`, receives a structured prompt in four parts:
1. **the request:** task type, size, a difficulty estimate and the text;
2. **the available models:** only those the privacy gate allowed, each with Router v2's quality estimate, its cost and latency, and the cost and latency terms of the reward;
3. **the reward equation:** R = 0.5·Q + 0.3·c + 0.2·l, with the quality floor;
4. **the answer format:** JSON.

The answer is constrained by a JSON schema whose `model` field can only be one of the allowed names. The router model returns its Q for each model, one model and a one-sentence reason. Any failure (timeout, bad answer) falls back to Router v2.1. Because the router model reads the request, it must run on the server; the gateway refuses an outside endpoint. Code: `backend/app/core/routing/llm_router.py`.

## Say plainly if asked

- **The LLM router is new (5 December):** it is not part of the offline evaluation. The reported results are Router v1 vs Router v2.1. The LLM router can be evaluated the same way on Kaggle in FYP-II.
- **The evaluation used local stand-ins:** the cheap and strong tiers were local models with simulated cloud prices and latency. The cloud models in the demo have real latency; their costs are shown at the paid list prices entered in Settings → Models, although free plans bill nothing.
- **OCR is a scope change:** the proposal excluded OCR.
  - **Demo:** uses Tesseract, a light CPU engine.
  - **GPU server:** the design targets `baidu/Unlimited-OCR` on vLLM, which handles complex layouts and tables better; the backend supports both (`SMARTROUTE_OCR_BACKEND=tesseract|vllm`).
- **The quality labels came from judges:** two judges graded the free-form answers; human ratings are prepared (108 blinded answers) but not yet collected.

## If something goes wrong

| Problem | Do this |
|---|---|
| Cell 5 prints `OCR stays OFF` | Skip demo step 6. Everything else runs. |
| A cloud tier errors, or prints `HTTP 429` (free-plan limit) | The gateway retries another allowed tier on its own. Wait a minute before the next request. |
| The details say "router model unavailable" | Router v2.1 chose the model instead; keep going. Kaggle cell 10 shows whether Ollama is running. |
| PowerShell says `npm.ps1 cannot be loaded because running scripts is disabled` | Run `npm.cmd run dev` instead, or once: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`. Command Prompt (cmd) also works. |
| `npm run dev` starts on port 3001, not 3000 | Requests will fail (the backend allows only port 3000). Close the other window using port 3000 and start again. |
| The interface shows a network error | The tunnel URL changed, or the session stopped. Check Kaggle cell 10, then update `frontend/.env.local` and restart `npm run dev`. |
| A warm-up line for cheap or strong says `failed` or `refused` | Check that tier's provider, model ID and key in Settings → Models, save, and run cell 12 again. The local tier still works. |
| A fix was pushed during the session | Kaggle cell 13: set `UPDATE_NOW = True` and run it. It pulls the code and restarts the backend; the models stay loaded and the URL stays the same. |
| Kaggle will not start, or there is no time to recover | Present `FYP Prototypes/SmartRoute_Jury_Demo.html` instead: it runs offline and covers every step of this script (chapters 2–12). |
| Kaggle session ended (12-hour limit, or idle) | Run All again with the `smartroute.db` dataset attached (about 25 minutes). |
