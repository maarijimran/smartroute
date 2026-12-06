# SmartRoute: context for Claude Code

Read this first. It summarises the work on the development laptop (9–17 November 2026), the first server session (26 November), and Router v2 trained on Kaggle (28–30 November), so work can continue on any machine without the original chats.
- **New machine or presentation laptop?** Follow [SETUP_NEW_MACHINE.md](SETUP_NEW_MACHINE.md). **If the user gives you a Kaggle backend URL (`https://...trycloudflare.com`), do its Part A at once, without asking:** check `/health`, install the frontend, write `frontend/.env.local`, start it on port 3000 and open it.
- [PROGRESS.md](PROGRESS.md): what was built, run, verified and still open.
- [SETUP.md](SETUP.md): server steps, download links and the experiment commands.
- [docs/SmartRoute_Project_Record.md](docs/SmartRoute_Project_Record.md): every approach and result in one place.

## The project

- **What:** SmartRoute, a final-year project (FAST NUCES Karachi, FYP-I). It is a gateway that routes each request to a local model, a cheap cloud model or a strong cloud model, using a learned router. Privacy is a hard rule: confidential content does not leave the server unless the superadmin allows it for that user and the user consents for that message.
- **Team:** Aman Malik (23K-0871), Muhammad Maarij (23K-0527), Syed Tuaha Ahmed (23K-0713). Supervisor: Dr. Farrukh Salim Sheikh.
- **FYP-I evaluation:** Monday 7 December 2026.
- **Source documents** (repo root):
  - `FYP Proposal.pdf`
  - `SmartRoute_LLM_Routing_Research_Guide.pdf`, which the build follows

## Where we are now

- **Three machines:**
  - **Laptop:** code only. No model downloads, no datasets, no model runs; tests run with mock models and SQLite. Evaluating already-collected answers on the CPU is allowed (the user approved it on 29 November).
  - **GPU server:** Windows 11, RTX 4000 Ada (20 GB), 32 GB RAM. No Docker, WSL or PostgreSQL: the backend runs from `backend/.venv` with SQLite. Large files live on D: (`OLLAMA_MODELS=D:\SmartRoute\ollama-models`, `HF_HOME=D:\SmartRoute\hf-cache`).
  - **Kaggle (2 × T4):** Router v2 training runs, and the backend for demos with the laptop frontend (`kaggle/smartroute_backend.ipynb`, Cloudflare tunnel).
- **First server run (26 November), Router v1 baseline:**
  - **Tiers:** three local Ollama models stand in for the tiers, because there are no cloud keys yet: `gpt-oss:20b` (local), `qwen3.5:9b` (cheap) and `qwen3.6:27b` (strong). The cheap and strong prices and latencies are **simulated**, and the report must say so.
  - **Workload and calibration:** 588 QASPER requests. A 20-request pilot set C_ref = $0.0075 and L_ref = 10 s.
  - **Grading and training:** 1,764 answers graded by a local correctness judge (`gemma4:26b`); the frozen router (Router v1) trained; the privacy suite run with Presidio and GLiNER.
  - Results in `results/2026-11-26_baseline_per_tier_ridge/`.
- **Router v2 on Kaggle (28–30 November):**
  - **Router v2.0 (29 Nov):** 3,392 answers from 4 models (gpt-oss:20b, qwen3.5:9b, phi4:14b, llama3.2:3b) over QASPER plus a general set; two judges.
  - **Router v2.1 (30 Nov, active):** adds a hard set of 600 items graded without judges: QuALITY and FinQA documents, MATH-500, MMLU-Pro, and HumanEval/MBPP graded by unit tests in a sandbox. 5,792 graded answers in all.
  - Results in `results/2026-11-29_router_v2/` and `results/2026-11-30_router_v2_hard/`.
  - **Headline:** v2.1 has the highest quality of any router and beats Router v1's server weights (reward +0.041, CI excludes 0); after a model swap, 60 calibration questions recover most of a full retrain.
- **Ran for real so far:** Ollama, Presidio, GLiNER, the embedding features, QASPER and ten more datasets, two judges, the code sandbox, Router v1 and v2 training and evaluation, and the full stack on Kaggle with the laptop frontend.
- **Not run yet:** any cloud API, Docker, PostgreSQL, the OCR model and the human ratings. vLLM needs Linux, so OCR is `off` on the Windows server.
- **Added 5 December for the demo (written and unit-tested; first real run on Kaggle pending):**
  - Gemini free-tier cheap/strong tiers;
  - the **LLM router** (`routing_policy="llm"`);
  - OCR on Kaggle with Tesseract (CPU, `SMARTROUTE_OCR_BACKEND=tesseract`, with a self-test).
  - Run-sheet: [docs/demo_runbook.md](docs/demo_runbook.md).
- **Next:** see "Remaining work" in PROGRESS.md. Open items:
  - the detector over-blocking decision;
  - cloud keys, then recollecting outcomes and recalibrating;
  - the human ratings;
  - E4, E5 and the ablations;
  - Linux for Docker and OCR.
- **FYP-I reports** (Final Report, SRS, SDS): the Word/PDF documents are not written yet; build them only when the team asks. Their content, in the FAST template order and updated to the current system, is ready in [docs/SmartRoute_Report_Content.md](docs/SmartRoute_Report_Content.md).

## Requirements the user set (keep them)

1. **Two phases:**
   - a chat interface
   - an OpenAI-compatible router API (`/v1/chat/completions`) that developers call from their own backends with a SmartRoute key (`sr-...`)
2. **RBAC with three roles (superadmin, admin, user) in a single organisation.** Only the superadmin decides whether a user may send confidential queries to cloud models: an organisation default plus a per-user allow/deny/inherit. A cloud master switch overrides everything.
3. **Confidential queries are audited.** The audit row holds metadata, the detected entity types, a SHA-256 hash and a masked preview. The raw query text is never stored.
4. **Cloud providers:** Anthropic Claude, Google Gemini, Azure OpenAI and OpenAI-compatible endpoints. Ollama serves the local model.
5. **Industry-grade and self-hosted** on our server (Docker Compose: postgres, ollama, ocr, backend, frontend).
6. **OCR for photos and scanned PDFs** with `baidu/Unlimited-OCR`, served by vLLM on the server. This was added after the proposal, which excluded OCR: tell the supervisor.
7. **One model per tier, chosen only by the superadmin** (changed 27 November; this replaces "developers bring their own cloud keys"):
   - **Who sets them:** the superadmin sets the provider, model and key for the local, cheap and strong tiers in Settings → Models (`PUT /api/tiers/{tier}`).
   - **What users can do:** users and admins cannot add, change or remove provider keys or models; they only use the tiers.
   - **No cloud model is seeded.** Claude Haiku and Opus were removed, and cheap and strong start as "Not set".
   - **Changing a tier's model must not start routing from scratch:** Router v1 keeps that tier's trained weights; Router v2 calibrates the new model (Calibrate button) instead of retraining.

## Privacy invariants (do not break)

- **Order of the gate:** detection (`core/privacy/scanner.py`, `PayloadGate.assess`) is separate from enforcement (`decide_cloud`). Ineligible models are removed *before* any routing policy runs, so exploration and retries only choose from what is left.
- **Final outbound check:** a second check runs on the exact payload just before any cloud call.
- **Fail closed:**
  - a detector error blocks the cloud
  - if no permitted model can answer, the request is refused with a reason (the API returns HTTP 403 `privacy_policy_block`)
  - there is never a silent cloud fallback
- **Derived content stays confidential:** turns that are summarised or dropped from history are still scanned. Only a local model may write conversation summaries.
- **OCR stays local:** the backend refuses a non-local OCR endpoint, and the mock OCR is refused in production. Images are re-encoded, which strips EXIF/GPS, before OCR.
- **Run the privacy suite** (`scripts/run_privacy_suite.py`) after any detector change. Regex alone misses person names (0 of 10); with Presidio and GLiNER on the server it found 10 of 10 with 0 unauthorised dispatches. Those detectors over-block 14 of 50 harmless academic texts, though, because GLiNER reads numbers as cards, accounts or IDs. Whether to leave structured identifiers to regex only is an open decision (PROGRESS.md). GLiNER's greeting false positives ("hello" as a PERSON) are filtered (`_NOT_A_NAME`).
- **The gateway's own system prompt is not scanned** (`KIND_SYSTEM`): GLiNER read "SmartRoute" as a person's name. A caller's system prompt is still scanned.
- **Model-written code runs only in a disposable sandbox:**
  - `app/evaluation/code_grading.py` refuses to run unless `SMARTROUTE_ALLOW_CODE_EXEC=1`, which is set only for `grade_code.py` on Kaggle;
  - never on the server or in the gateway;
  - code questions never enter the calibration bank.

## Layout

```
backend/app/
  config.py                 settings, env prefix SMARTROUTE_ (OCR, DB, retention ...)
  core/pipeline.py          one pipeline for chat, the API and the benchmark
  core/privacy/             scanner (regex + optional Presidio/GLiNER), gate
  core/routing/             Router v1: rules, frozen ridge, epsilon-greedy, LinUCB + budget pacer (policies.py, arms.py, state.py)
                            Router v2: qfeatures.py (19 request features), irt.py (query model, model cards,
                            D-optimal calibration), router_v2.py (artifact, cards by model identity), calibration.py
                            LLM router: llm_router.py (structured prompt, JSON-schema answer, Router v2 fallback)
  core/tiers.py             the three tier slots, set_tier(), tier keys, weight remapping on import
  core/providers/           ollama, openai-compatible, azure, anthropic, mock
  core/context.py           follow-up detection, history window, rolling local summary
  core/ocr.py, documents.py OCR backends (Tesseract program; Unlimited-OCR via vLLM), PDF/TXT/image extraction, BM25
  api/                      auth, chat, documents, registry (tiers, calibrate, keys), policy, analytics, openai_compat
  evaluation/               workload, scoring, judge, code_grading (sandbox), analysis, router_v2_training, router_v2_eval
backend/scripts/            build_workload / build_general_set / build_hard_set, set_tiers, collect_outcomes,
                            judge_outcomes, grade_code, train_frozen, train_router_v2, build_calibration_bank,
                            evaluate_router_v2, activate_router_v2, run_privacy_suite, snapshot_results, ...
backend/artifacts/          in git: features.json, frozen_router_v1-3.json (Router v1),
                            router_v2.json (Router v2.1, active), calibration_bank.json (165 questions)
backend/tests/              261 tests (pytest); conftest forces SQLite, OCR off, ML detectors and embeddings off
results/                    one folder per run: 2026-11-26 baseline, 2026-11-29 Router v2.0, 2026-11-30 Router v2.1
                            (README, reports, gzipped raw answers); scripts/snapshot_results.py; never edit a committed run
kaggle/                     router_v2_training.ipynb (generator make_training_notebook.py): resumable training stages
                            smartroute_backend.ipynb: backend on Kaggle (T4 x2) + Cloudflare tunnel for the laptop frontend
docs/                       SmartRoute_Project_Record.md (approach, stack, all results, charts, Mermaid diagrams),
                            SmartRoute_Report_Content.md (SRS/SDS/Final Report content), plan_router_v2.md, demo_runbook.md
frontend/                   Next.js 15 + Tailwind; app/(app)/chat, components/settings-dialog.tsx + components/settings/*
FYP Prototypes/             SmartRoute_Jury_Demo.html (jury demo, 14 chapters), SmartRoute_FYP1_Final.pptx (evaluation deck; source/ holds its generator), README
```

## Commands

```bash
# backend
cd backend && python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt     # + requirements-ml.txt on the server
python -m pytest -q                                          # expect 261 passed
uvicorn app.main:app --host 0.0.0.0 --port 8000
python scripts/activate_router_v2.py --check                 # an existing database: is Router v2 usable? then without --check to switch

# frontend
cd frontend && npm ci && npm run dev        # http://localhost:3000 ; npm run typecheck ; npm run build

# full stack on the server
cp .env.example .env    # fill in secrets first, see SETUP.md
docker compose up -d --build
```

**Logins:**
- **Development login** is set by `SMARTROUTE_BOOTSTRAP_ADMIN_EMAIL` and `SMARTROUTE_BOOTSTRAP_ADMIN_PASSWORD`; the laptop used `admin@smartroute.local`. Set a strong password on the server.
- **Development-only switches:** `SMARTROUTE_SEED_MOCK_MODELS=true` and `SMARTROUTE_OCR_BACKEND=mock`.

**Kaggle backend demo** (`kaggle/smartroute_backend.ipynb`):
- **Secrets:** `GITHUB_TOKEN`, `SMARTROUTE_SECRET_KEY`, `SMARTROUTE_ENCRYPTION_KEY`, `SMARTROUTE_ADMIN_PASSWORD`. No cloud keys.
- **Tiers:** only the local model (gpt-oss:20b) and the router model (qwen3:1.7b) run in Ollama; OCR is Tesseract on the CPU (cell 3 installs it with apt; cell 5 reads a test image through `TesseractOcr` and switches OCR on only if it passes). Cell 1: `ROUTING`, `ROUTER_LLM`, `OCR_ON`, `STAND_IN_TIERS`.
  - **Cloud tiers are set in the web interface only (the user decided this on 6 December):** the superadmin sets cheap and strong in Settings → Models (provider, model, key, prices; one key per tier), sets C_ref in Settings → Policy ($0.0075 × (strong price in + out) / 24), then presses Calibrate (Stop ends it). The notebook sets no cloud tier and starts no calibration.
  - **C_ref is written only for a new database** (cell 6 `NEW_DB`), so a restored `smartroute.db` keeps the C_ref set in Settings → Policy.
  - **Providers:** Gemini, Mistral (a `mistral` preset: no `stream_options`, because Mistral rejects unknown fields), OpenRouter, OpenAI, Anthropic, Azure and others in `core/providers/__init__.py`. Free plans may train on prompts: demo data only.
  - `STAND_IN_TIERS = True` brings back the qwen3.5:9b / phi4:14b stand-ins with simulated prices.
- **Running it:** Run All in the editor (not Save Version), then put the printed tunnel URL in `frontend/.env.local` as `NEXT_PUBLIC_API_URL` and run `npm run dev` on the laptop. The URL changes every session.
- **Warm-up and updates (6 December):** cell 8 sends "hi" to every configured tier through the gateway (pinned, one throwaway chat each, deleted afterwards) and prints each status and time; cell 12 does it again after the cloud tiers are set. Cell 13 (`UPDATE_NOW = True`) pulls the code and restarts only the backend; models and tunnel URL stay.

## Web interface conventions (the user asked for these)

- **Layout:** a chat-first layout in the style of the Claude chat app.
  - **Sidebar:** collapsible, holding only New chat, Recents and the account menu (Settings, Light/Dark/System, Sign out).
  - **Composer:** chat controls live in the message box: "+" for files, an options menu (Local only, Confidential, Consent, Keep history) and a model picker.
  - **Settings:** everything else is in a **Settings dialog** over the current page (`components/settings-dialog.tsx`), opened with `?settings=<tab>`: a header with a close button, a left column with search and icon navigation (General, Files, API, Analytics; for admins Users, Audit, Policy, Models) and the page on the right. The pages live in `components/settings/`. Old `/settings/...` and earlier paths redirect to the dialog (`next.config.mjs`). Esc or a click outside closes it. Shape: 1,040 px wide, up to 94% of the window height, 60 px header, 264 px left column with a filled search field and 40 px rows, groups separated by thin lines.
- **Answers:**
  - **Rendering:** answers render as Markdown (`components/markdown.tsx`).
  - **Details:** the details panel shows a score table (predicted quality ± uncertainty, cost and latency terms, quality floor, card status).
  - **While generating:** a status line reads Routing → Thinking (with the model; "Still thinking" after 20 s) → Writing, with a seconds counter.
- **Colours (light changed 5 December):** CSS variables in `frontend/app/globals.css`, mapped in `tailwind.config.ts`.
  - **Light (two colours only, Navy and White):**
    - **Base colours:** Navy `#13294B` and White; every shade is a mix of the two.
    - **Surfaces:** white cards and dialogs, a 7.5% navy page `#EDEFF2`, a 12% navy sidebar `#E3E5E9`.
    - **Text and accents:** navy text, buttons, links and code blocks; borders and muted text are navy tints.
    - **Status badges:** warnings and errors are navy tints too, not amber or red.
  - **Dark:** Ink `#101820` surfaces (cards `#18222D`, sidebar `#0B1118`); Signal yellow `#FEE715` for buttons and accents; body text off-white `#F3F2E7`.
  - Text pairs meet WCAG AA. Code blocks use `--code-*` variables: navy in light, Ink in dark.
  - **Fonts:** serif for answers and headings.
- **Branding:** keep the SmartRoute name and its own route-mark logo. Do not use Anthropic's name or logo.
- **Wording:** short labels, one or two words. No "AI" wording in the interface. The mock model answers `Demo response (<model>).`
- **New chat flow:** the first message creates the session and updates the URL with `window.history.replaceState` (`/chat?c=<id>`) so the stream is not interrupted. Pages that use `useSearchParams` are wrapped in `<Suspense>`.
- **Jury demo:** `FYP Prototypes/SmartRoute_Jury_Demo.html` is the presentation demo (5 December): one offline file, current themes, 14 chapters in five groups (Start, Routing, Privacy and files, Administration, Evidence). Open a chapter with `#<id>` or `#<id>/<step>` (ids: overview, easy, llm, router, math, family, privacy, ocr, docs, models, policy, api, results, stack); `?theme=dark`, `?present=1`. Keys: arrows, 1–9/0, A (play: per-step time from the note's length, progress bar), S (speed), P (presenter view), T (theme). The worked example uses illustrative numbers computed with the real formulas. Chat chapters are "Illustrative run"; Results uses only committed numbers. It keeps the "Demo" tag and the SPECIMEN marks.
- **Evaluation deck:** `FYP Prototypes/SmartRoute_FYP1_Final.pptx` (20 slides), generated by `FYP Prototypes/source/fyp1_presentation_deck.js`; edit the generator and rebuild, never the pptx. Its router timeline shows the project milestones: Router v1 10 Oct, Router v2.0 18 Oct, Router v2.1 1 Nov, LLM router 20 Nov. Keep those milestone dates wherever a timeline appears in slides or demos.
- **Dates: formal files vs tracking files (the user set this on 5 December):**
  - **Formal files** (presented to the supervisor and jury): the deck and its generator, the jury demo, `docs/SmartRoute_Report_Content.md` and `docs/SmartRoute_Project_Record.md`. They show only the project milestones (Router v1 10 Oct, Router v2.0 18 Oct, Router v2.1 1 Nov, LLM router 20 Nov, FYP-I evaluation 7 Dec) and no day-by-day work dates. Don't write that work was done on a milestone date, and don't add a planned-vs-actual comparison.
  - **Tracking files:** PROGRESS.md, CLAUDE.md, the `results/` folders, router IDs and git history keep the actual dates (Router v1 trained 26 Nov, v2.0 29 Nov, v2.1 30 Nov, LLM router 5 Dec). Never rename results folders or router IDs.
- **Removed 5 December:** the older click-through prototype, its screenshots and the older decks; they are in git history if needed.

## Research settings to remember

- **Router names (use these in reports and slides):**
  - **Router v1:** one ridge model per tier, weights `frozen_router_v3.json`; the baseline.
  - **Router v2.0:** `v2-2026-11-29-3c927c2e`.
  - **Router v2.1:** `v2-2026-11-30-83c41eca`, **active**.
  - "Frozen v1/v2/v3" are only Router v1's weight files; never call them Router v3.
- **Default routing policy:** `calibrated` (Router v2), set in `PolicyConfig`.
  - **Fallback:** if the artefact is missing or the features don't match (e.g. embeddings off), the gateway uses the fixed rules and says why in the route details.
  - **Existing databases** keep their saved policy; switch them with `scripts/activate_router_v2.py`.
  - The policies rules, frozen, bandit, linucb and calibrated_ucb stay selectable.
  - **Interface labels (6 December):** `frozen` = "Router v1", `calibrated` = "Router v2 (IRT)", `calibrated_ucb` = "Router v2 + UCB" (`frontend/lib/routers.ts`; decision text in `policies.py`). Internal policy IDs are unchanged. "Calibrated" on a model card still means the card was fitted.
- **LLM router (`llm`, added 5 December; active in the Kaggle demo):**
  - **Prompt:** a small Ollama model (`SMARTROUTE_ROUTER_LLM_MODEL`, default `qwen3:1.7b`) gets a structured prompt: the request, the eligible models with Router v2's estimates, the cost and latency terms, the reward equation and the floor.
  - **Answer:** JSON constrained by a schema: Q per model, one model from an enum of the eligible names, and a reason.
  - **Calls:** asked once per request. Not asked for a single eligible model or a retry. Any failure falls back to Router v2, then rules.
  - **Privacy:** the router model reads the request, so its endpoint must be local; production refuses otherwise.
  - **Evaluation:** not in the offline evaluation.
- **Answer length (5 December):** `output_caps` (chat 1,024) stay the typical length used for the cost estimate and Router v2's features. Answers may run to `answer_token_limit` (4,096, Settings → Policy), within the model's own limit and the context window (`pipeline.answer_tokens`). API callers' `max_tokens` and benchmark runs keep exact caps.
- **Reward:** R = 0.5·Q + 0.3·cost term + 0.2·latency term. In "split" mode the router learns quality and calculates cost and latency. This differs from the proposal, so declare it in the protocol.
- **Calibration of the reward:** `C_ref` = $0.0075 (the strong tier's median request cost in the pilot) and `L_ref` = 10 s. Set them with `scripts/set_reward_calibration.py`. The code default of 0.002 makes the strong model unpickable. Recalibrate when real cloud tiers replace the stand-ins.
- **Router v1 weights** (`backend/artifacts/`):
  - **v1:** quality is word overlap. Superseded, because it counted context-window exclusions as failures.
  - **v2:** quality is word overlap. Kept for comparison.
  - **v3:** quality is judged correctness by `gemma4:26b`, using checklist rubric v3. The Router v1 baseline; epsilon-greedy and LinUCB are warm-started from it.
  - **Training data:** all three use 27 features, 16 of them PCA dimensions of the sentence embedding. v1 was trained on 353 requests, v2 and v3 on 345.
  - **Loading on another machine:** `scripts/import_frozen_router.py artifacts/frozen_router_v3.json --warm-start`.
- **Weights belong to tiers, not to providers (Router v1):**
  - Each tier is one fixed registry entry, its "slot".
  - Changing the tier's provider or model edits the slot in place and keeps its name; the learners store their weights under that name, so a new cheap model starts from the trained cheap weights. Health and latency reset; the change is logged in the policy history with key hints only.
  - Slot names differ by machine: the server's are `local-default`, `sim-cheap` and `sim-strong`, and a fresh install's are `local-default`, `cheap` and `strong`.
  - `import_frozen_router.py` attaches weights by tier using the `tiers` map in the artifact.
  - `collect_outcomes.py` takes tier names and refuses to mix two models' answers under one tier in a file.
- **Router v2 (question difficulty × model ability, IRT):**
  - **Model:** P(correct) = σ(a_m·s(x) + b_m − d(x)), with difficulty d(x) and k = 2 skills s(x), linear in 35 standardised features (19 request features + 16 embedding PCA dims).
  - **Model cards:** each model has a card (a_m, b_m, covariance) stored by **model identity** (`vendor:model_id`), per router version.
  - **New models:** an unknown model starts as the average card (uncalibrated) and is fitted by **Calibrate**: 20–60 automatically scored questions from the calibration bank, chosen by D-optimal design, within a budget cap, with confidential questions skipped for cloud models.
  - **Policy:** quality floor 0.5; an out-of-distribution check (score > 4 → wider uncertainty); calibrated UCB adds an exploration bonus. Ratings update cards.
  - **Training:** `train_router_v2.py` chooses k and L2 on validation log loss, then refits on train + validation; the test split is never used.
  - **Evaluation:** `evaluate_router_v2.py` runs E1 (same models, broken down by question type), E2 (a never-seen model swapped into each tier) and E3 (calibration curve), with paper-clustered bootstrap intervals. It recomputes cost and latency for the tier a model sits in.
  - **Known weak points:**
    - calibration with fewer than 60 questions is unreliable for a model very unlike the training models (E3);
    - qwen3.5:9b hits the 2,048-token limit on 11% of hard items;
    - the phi4:14b "strong" stand-in is priced above C_ref, so no router uses it;
    - the pre-dispatch cost estimate uses half the output cap.
- **Quality metric:**
  - **Judge, not word overlap:** the judge replaced word overlap, and that changed a conclusion. Word overlap said the local model was significantly worse; the judge says it is the most accurate. Report judge-based numbers, and the agreement with human raters once the ratings exist.
  - **Two judges in Router v2:** gemma4:26b on all free-form answers, mistral-small:24b on 30% (66% identical grades, correlation 0.78).
  - **A finer judge scale does not help:** tested with 0–100% checklist coverage; harder, objectively graded questions do.
- **Evaluation:**
  - **Workload:** QASPER with a 60/20/20 split by paper; in practice 588 requests over 120 papers, with only 28 unanswerable questions in the sample. Plus the general set (260) and the hard set (600; QuALITY and FinQA split by document).
  - **Integrity:** the evaluation code was committed before the data existed (`11081ba`); no `PROTOCOL_v2.md` was frozen, so later changes are reported as post hoc.
  - **Other checks:** clustered bootstrap intervals and an IPS check; a 200-case privacy suite.
  - **Human ratings:** `backend/data/ratings_sheet.csv`, 108 blinded answers, ready for two raters.
  - **Budget:** the benchmark is about USD 55 of the USD 100 platform budget, for when cloud keys exist. USD 0 spent so far.
- **Prompts for hard questions:**
  - Ask for step-by-step working: with "give a single number", qwen3.5:9b (thinking off) answered GSM8K with a bare guess and scored 0.16.
  - Hard items carry `max_tokens` 2,048.
  - FinQA references are stored as text (a numeric reference once crashed collection).
- **Local model context:** each Ollama model needs `{"options":{"num_ctx":N}}` in its registry params, equal to its context window, or Ollama truncates silently. `register_ollama_tiers.py` and `set_tiers.py` set 16k (8k for the 27B strong model, which spills to the CPU at 16k).
- **Kaggle training notebook:** `kaggle/router_v2_training.ipynb`.
  - **Stages:** data → collect_r1 → collect_r2 → judge → grade_code → train → evaluate → snapshot; state is saved after every stage, and attaching a previous output (or its private dataset) resumes.
  - **Generator:** edit `make_training_notebook.py`, not the `.ipynb`.

## Working with this user

- They want to be asked when something is genuinely unclear, and they want suggestions with a short explanation of why while building.
- They care that it looks and feels professional. Keep the interface terse.
- Keep secrets out of git: `.env` files are ignored, and cloud keys are entered by the superadmin per tier in Settings → Models and stored encrypted.
- Update PROGRESS.md when something significant is finished or verified.
- Router v2 work is delegated: decide details, commit and push freely, ask only for big decisions.
