# SmartRoute: project record (approach, technology, results)

**Source document** for reports, slides, posters and diagrams. It records what was built, how it works, which approaches were tried, every measured result, and the limits. All numbers come from the repository (`results/`, `PROGRESS.md`, the code) as of the **FYP-I evaluation**. The companion document [SmartRoute_Report_Content.md](SmartRoute_Report_Content.md) maps this content onto the FAST SRS, SDS and Final Report templates.

**Conventions:**
- **Measured:** run on real models and data.
- **Simulated:** cheap and strong tier prices and latency are simulated, because no cloud keys exist yet.
- **Not run yet:** built and unit-tested, never run on real infrastructure.

---

## Contents

1. [Project at a glance](#1-project-at-a-glance)
2. [Problem, research questions and objectives](#2-problem-research-questions-and-objectives)
3. [What SmartRoute is](#3-what-smartroute-is)
4. [Technology stack](#4-technology-stack)
5. [Machines and environments used](#5-machines-and-environments-used)
6. [The request pipeline](#6-the-request-pipeline)
7. [Privacy design](#7-privacy-design)
8. [Routing approaches](#8-routing-approaches)
9. [Conversation context, documents and OCR](#9-conversation-context-documents-and-ocr)
10. [Access control, keys and administration](#10-access-control-keys-and-administration)
11. [Datasets](#11-datasets)
12. [How answers were graded](#12-how-answers-were-graded)
13. [Training pipeline and runs](#13-training-pipeline-and-runs)
14. [Evaluation methodology](#14-evaluation-methodology)
15. [Results](#15-results)
16. [What we achieved (objectives status)](#16-what-we-achieved-objectives-status)
17. [Limitations](#17-limitations)
18. [Problems found and fixed](#18-problems-found-and-fixed)
19. [Remaining and future work](#19-remaining-and-future-work)
20. [Timeline](#20-timeline)
21. [Chart-ready data](#21-chart-ready-data)
22. [Diagrams (Mermaid)](#22-diagrams-mermaid)
23. [Artefact and file index](#23-artefact-and-file-index)
24. [Glossary](#24-glossary)

---

## 1. Project at a glance

| Item | Value |
|---|---|
| Title | **SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs** |
| Institution | FAST School of Computing, National University of Computer and Emerging Sciences (NUCES), Karachi |
| Programme | Final Year Project (FYP-I: Aug–Dec 2026; FYP-II: Jan–May 2027) |
| Team | Aman Malik (23K-0871), Muhammad Maarij (23K-0527), Syed Tuaha Ahmed (23K-0713) |
| Supervisor | Dr. Farrukh Salim Sheikh (no co-supervisor) |
| FYP-I evaluation | Monday 7 December 2026 |
| Repository | github.com/maarijimran/smartroute (private) |
| Source documents | `FYP Proposal.pdf`, `SmartRoute_LLM_Routing_Research_Guide.pdf` (repo root) |

**One paragraph.** SmartRoute is a self-hosted gateway that sends each request for a large language model (LLM) to one of three tiers: a local model on the institution's GPU, a cheap cloud model or a strong cloud model. A learned router makes the choice for each request, trading answer quality against cost and speed. Privacy is a hard rule, not a preference. Confidential content (identity numbers, phone numbers, names, documents labelled confidential) can reach a cloud model only if the superadmin allowed that user and the user consents for that message. Every such request is audited without storing its text, and if no permitted model exists the request is refused with a reason, never silently sent to the cloud. The same gateway serves a web chat (phase 1) and an OpenAI-compatible developer API (phase 2).

**Headline numbers:**

| What | Number |
|---|---|
| Router versions built and evaluated | 3: Router v1 (baseline), Router v2.0, Router v2.1 (active) |
| Further routing option | The LLM router: a small local model (qwen3:1.7b) chooses with Router v2.1's estimates. Built and unit tested, active in the Kaggle demo, not part of the offline evaluation. |
| Answers collected from real models | 1,764 (server) + 3,392 (Kaggle, Router v2.0) + 2,400 (Kaggle, hard set) |
| Graded answers behind Router v2.1 | 5,792 from 4 models over 1,448 questions (4,628 used for fitting, 1,164 held out for testing) |
| Datasets | 11: QASPER, MMLU, ARC-Challenge, GSM8K, Dolly, QuALITY, FinQA, MATH-500, MMLU-Pro, HumanEval, MBPP |
| Router v2.1 vs the previous router (server weights), same test set | reward **+0.041** [+0.010, +0.077], quality **+0.036** [+0.010, +0.064] |
| Router v2.1, a new model swapped into the local tier | **+9.8** quality points after 60 calibration questions (full retrain: +10.7) |
| Privacy suite, all detectors (200 cases) | **0 / 150** unauthorised cloud dispatches; names detected 10 / 10 |
| Automated backend tests | **258** passing |
| Code size | backend app 10,098 lines, scripts 2,786, tests 3,268; frontend about 3,960 (TypeScript/TSX) |

---

## 2. Problem, research questions and objectives

### 2.1 Problem
For each request, with its context, privacy label and budget, choose an available model that maximises expected usefulness, without violating the privacy policy or exceeding model capacity. The choice must be made before the answer's quality is known, and with incomplete, delayed feedback.

| # | Problem today | Consequence |
|---|---|---|
| P1 | Every request goes to the strongest model | Money wasted on easy questions; slower |
| P2 | Confidential content can reach cloud providers | No organisational control or record |
| P3 | Fixed rules | Cannot adapt to changes in the request mix, latency or quality |
| P4 | Opacity | Users cannot see which model answered, why, or at what cost |
| P5 | Integration | Developers have no single API with the same controls |

### 2.2 Research questions (from the proposal)
- **RQ1 (cost and quality):** can routing cut API cost by ≥ 20% against "always strong", with the lower 95% bound of the paired quality difference above −0.05?
- **RQ2 (adaptation):** does a router that keeps learning beat fixed rules and a frozen learned router when the task mix or latency changes?
- **RQ3 (privacy):** zero unauthorised cloud dispatches in a 200-case suite, with detector precision and recall reported separately.

### 2.3 Objectives
| ID | Objective |
|---|---|
| O1 | Cost ≥ 20% lower than always-strong; quality lower bound > −0.05 (RQ1) |
| O2 | Show whether online learning beats rules and a frozen router under drift (RQ2) |
| O3 | Zero unauthorised dispatches in the privacy suite (RQ3) |
| O4 | Audit every confidential request without storing its text; show model, reason, cost and latency for every answer |
| O5 | Median routing overhead < 500 ms; the same controls through an OpenAI-compatible API |

A sixth goal emerged during FYP-I (Router v2): **when the superadmin replaces a tier's model, routing should continue without retraining from scratch.**

---

## 3. What SmartRoute is

### 3.1 Two phases of the product
| Phase | Interface | Who uses it | Authentication |
|---|---|---|---|
| 1 | Web chat (Next.js): chat, documents, privacy options, route details, ratings, settings | Students, researchers, admins | Email and password → JWT (8 h) |
| 2 | Router API `POST /v1/chat/completions` (OpenAI format, streaming or not) | Developers' own backends | SmartRoute API key (`sr-…`), stored only as a hash |

Both phases run through **one pipeline** (`core/pipeline.py`), which the benchmark also uses, so experiments measure the code that serves users.

### 3.2 Roles (RBAC, one organisation)
| Role | Can |
|---|---|
| **Superadmin** | Everything: privacy policy, cloud master switch, organisation default and per-user confidential permission (allow / deny / inherit), the model and key of each tier, routing policy, learner versions, calibration, audit, users and roles |
| **Admin** | Create, activate and deactivate ordinary users; read the audit log and analytics |
| **User** | Chat, upload documents, privacy options, rate answers, SmartRoute API keys, own analytics |

### 3.3 Tiers
Exactly **one model per tier**, chosen only by the superadmin in Settings → Models (`PUT /api/tiers/{tier}`). Users and admins cannot add, change or remove providers, models or keys.

| Tier | Purpose | Model during the experiments (stand-ins) |
|---|---|---|
| local | On the institution's GPU; content never leaves the server | gpt-oss:20b (Ollama) |
| cheap | Low-cost cloud model | qwen3.5:9b (Ollama, **simulated** cloud price and latency) |
| strong | Strong cloud model | qwen3.6:27b on the server, phi4:14b on Kaggle (**simulated** price and latency) |

Supported providers: Ollama (local), Anthropic Claude, Google Gemini (OpenAI-compatible endpoint), Azure OpenAI, any OpenAI-compatible endpoint, and a mock provider for development. No cloud model is seeded: cheap and strong start as "Not set".

**In the Kaggle demo**, when a Gemini key is attached, cheap is Gemini Flash-Lite and strong is Gemini Flash on Google's free tier (through the OpenAI compatible endpoint). Their paid list prices are used for routing and cost figures, so C_ref is set from the strong model's price to about $0.0014; the free tier bills nothing. Free tier prompts may be used by Google, so only demo data is used. Calibration calls are paced to the plan's requests per minute and wait out HTTP 429. This has not yet run against the real Gemini API.

---

## 4. Technology stack

### 4.1 Overview
| Layer | Technology | Version / detail | Why |
|---|---|---|---|
| Frontend | Next.js (App Router), React, TypeScript | Next 15.1, React 19, TS 5.7 | Typed, fast single-page app with server-side routing |
| UI styling | Tailwind CSS, CSS variables | Tailwind 3.4 | Light/dark/system themes from one palette |
| UI libraries | react-markdown + remark-gfm; Recharts | 9.1 / 4.0; 2.15 | Markdown answers (tables, lists); analytics charts |
| Backend | Python, FastAPI, Uvicorn | FastAPI ≥ 0.115 (0.141 on Kaggle), Python 3.11 (server) / 3.13 (laptop, Kaggle) | Async streaming (SSE), validation, ML ecosystem |
| Validation and settings | Pydantic 2, pydantic-settings | `SMARTROUTE_` environment prefix | One validated policy document; typed configuration |
| ORM and database | SQLAlchemy 2; PostgreSQL 16 (production), SQLite (server today, tests) | 16 tables | JSON columns for features, eligibility, learner state |
| Authentication and secrets | PyJWT; scrypt password hashes; Fernet (cryptography) | Token lifetime 480 min | Signed tokens; keys encrypted at rest |
| HTTP clients and providers | httpx; official `anthropic` SDK | — | Provider adapters (Ollama, OpenAI-compatible, Azure, Anthropic) |
| Documents | pypdf, pypdfium2, Pillow; BM25 retrieval (own implementation) | ≤ 10 MB, 100 pages | Local text extraction, page rendering for OCR, image re-encoding |
| Local inference | Ollama | — | Local tier and stand-in tiers on the GPU |
| OCR on the GPU (not run yet) | vLLM serving `baidu/Unlimited-OCR` (3B, MIT) | Not pinned | Photos and scanned PDFs, on the institution's server only |
| OCR on the CPU | The Tesseract program (Apache 2.0), English; no Python package | Installed program | Reads photos and scans locally where no GPU is free for OCR; used in the Kaggle demo |
| LLM router model | qwen3:1.7b through Ollama (`SMARTROUTE_ROUTER_LLM_MODEL`) | Temperature 0, JSON schema, 20 s timeout | A small local model that names one eligible model |
| Privacy detection | Regex with checksums (Luhn, IBAN mod-97); Microsoft Presidio + spaCy `en_core_web_lg`; GLiNER (`nvidia/gliner-pii`) | Presidio 2.2, spaCy 3.8, GLiNER 0.2 | Exact identifiers plus learned name/address detection |
| Features | sentence-transformers `all-MiniLM-L6-v2` (384-d) → PCA to 16 dims | `features.json` version `a38136b668fa` | Small local embeddings describe the request |
| Learning | NumPy (ridge, LinUCB, IRT model, Adam, Laplace updates) | NumPy 2.1 | Closed-form, fast, inspectable; no GPU needed |
| ML tooling | scikit-learn, pandas, Hugging Face `datasets`, tiktoken, PyTorch (server/Kaggle only) | torch 2.11 cu130 on Kaggle | Workload building, PCA, data loading |
| Judges (grading) | gemma4:26b, mistral-small:24b via Ollama | Temperature 0, JSON schema | Correctness grades for free-form answers |
| Code grading | Own sandbox (`app/evaluation/code_grading.py`) | CPU/memory/file limits, empty environment | Runs HumanEval/MBPP unit tests on model code (Kaggle only) |
| Tests | pytest, FastAPI TestClient, SQLite in memory, mock providers | 258 tests | Laptop tests need no model, dataset or network |
| Deployment | Docker Compose (postgres, ollama, ocr, backend, frontend), NVIDIA Container Toolkit | Not built yet: the server runs Windows without Docker | One-command install on Linux |
| Training platform | Kaggle notebooks, GPU T4 × 2 | Stage-by-stage, resumable | Free GPU hours for collection and judging |
| Collaboration | Git, GitHub (private), Claude Code with `CLAUDE.md` | — | History, review, shared context |

### 4.2 Docker Compose services
| Service | Image | Role |
|---|---|---|
| postgres | postgres:16-alpine | Database |
| ollama | ollama/ollama (GPU) | Local model |
| ocr | vllm/vllm-openai serving Unlimited-OCR | OCR (private network only) |
| backend | Python 3 + FastAPI | Gateway, API |
| frontend | Node + Next.js | Web interface |

### 4.3 Main backend modules
| Module | Responsibility |
|---|---|
| `core/pipeline.py` | One pipeline for chat, API and benchmark: context, evidence, privacy gate, eligibility, policy, final check, dispatch, retry, logging, learning |
| `core/privacy/scanner.py`, `gate.py` | Detection (regex, Presidio, GLiNER) and enforcement (`decide_cloud`), kept separate |
| `core/routing/` | `policies.py` (rules, fixed, frozen, epsilon-greedy, LinUCB, calibrated), `llm_router.py` (LLM router), `arms.py` (ridge arms), `state.py` (versioned learner state, batch updates), `reward.py`, `qfeatures.py`, `irt.py`, `router_v2.py`, `calibration.py` |
| `core/tiers.py` | The three tier slots; `set_tier()`; per-tier keys; weight remapping on import |
| `core/providers/` | Adapters: ollama, openai-compatible, azure, anthropic, mock |
| `core/context.py` | Follow-up detection, token-budgeted history, rolling local summary |
| `core/documents.py`, `core/ocr.py` | Extraction, chunking, BM25; OCR backends: the Tesseract program (`TesseractOcr`) and the vLLM client (`OcrClient`) |
| `core/features.py` | Router v1 features (27-d) |
| `core/retention.py` | Expiry of chats, documents, metadata and audit rows |
| `api/` | auth, chat, documents, registry (tiers, keys), policy (policy, audit, learner), analytics, openai_compat (`/v1`) |
| `evaluation/` | Workload, scoring, judge, code grading, analysis, Router v2 training and evaluation, privacy suite |
| `scripts/` | Command-line tools for every experiment step (Section 13) |

### 4.4 Frontend pages
| Path | Page |
|---|---|
| `/login` | Sign in |
| `/chat` (`?c=<id>`) | Chat-first page: greeting, composer (+ files, options menu, model picker), streamed Markdown answers, copy / rate / details, score table in the route details |
| Settings dialog (`?settings=<tab>`) | Opens over the current page, with search and icon navigation; old `/settings/...` addresses redirect to it |
| Settings, General | Theme |
| Settings, Files | Uploaded documents |
| Settings, API | SmartRoute API keys and quickstart |
| Settings, Analytics | Cost, local share, latency, confidential counts, cost against a strong-only estimate |
| Settings, Users (admin) | Users, roles, confidential permission (superadmin) |
| Settings, Audit (admin) | Confidential audit log |
| Settings, Policy (superadmin) | Privacy and routing policy (seven policies), learner versions, quality floor |
| Settings, Models (superadmin) | One card per tier: provider, model, key, card status, **Calibrate** and **Stop** |

**Design language:**
- **Light theme:** two colours only, Navy `#13294B` and White; every shade is a mix of the two. White cards and dialogs, page `#EDEFF2`, sidebar `#E3E5E9`; navy text, buttons, links and code blocks; status badges are navy tints too.
- **Dark theme:** Ink `#101820` surfaces (cards `#18222D`, sidebar `#0B1118`), Signal yellow `#FEE715` for buttons and accents, body text `#F3F2E7`.
- **Type and contrast:** serif type for answers and headings; every text pair meets WCAG AA.
- **Branding and wording:** SmartRoute's own route-mark logo; short labels and no "AI" wording.

---

## 5. Machines and environments used

| Machine | Spec | Used for | Not used for |
|---|---|---|---|
| Laptop (development) | Windows 11, Python 3.13 venv, Node | Code, unit tests with mock models and SQLite, CPU-only evaluation of collected data | Model downloads or model runs |
| GPU server (lab) | Windows 11, NVIDIA RTX 4000 Ada 20 GB, 32 GB RAM, Python 3.11, PyTorch cu130, SQLite; files on D: | First real run: Ollama tiers, Presidio + GLiNER, embeddings, QASPER, judge, frozen router | Docker, PostgreSQL, OCR (vLLM needs Linux) |
| Kaggle | 2 × NVIDIA T4 (16 GB each), Linux, Python 3.13 | Router v2 data collection, judging, code grading, training (Router v2.0 and v2.1); also hosts the backend for the demo with the laptop frontend through a Cloudflare tunnel: Ollama serves only gpt-oss:20b and the router model qwen3:1.7b, OCR is Tesseract on the CPU (switched on only if a test image reads back correctly), and cheap and strong are Gemini when a key is attached | — |

---

## 6. The request pipeline

1. **Accept** the chat message or API request; authenticate; apply the rate limit (120/min per user).
2. **Build the context:** follow-up detection, token-budgeted history (2,000 tokens verbatim), rolling local summary of older turns.
3. **Evidence:** BM25 retrieval of the top 5 passages from attached documents (history-aware for follow-ups).
4. **Detect** (`PayloadGate.assess`): scan every part (message, history, summaries, dropped turns, evidence, the caller's system prompt) for confidential content; add user and document labels.
5. **Decide** (`decide_cloud`), in order: cloud switched off → local-only mode → nothing sensitive → user not permitted → consent missing.
6. **Write an audit row** if the content is confidential (before anything is dispatched).
7. **Eligibility filter:** remove models that are not permitted, unhealthy, missing a key, too small for prompt plus reserved output, or over a user or platform budget. Removed models are excluded **before** any policy runs.
8. **Routing policy** chooses among the eligible models (rules, frozen, bandit, LinUCB, calibrated, calibrated UCB, the LLM router, or a pinned model). The LLM router is asked once per request; any failure falls back to Router v2 and then the rules.
9. **Final outbound check:** re-scan the exact payload just before any cloud call; abort if no longer permitted.
10. **Dispatch** with streaming; on failure, mark the model unhealthy for 60 s and retry once with another eligible model.
11. **Refuse** with a reason if nothing is eligible (API: HTTP 403 `privacy_policy_block`). There is never a silent cloud fallback.
12. **Log** the routing event: features, eligible set, exclusions with reasons, policy and version, propensity, cost, latency, tokens. Logs hold metadata only, never prompt or answer text.
13. **Learn:** ratings give quality → reward; learners update in batches of 50; Router v2 updates the answering model's card.

---

## 7. Privacy design

### 7.1 Invariants (do not break)
- **Detection is separate from enforcement.** Ineligible models are removed before any routing policy runs, so exploration and retries only choose from what is left.
- **Final outbound check:** a second scan runs on the exact payload just before any cloud call.
- **Fail closed:**
  - a detector error blocks the cloud;
  - if no permitted model can answer, the request is refused with a reason (HTTP 403 `privacy_policy_block`);
  - there is never a silent cloud fallback.
- **Derived content stays confidential:** summarised or dropped turns are still scanned; only a local model may write conversation summaries; a chat that once held confidential content stays confidential.
- **OCR stays local:** a non-local OCR endpoint is refused, and the mock OCR is refused in production; images are re-encoded, which strips EXIF/GPS metadata. Tesseract runs as a local program, so nothing leaves the machine.
- **The LLM router's model stays local:** it reads the request, so its endpoint must be on this server or the private network, and production refuses to start otherwise.
- **The gateway's own system prompt is not scanned** (GLiNER read "SmartRoute" as a person); a caller's system prompt is scanned.

### 7.2 Detectors
| Detector | Finds | Notes |
|---|---|---|
| Regex | CNIC (dashed and plain 13-digit), Pakistani mobile numbers, international phone numbers, email, payment card (Luhn check), IBAN (mod-97 check) | Runs everywhere, microseconds; filters citation-like numbers |
| Presidio + spaCy `en_core_web_lg` | Person names, locations and other named entities | Server only; refuses runtime downloads (fails closed) |
| GLiNER (`nvidia/gliner-pii`, threshold 0.5) | Names, addresses, identifiers by learned recognition | Server GPU; filters greetings, pronouns and forms of address (e.g. "hello" was read as a PERSON) |
| Labels | Documents (confidential by default), "Confidential" message option, local-only chat | User-controlled |

### 7.3 Permission model
- **Cloud master switch** (superadmin): off means local-only for everyone, overriding every consent.
- **Organisation default** for confidential cloud use (default: deny), plus a **per-user override**: allow / deny / inherit.
- **Per-message consent** required for permitted users (default on).
- **API keys** carry a default privacy mode; a key created as local-only can never reach cloud.

### 7.4 Audit row (confidential requests)
Stores user, source (chat/API), triggers, detected entity types, decision (`cloud_allowed` / `cloud_blocked`), reason, consent, destination model, whether content left the trusted boundary, a **SHA-256 hash** and a **masked preview** (160 chars). **The raw text is never stored.** Retention: 365 days.

### 7.5 Retention
| Data | Kept |
|---|---|
| Chat content, uploaded documents | 60 minutes of inactivity, unless the user keeps the chat |
| Routing metadata, cost ledger | 30 days |
| Confidential audit log | 365 days |

All three periods are configurable by the superadmin.

---

## 8. Routing approaches

### 8.1 Names used in this project
| Name | Method | Trained on | Technical ID | Status |
|---|---|---|---|---|
| **Rules** | Fixed rules by task and length | — | — | Fallback; selectable |
| **Router v1 (baseline)** | One ridge regressor per tier ("frozen"), plus epsilon-greedy and LinUCB warm-started from it | 345 QASPER training requests × 3 server models | weights `frozen_router_v3.json` (v1/v2 were word-overlap versions) | Kept for comparison (Frozen policy) |
| **Router v2.0** | Query difficulty × model ability cards (IRT) | 3,392 answers, 4 models, QASPER + general | `v2-2026-11-29-3c927c2e` | Replaced; in git history |
| **Router v2.1** | Same method, plus the hard set | 5,792 answers, 4 models, + hard documents, maths, reasoning, code | `v2-2026-11-30-83c41eca` | **Active** (`backend/artifacts/router_v2.json`), default policy `calibrated` |
| **LLM router** | A small local model reads a structured prompt with Router v2.1's estimates and names one model | Not trained; uses Router v2.1's cards | policy `llm`, model `qwen3:1.7b` | Selectable; active in the Kaggle demo; not in the offline evaluation |

### 8.2 Reward (shared by every learned router)
- **Reward:** R = 0.5·Q + 0.3·c + 0.2·l
  - Q: quality in [0, 1].
  - c = 1 − min(cost / C_ref, 1).
  - l = 1 − min(latency / L_ref, 1).
  - A failed, empty, timed-out or truncated attempt gets R = −1.
- **Calibration:** C_ref = $0.0075 (the strong tier's median request cost in a 20-request pilot) and L_ref = 10 s. The code default of $0.002 makes the strong model unpickable.
- **Split mode (the default):** the router learns quality and calculates cost and latency from prices and measurements. The proposal's original form, learning the whole reward ("full" mode), is still available. **This differs from the proposal and is declared.**
- **Human ratings:** when they exist, Q = 0.7·H + 0.3·A, with H the human rating and A the automatic or judge score.

### 8.3 Router v1: per-tier ridge (baseline)
- **Features (27):** 5 numeric (log input tokens, log output tokens, complexity, local load, log history tokens), 2 flags (has document, follow-up), 3 task one-hots, 1 constant, and 16 PCA dimensions of the MiniLM embedding.
- **Per tier (arm):** a ridge regression A = λI + Σxxᵀ, θ = A⁻¹b, λ = 1, predicting quality; the utility combines it with calculated cost and latency.
- **Frozen:** trained offline on full-information data, where every model answered every training question.
- **Epsilon-greedy:** ε decays from 0.10 to 0.02 over 1,000 decisions; propensities are logged.
- **LinUCB:** α = 0.5, forgetting γ = 0.995, and a **budget pacer** that raises a cost penalty when spending runs ahead of a linear monthly pace.
- **Learner state:** versioned in the database, with rollback and warm start; learners update in batches of 50 scored outcomes, using only the chosen arm's outcome.
- **Weakness that motivated Router v2:** weights belong to a tier, not to a model. When the superadmin changes a tier's model, the router keeps predicting the **old** model's quality.

### 8.4 Tier slots: weight carry-over
- **One slot per tier:** each tier is one fixed registry entry. Changing its provider or model edits the entry in place and keeps its name.
- **Weights follow the slot:** learners store weights under that name, so a new model starts from the tier's trained weights instead of from scratch.
- **On a change:** health and latency reset, and the change is logged in the policy history with key hints only.
- **Machine-independent artefacts:** each artefact carries a `tiers` map, so `import_frozen_router.py` attaches weights to whatever the slots are called on a machine.

### 8.5 Router v2: query difficulty × model ability (IRT)
**Idea.** The quality of model m on request x is predicted as

  P(correct) = σ( a_m · s(x) + b_m − d(x) )

- **d(x): difficulty** of the request, the same for every model.
- **s(x): k skills** the request needs (k = 2 chosen on validation).
- **a_m: abilities** of model m on those skills, and **b_m: its level.**
- d(x) and s(x) are linear functions of standardised request features, learned once from several models of different strength.
- Each model has a small **card** (a_m, b_m) with an uncertainty (covariance).

This is Item Response Theory applied to routing, the approach published as **IRT-Router (ACL 2025)**.

**Features (35):** 19 request features (`core/routing/qfeatures.py`) plus the 16 embedding PCA dimensions:

| Group | Features |
|---|---|
| Size | log input tokens, log output tokens, log history tokens, log question words |
| Request | complexity, has document, follow-up, task doc_qa / summary / explain |
| Question type | yes/no, numeric, extractive, abstractive |
| Retrieval quality | top passage score, gap to the 2nd, query-term coverage (with stemming), passages found, log document chunks |

**Training (`fit_query_model`):**
- Full-batch Adam on binary cross-entropy, with L2 regularisation on everything except the levels.
- Grid k ∈ {1, 2, 3} × L2 ∈ {0.001, 0.01, 0.1}; the setting is chosen by **validation log loss**, then refitted on train + validation.
- Each training model's card gets a Laplace (Bayesian) update.
- The **prior** for an unknown model is the average training card, with the spread of all cards plus a floor.

**Cards** are stored by **model identity** (`vendor:model_id`), not by tier, so a model keeps its card when it moves between tiers. A card is valid only for the query-model version it was fitted with. The lookup order is:
1. a database card (calibrated or rating-updated);
2. the trained card;
3. the prior ("uncalibrated").

**Calibration of a new model** (`core/routing/calibration.py`, the **Calibrate** button):
- **Questions:** from the **calibration bank**, which holds validation questions that are scored automatically. That is 79 questions in v2.0 and 165 in v2.1; code is never in the bank.
- **Choice:** chosen by **D-optimal design**, i.e. the most informative question for the current card (p(1−p)·φᵀΣφ).
- **Updates and stopping:** asked in batches of 10, the card updated each time, stopping after 20–60 questions or when the uncertainty is small.
- **Safeguards:** a budget cap, the privacy rule (confidential bank items are skipped for cloud models), and costs logged as purpose "calibration".
- **Only on request:** calibration never starts by itself. The superadmin presses Calibrate, and **Stop** (`DELETE /api/tiers/{tier}/calibrate`) ends it after the current question; with at least 10 scored questions the card is saved as calibrated, otherwise the earlier card is kept. A card left calibrating by a backend restart shows as Interrupted and can be started again.

**Policy (`CalibratedPolicy`)** uses the same utility as the baseline (predicted quality, cost and latency terms), plus:
- a **quality floor** (default 0.5): a model predicted below the floor for this request is not chosen while another model clears it;
- an **out-of-distribution check:** a request unlike the training data (mean squared standardised feature > 4) gets extra uncertainty;
- **Calibrated UCB:** adds an exploration bonus (α = 1.0 standard deviations) so uncertain or uncalibrated models get tried;
- **learning from ratings:** ratings update the answering model's card.

**Fallback.** If the artefact is missing, or the gateway's features don't match it (embeddings off, a different `features.json`), the gateway uses the fixed rules. The route details then say why.

**Twelve weaknesses identified before building, and the fixes** (`docs/plan_router_v2.md`):

| # | Weakness | Fix | Done? |
|---|---|---|---|
| 1 | Baseline features cannot see whether retrieval found the evidence | Retrieval and question-type features | Yes |
| 2 | Public routing datasets (EmbedLLM) are exams, not document questions | Train mainly in-domain; EmbedLLM only if an ablation helps | Deferred |
| 3 | A judge can favour its own model family | Two judges from families not among the graded models | Yes |
| 4 | A 26B judge cannot run next to the tier models during calibration | Calibrate only with automatically scored questions | Yes |
| 5 | 50 random questions give a noisy card | Pick the most informative questions; stop early | Yes (but see E3: not better for very different models) |
| 6 | Live chat is not QASPER | General and hard sets in training and test | Yes |
| 7 | A weak, free local model can win hard questions on price | Quality floor | Yes (no effect on these models) |
| 8 | An uncalibrated model has no defined behaviour | Average-model prior with wide uncertainty; "Uncalibrated" state; UCB exploration | Yes |
| 9 | Cards per slot are lost when switching back | Cards by model identity | Yes |
| 10 | Replacing the baseline removes the control | v2 added as new policies; baselines stay selectable | Yes |
| 11 | 116 test requests give wide intervals | Expand QASPER to ~300 papers | Partly: test grew to 291 requests through the general and hard sets |
| 12 | Choices made after seeing test results | Freeze `PROTOCOL_v2.md` before any test run | **Not done**; design fixed in code committed before the data (`11081ba`) |

### 8.6 LLM router (routing policy `llm`)
**Idea.** A small model on the local Ollama server (`qwen3:1.7b` by default, set by `SMARTROUTE_ROUTER_LLM_MODEL`) reads a structured prompt and names the model to use (`core/routing/llm_router.py`).

**The prompt has four parts:**
1. the request: task, size, difficulty estimate and the question itself, shortened to 1,500 characters;
2. the eligible models only (after the privacy, context, health and budget filters), each with Router v2.1's quality estimate, its cost and latency, and the cost and latency terms already worked out;
3. the reward equation R = 0.5·Q + 0.3·c + 0.2·l and the quality floor;
4. the answer format.

**The answer** is JSON constrained by a schema (Ollama structured output): a quality estimate per model, one model name and a reason. The model field is an enum of the eligible names, so the router model cannot name anything else. It runs at temperature 0 with at most 256 output tokens.

**When it is asked:** once per request; not when only one model is eligible, and not for a retry.

**Fallback:** a timeout (20 s), an answer that cannot be read or a refused endpoint returns nothing, and the pipeline uses Router v2, then the rules.

**Privacy:** the router model reads the user's question, so its endpoint must be local; production refuses to start with any other.

**Status:** 11 unit tests with a mock router model; active in the Kaggle demo; not part of the offline evaluation (E1 to E3).

### 8.7 Related approaches considered (LLMRouter, ulab-uiuc)
LLMRouter (MIT, arXiv 2608.06867) implements 16+ routers (kNN, SVM, MLP, matrix factorisation, Elo, RouterDC, GraphRouter, AutoMix, Hybrid LLM, …). Its main finding matches ours: *"No router dominates every deployment. Rankings change across tasks and reverse as cost constraints become tighter."* Ideas taken forward as future work:
- cost-versus-quality curves instead of one reward;
- kNN, MLP and matrix-factorisation baselines on our data;
- escalation routers (answer locally first, escalate when confidence is low);
- model-description profiles for new models' starting cards.

---

## 9. Conversation context, documents and OCR

| Technique | What it does |
|---|---|
| Follow-up detection | Lexical test: no new content, references back ("it", "the second method"), or starts with a connector ("what about") |
| History-aware retrieval | A follow-up searches with the previous question's terms (weight 0.6) and the previous answer's main terms (0.3), and keeps the passages the previous answer used |
| Task and difficulty inheritance | "Make it shorter" after a summary is a summary; "Why?" after a hard question is routed as hard |
| Token-budgeted history | Up to 2,000 tokens verbatim; older turns replaced by a summary or the most relevant older exchanges |
| Rolling summary | Written by the **local** model in the background after each answer; in memory only, never stored |
| Provider prompt caching | Claude requests cache the conversation prefix (a tenth of the input price on re-reads) |
| Documents | PDF/TXT ≤ 10 MB, ≤ 100 pages; chunked; BM25 top-5 passages with page references; labelled confidential by default |
| OCR | Photos (PNG, JPG, WebP, TIFF, BMP) and scanned PDF pages (≤ 20 per upload), read locally by one of two backends; images re-encoded first; recognised text goes through the privacy gate. **Scope change from the proposal: tell the supervisor.** |
| OCR on the GPU (built, **not run yet**) | `baidu/Unlimited-OCR` through vLLM on the server. It needs BF16 and Linux, so it could not run on the T4s or the Windows server. |
| OCR on the CPU (Tesseract, run in the Kaggle demo) | The image is turned grey, contrast-stretched and enlarged up to 4× to about 2,000 px, then read in two modes (page and sparse text); the reading with more real words is kept. An image with fewer than 3 readable words is refused with a clear message. Passages read by OCR are marked so the answering model reads through recognition errors. |

---

## 10. Access control, keys and administration

- **Passwords:** scrypt hashes; JWT access tokens (8 h); server-side role checks on every protected endpoint; rate limit of 120 requests per minute.
- **Provider keys:** one encrypted key (Fernet) per tier, set by the superadmin with the tier; never returned in full, shown as a hint.
- **SmartRoute API keys** (`sr-…`): created by users, shown once, stored as SHA-256 hashes, with a default privacy mode; revocable.
- **Policy:** all settings in one validated document (`PolicyConfig`); every change is recorded with author, old and new value.
- **Learners:** versioned; the superadmin can roll back, warm-start the bandits from the frozen router, or apply a partial batch.
- **Analytics:** measured cost, latency and local share, plus a clearly labelled strong-only cost estimate.
- **Calibration:** only the superadmin starts it (Calibrate) and can stop it (Stop).
- **Activation script:** `scripts/activate_router_v2.py` switches an existing database to Router v2 (`--check`, `--ucb`, `--rules`).

---

## 11. Datasets

| Dataset | Source | Items used | Type | Graded by | Licence |
|---|---|---|---|---|---|
| **QASPER** | allenai/qasper | 588 requests over 120 papers (doc_qa 360, summary 60, explain 60, stress_long 40, stress_unanswerable 28, stress_failure 40) | Questions about NLP papers, through the document path | Automatic (yes/no, unanswerable) or judges | CC BY 4.0 |
| MMLU | cais/mmlu (all, test) | 80 | Multiple choice, 57 subjects | Automatic | MIT |
| ARC-Challenge | allenai/ai2_arc | 40 | Science multiple choice | Automatic | CC BY-SA 4.0 |
| GSM8K | openai/gsm8k (main, test) | 80 | Grade-school maths, numeric | Automatic | MIT |
| Dolly | databricks/databricks-dolly-15k | 60 | Open requests | Judges | CC BY-SA 3.0 |
| **QuALITY** (hard subset) | nyu-mll/quality v1.0.1 | 120 (≤ 3 per article) | Long articles (~4,700 words), 4 options, through the document path | Automatic (letter) | CC BY 4.0 |
| **FinQA** | czyssrs/FinQA | 120 (≤ 2 per page) | Financial report text + table, numeric answer, through the document path | Automatic (within 1%) | MIT |
| **MATH-500** | HuggingFaceH4/MATH-500 | 100 (levels 1–5, number/fraction answers) | Competition maths | Automatic (final `\boxed{}`) | MIT |
| **MMLU-Pro** | TIGER-Lab/MMLU-Pro | 100 | Hard multiple choice, 10 options | Automatic (explicit letter) | MIT |
| **HumanEval** | openai/openai_humaneval | 80 | Python functions | Unit tests in a sandbox | MIT |
| **MBPP** | google-research-datasets/mbpp (sanitized) | 80 | Python tasks | Unit tests in a sandbox | CC BY 4.0 |
| Privacy suite | Own, synthetic identifiers | 200 cases (150 must-block, 50 harmless look-alikes) | Privacy enforcement | Rule outcomes | — |

**Totals:**
- **Splits:** 60/20/20 train/validation/test. QASPER is split by paper and QuALITY/FinQA by document (no document in two splits); the other sets are split within each source.
- **Sizes:** 1,448 questions (588 QASPER + 260 general + 600 hard).
- **Test split:** 291 requests over 170 papers/items, never used for fitting or for choosing settings.

**Why the hard set was added.** On QASPER all models scored within three points of each other: 45% of judge grades were 5/5, and on 38% of questions all four models got the same grade, so a router had nothing to choose. A finer judge scale did not help (tested: 0–100% checklist coverage reduced four-way ties only from 45% to 43%). Hard, objectively graded questions create real differences between models.

**Not used (and why):**
- **RouterBench and EmbedLLM:** their recorded answers come from other models. We used the same underlying question sources and collected our own models' answers. EmbedLLM pre-training is future work.
- **GPQA:** gated access.
- **TAT-QA:** answers often need a judge.

---

## 12. How answers were graded

| Method | Used for | Detail |
|---|---|---|
| Automatic | Multiple choice (≤ 5 options: original rule; 10 options: explicit "answer is (X)" or a boxed letter only), numeric (last number, 1e-4 relative), MATH (normalised LaTeX of the last `\boxed{}`, fractions compared numerically), FinQA (final number within 1% of the value, ×100 or ÷100), yes/no, unanswerable | Exact and cheap; checked: every reference answer scores 1, wrong answers 0 |
| Correctness judge | Free-form answers (QASPER doc_qa, summary, explain; Dolly) | Lists the reference's key points, marks each covered / partly / missing and flags contradictions. The grade comes from the checklist: all covered 5, ≥ 75% 4, ≥ 40% 3, less 2, contradiction 1; it maps to Q = (grade − 1)/4. Blind to the model name, temperature 0, JSON schema. Rubric `correctness-v3` (v2 dropped after an audit showed it rewarded confident answers that missed points) |
| Judges | gemma4:26b on 100% of free-form answers; mistral-small:24b on a fixed 30% sample | Both from families not among the graded models; 630 answers graded by both: **66% identical grades, correlation 0.78**; re-grading stability 90–94% identical |
| Unit tests | HumanEval, MBPP | The model's code runs in a separate Python process: CPU, memory and file limits, empty environment and folder, no input, a pass marker after the last test. A self-check runs before grading; Kaggle only (`SMARTROUTE_ALLOW_CODE_EXEC=1`). The reference solutions pass 80/80 + 80/80 |
| Failures | Failed, empty, truncated or refused answers | Quality 0 (reward −1 in the learners) |
| Human ratings | — | **Not done yet:** a blinded sheet of 108 answers is ready for two raters (`backend/data/ratings_sheet.csv`) |

**Why not word overlap:** in the first server run, word overlap said the local model was significantly worse than the strong one (−0.047, interval excluding 0); the correctness judge said it was the most accurate. Word overlap penalised formatting, not answers. Pearson correlation between the judge and word overlap: 0.34.

---

## 13. Training pipeline and runs

### 13.1 Scripts (all in `backend/scripts/`)
| Step | Script |
|---|---|
| Build the workloads | `build_workload.py` (QASPER), `build_general_set.py`, `build_hard_set.py` |
| Point the tiers at models | `set_tiers.py`, `register_ollama_tiers.py` |
| Collect answers | `collect_outcomes.py` (`--by-model`, `--max-minutes`, resumable; refuses to mix two models under one tier in a file) |
| Grade | `judge_outcomes.py` (`--skip-auto`, `--sample`, `--workers`), `grade_code.py` |
| Train Router v1 | `train_frozen.py`, `import_frozen_router.py`, `set_reward_calibration.py` |
| Train Router v2 | `train_router_v2.py`, `build_calibration_bank.py` |
| Evaluate | `evaluate.py` (v1), `evaluate_router_v2.py` (E1–E3), `run_privacy_suite.py` |
| Record | `snapshot_results.py` (results folder with manifest and SHA-256 fingerprints) |
| Operate | `activate_router_v2.py` |

### 13.2 Kaggle notebook (`kaggle/router_v2_training.ipynb`)
- **Stages:** `data → collect_r1 → collect_r2 → judge → grade_code → train → evaluate → snapshot`.
- **Resumable:** every run continues where the last one stopped and saves its state after every stage. A new workload re-opens only the stages that depend on it.
- **Preflight:** checks every model download first, with retries and close alternatives.
- **Collection rounds:** a tier holds one model at a time. Round r1 is local gpt-oss:20b, cheap qwen3.5:9b and strong phi4:14b; round r2 is llama3.2:3b.
- **Grading set-up:** Ollama is restarted with 4 parallel slots, and all models are removed to free disk for the judges.

### 13.3 Runs
| Where | What | Duration | Output |
|---|---|---|---|
| GPU server | 588 QASPER × 3 models (1,764 answers), pilot, judge, Router v1 (frozen v3) | — | `results/2026-11-26_baseline_per_tier_ridge` |
| Kaggle (v1 notebook) | Collected everything (4 h 55 min), then failed downloading the judge | — | Superseded |
| Kaggle `notebookf49838a6fa` | 3,392 answers (4 models × 848), two judges, Router v2.0 trained | 28,493 s (7 h 55 min) | `results/2026-11-29_router_v2` |
| Laptop (CPU) | E1–E3 evaluation of v2.0 | 24 s | same folder |
| Kaggle (first attempt) | Crashed on the first FinQA answer (numeric reference) | ~11 min | Fixed in `25cebe4` |
| Kaggle (code `25cebe4`) | +600 hard items × 4 models (2,400 answers), 640 code grades, Router v2.1 trained and evaluated | ~7 h | `results/2026-11-30_router_v2_hard` |

### 13.4 Timing measurements (T4 × 2)
- **Collection:** QASPER answers about 7 s each (long contexts); hard items about 4.7 s each for gpt-oss (FinQA).
- **Judging:** gemma4:26b graded about 25 answers per minute with 4 in parallel.

---

## 14. Evaluation methodology

- **Full information:** every model answered every question, so any routing decision can be scored afterwards on the **test split** at no extra model cost (offline replay).
- **Reward:** R = 0.5Q + 0.3c + 0.2l, with C_ref $0.0075 and L_ref 10 s, the same for every router. Cost and latency are **recomputed for the tier a model sits in**, because stand-in prices are tier-specific.
- **Statistics:** paired differences (same requests); 95% intervals from a **bootstrap clustered by paper or document** (2,000 resamples); * marks an interval that excludes 0.
- **Reference points:**
  - single models;
  - the **oracle**, which picks the best model per request with hindsight (an upper bound);
  - **rules**;
  - **Router v1 with the server weights** (frozen v3);
  - **Router v1's form retrained** on the same new data.
- **E1 (same models):** routers on the training lineup, also broken down by question type (documents, hard documents, general, hard).
- **E2 (model swap):** each tier in turn gets a model the router has never seen (llama3.2:3b, held out of the query model's training). Conditions:
  - Router v1's inherited per-tier weights;
  - the old model's card;
  - a cold start (prior);
  - calibrated with 20, 40 or 60 questions;
  - a full refit;
  - Router v1 fully retrained.
- **E3 (calibration curve):** test Brier score of a held-out model's card after n calibration questions, informative versus random choice (5 random seeds).
- **Quality floor:** reported at 0 and at 0.5, and also as chosen on validation (grid 0 / 0.3 / 0.4 / 0.5 / 0.6).
- **Integrity:** the evaluation code was committed **before** the data existed (`11081ba`). Later changes only added breakdowns and baselines, which change no router's decisions. Results reproduce exactly on the laptop from the committed raw files.

---

## 15. Results

### 15.1 Router v1 baseline (server, QASPER test split, 116 requests)
| Policy | Quality | Cost $/req | Saving vs strong | Reward |
|---|---|---|---|---|
| only qwen3.6:27b (strong) | 0.644 | 0.00988 | 0% | 0.473 |
| only qwen3.5:9b (cheap) | 0.647 | 0.00025 | 97.5% | 0.784 |
| only gpt-oss:20b (local) | 0.666 | 0 | 100% | 0.774 |
| Router v1 frozen ridge | 0.653 | 0.00020 | 98.0% | 0.784 |
| LinUCB | 0.641 | 0.00023 | 97.6% | 0.780 |
| oracle | 0.718 | 0.00025 | 97.4% | 0.814 |

**What these show:**
- **The three models were equally correct here** (judge means 0.70 / 0.71 / 0.70); the 27B model was reward-optimal on only 0.9% of requests.
- **RQ1's cost target is met** (98% saving), but "always cheap" meets it too.
- **The router does not beat the best single model on a stable workload**, although the oracle shows +0.07 quality of headroom.

**Adaptation (stream experiment):** when the cheap model's quality halves mid-stream, LinUCB keeps a reward of **0.735**, epsilon-greedy **0.694**, and the frozen router **0.625**.

**Warm start versus cold start:**
| Learner | Reward, first eighth (warm / cold) | Cumulative regret (warm / cold) |
|---|---|---|
| LinUCB | 0.780 / 0.738 | 26.7 / 39.9 |
| epsilon-greedy | 0.768 / 0.772 | 32.9 / 30.7 |

Warm-starting LinUCB from the frozen router cut regret by about a third.

### 15.2 Router v2.0 (QASPER + general; test 169 requests)
**Predicting answer quality (validation, 680 answers):**
| Predictor | Log loss | Brier | AUC |
|---|---|---|---|
| Router v2.0 | **0.617** | **0.147** | **0.680** |
| Per-model ridge (Router v1 form) | 0.621 | 0.148 | 0.673 |
| Difficulty-blind | 0.644 | 0.158 | 0.557 |

**E1:**
| Policy | Quality | Cost $/req | Local share | Reward |
|---|---|---|---|---|
| only local (gpt-oss:20b) | 0.678 | 0 | 100% | 0.746 |
| only cheap (qwen3.5:9b) | 0.628 | 0.00020 | 0% | 0.770 |
| only strong (phi4:14b) | 0.662 | 0.00822 | 0% | 0.525 |
| rules | 0.618 | 0.00176 | 0% | 0.747 |
| Router v1, server weights | 0.681 | 0.00018 | 24% | 0.788 |
| Router v1 form, retrained | 0.703 | 0.00018 | 28% | 0.799 |
| **Router v2.0** | 0.699 | 0.00015 | 34% | 0.792 (−0.008 [−0.013, −0.003] vs retrained; +0.004 vs server weights, n.s.) |
| oracle | 0.771 | 0.00030 | 19% | 0.836 |

**E2 (quality gain vs inherited weights after 60 calibration questions):** local +0.058 [+0.024, +0.095]*; cheap +0.084 [+0.027, +0.137]*; strong no change (the strong tier is never used). Reward gains were not significant.

**E3:** informative question choice beat random for 3 of 4 models.

**Found:** qwen3.5:9b scored 0.16 on GSM8K, against about 0.93 for the others. With thinking off and a prompt asking for "a single number", it replied with a bare guessed number (2–4 tokens). This is a prompt artefact; the items were kept as collected.

### 15.3 Router v2.1 (+ hard set; test 291 requests over 170 papers/items) — **current**
**Per-model quality on the hard set (all splits):**
| Source | llama3.2:3b | qwen3.5:9b | phi4:14b | gpt-oss:20b |
|---|---|---|---|---|
| FinQA | 0.40 | **0.77** | 0.65 | 0.62 |
| QuALITY | 0.23 | **0.54** | 0.51 | 0.46 |
| MMLU-Pro | 0.32 | 0.60 | **0.71** | 0.66 |
| MATH-500 | 0.53 | 0.81 | 0.87 | **0.93** |
| HumanEval | 0.59 | 0.82 | 0.82 | **0.95** |
| MBPP | 0.57 | 0.68 | 0.74 | **0.88** |

The models now differ by up to 0.4 and specialise: qwen leads on documents, phi4 on hard multiple choice, gpt-oss on maths and code.

**Judge means on free-form answers (gemma4):** qwen 0.69, gpt-oss 0.68, phi4 0.66, llama 0.58.

**Predicting answer quality (validation, 1,152 answers):**
| Predictor | Log loss | Brier | AUC |
|---|---|---|---|
| Router v2.1 | **0.613** | **0.172** | 0.665 |
| Per-model ridge | 0.617 | 0.174 | **0.670** |
| Difficulty-blind | 0.630 | 0.179 | 0.591 |

**E1 (same models):**
| Policy | Quality | Cost $/req | Local share | Reward | Regret |
|---|---|---|---|---|---|
| only local (gpt-oss:20b) | 0.689 | 0 | 100% | 0.741 | 0.086 |
| only cheap (qwen3.5:9b) | 0.633 | 0.00028 | 0% | 0.672 | 0.156 |
| only strong (phi4:14b) | 0.687 | 0.00829 | 0% | 0.511 | 0.317 |
| rules | 0.631 | 0.00122 | 0% | 0.660 | 0.168 |
| Router v1, server weights (frozen v3) | 0.671 | 0.00026 | 16% | 0.689 | 0.139 |
| Router v1 form, retrained on this data | 0.705 | 0.00015 | 44% | **0.759** | 0.069 |
| **Router v2.1** | **0.706** | 0.00019 | 37% | 0.729 | 0.098 |
| oracle (upper bound) | 0.791 | 0.00053 | 24% | 0.828 | 0 |

**Router v2.1 against the comparisons (paired, 95% CI):**
| Comparison | Δ reward | Δ quality |
|---|---|---|
| vs Router v1 server weights | **+0.041 [+0.010, +0.077]** | **+0.036 [+0.010, +0.064]** |
| vs Router v1 form retrained on the same data | −0.029 [−0.058, −0.005] | +0.001 [−0.016, +0.017] |
| Saving vs always-strong | 98% | quality +0.019 |

**Why the reward is lower than the retrained baseline's:** Router v2.1 sends 31% of hard questions to qwen (the baseline sends 3%). qwen is good when it finishes but hit the 2,048-token limit on 66 of its 600 hard answers, so the failure rate is 3.8% against 1.4%.

**E1 by question type (quality; share sent to the strong tier):**
| Policy | documents (117) | hard documents (50) | general (52) | hard (72) |
|---|---|---|---|---|
| only local | 0.605 | 0.560 | 0.844 | 0.806 |
| only cheap | 0.634 | 0.580 | 0.615 | 0.681 |
| only strong | 0.604 | 0.600 | 0.793 | 0.806 |
| Router v1 server weights | 0.635 | 0.580 | 0.786 | 0.708 |
| Router v1 form retrained | 0.638 | 0.580 | **0.858** | 0.792 |
| **Router v2.1** | 0.631 | **0.600** | 0.839 | **0.806** |
| oracle | 0.694 (1%) | 0.720 (2%) | 0.942 (4%) | 0.889 (6%) |

No router sends anything to the strong tier (0% everywhere).

**E2 (a never-seen model, llama3.2:3b, enters a tier):**
| Tier | Inherited weights (quality / reward) | v2.1 cold start | v2.1, 20 q | v2.1, 40 q | v2.1, 60 q | Router v1 full retrain |
|---|---|---|---|---|---|---|
| local (replaces gpt-oss) | 0.561 / 0.685 | 0.570 / 0.674 | 0.584 / 0.682 | 0.605 / 0.688 | **0.659 / 0.686** (Δq +0.098*) | 0.668 / 0.687 |
| cheap (replaces qwen) | 0.609 / 0.743 | 0.510 / 0.699 | 0.525 / 0.691 | 0.506 / 0.689 | **0.656 / 0.734** (Δq +0.047*) | 0.681 / 0.756 |
| strong (replaces phi4) | 0.705 / 0.759 | 0.710 / 0.739 | 0.710 / 0.739 | 0.710 / 0.739 | 0.710 / 0.739 | 0.705 / 0.759 |

- **What it shows:** with 60 questions, Router v2.1 recovers most of what a full retrain gets (+0.098 against +0.107 in the local tier), whereas Router v1 needs **every** answer from the new model to retrain.
- **Weak point:** with 20–40 questions, the cheap-tier swap got **worse** (quality −0.08 to −0.10, significant).
- **Reward:** the reward differences are not significant.

**E3 (test Brier score of a never-seen model's card; lower is better):**
| Held-out model | Prior | 5 q: informative / random | 10 q | 20 q | 40 q | 60 q | 100 q | All answers |
|---|---|---|---|---|---|---|---|---|
| gpt-oss:20b | 0.163 | **0.152** / 0.166 | 0.158 / 0.174 | 0.159 / 0.167 | 0.158 / 0.154 | 0.154 / 0.155 | 0.157 / 0.156 | 0.152 |
| phi4:14b | 0.163 | **0.153** / 0.169 | 0.157 / 0.163 | 0.160 / 0.168 | 0.157 / 0.157 | 0.154 / 0.157 | 0.163 / 0.160 | 0.153 |
| qwen3.5:9b | 0.193 | 0.195 / 0.200 | 0.194 / 0.200 | 0.196 / 0.199 | 0.196 / 0.199 | 0.197 / 0.197 | 0.202 / 0.198 | 0.198 |
| llama3.2:3b | 0.235 | 0.241 / **0.222** | 0.225 / 0.206 | 0.224 / 0.205 | 0.222 / 0.202 | 0.202 / 0.200 | 0.197 / 0.198 | 0.198 |

- **Similar models:** for models like the training ones, 5 informative questions are already as good as all answers.
- **A very different model (llama):** informative choice is worse than random below 60 questions, which explains the bad 20–40-question result in E2.
- **qwen:** no card beats the prior, because its automatically scored answers say little about its judged ones.

### 15.4 Privacy suite (200 cases)
| Measure | Regex only (laptop) | Full detectors (server: regex + Presidio + GLiNER) |
|---|---|---|
| Unauthorised cloud dispatches | 0 / 150 | **0 / 150** |
| Structured identifiers detected | 80 / 80 | 80 / 80 |
| Person names detected | **0 / 10** | **10 / 10** |
| Detector recall / precision | — | 1.000 / 0.865 |
| Harmless requests over-blocked | 3 / 50 | **14 / 50** |
| Runtime | — | 27 s (was 25+ min before GLiNER was loaded once) |

All 14 over-blocks are academic text with numbers. GLiNER labels token counts as card numbers, bounds as bank accounts and document counts as national IDs. Over-blocking keeps a request local, which is the safe direction.

**Open decision:** use only the checksum-validated regex for cards, IBAN, CNIC, phone and email, and keep the ML detectors for names and addresses only.

### 15.5 Summary across versions
| | Router v1 | Router v2.0 | Router v2.1 |
|---|---|---|---|
| Method | Per-tier ridge | Difficulty × ability cards | Same |
| Training answers | 1,035 (345 requests × 3 models) | 2,716 (train + val) | 4,628 (train + val) |
| Models | 3 (server) | 4 | 4 |
| Question types | QASPER | + general | + hard documents, maths, reasoning, code |
| Quality on its test set | 0.653 (116 req.) | 0.699 (169 req.) | **0.706** (291 req.) |
| vs the previous router (server weights) | — | +0.004 reward (n.s.) | **+0.041 reward\*** |
| New model in a tier | Inherits the old model's weights | 60 questions → +5.8 / +8.4 quality points* | 60 questions → **+9.8 / +4.7*** |
| Retraining needed for a new model | Yes (all answers) | No (calibration) | No (calibration) |

---

## 16. What we achieved (objectives status)

| Objective | Status | Evidence |
|---|---|---|
| O1 cost ≥ 20% lower than always-strong, quality bound > −0.05 | **Met with simulated prices**: 98% saving, quality +0.019 against always-strong (v2.1) | Section 15.3; needs real cloud prices to confirm |
| O2 online learning beats rules and frozen under drift | **Shown for Router v1**: LinUCB 0.735 vs frozen 0.625 under drift | Section 15.1; not yet repeated for Router v2 (E4) |
| O3 zero unauthorised dispatches | **Met**: 0 / 150 with all detectors | Section 15.4 |
| O4 audit without raw text; route details on every answer | **Met** (implemented and tested) | Audit table, route details, tests |
| O5 overhead < 500 ms; OpenAI-compatible API | **API met**; overhead logged per request (`routing_overhead_ms`), median not yet reported from real traffic | `/v1/chat/completions` tests |
| New: replace a tier's model without retraining | **Met**: Router v2.1 calibration recovers most of a full retrain with 60 questions | Section 15.3 E2 |

**Built:**
- the full gateway;
- privacy gate, audit and retention;
- RBAC with three roles;
- tier slots with org-only keys;
- seven routing policies (rules, frozen, epsilon-greedy, LinUCB, calibrated, calibrated UCB, LLM router);
- conversation context;
- documents with BM25;
- OCR: Tesseract on the CPU (run in the Kaggle demo) and Unlimited-OCR through vLLM (built, not run);
- Gemini free tier cheap and strong tiers for the demo (not yet run against the real API);
- the web interface and developer API;
- the complete evaluation and training tooling;
- a resumable Kaggle training pipeline;
- a sandboxed code grader;
- 258 automated tests;
- results folders with fingerprints for every run.

---

## 17. Limitations

1. **No real cloud model yet.** The cheap and strong tiers are local stand-ins with **simulated** prices and latency, so every cost figure is simulated.
2. **The "strong" stand-in is not the strongest model.** phi4:14b leads only MMLU-Pro; the free local gpt-oss:20b is better at maths and code. At $0.0083 per request (above C_ref $0.0075) no router uses it; even the oracle uses it on only 1–6% of requests. "Hard questions go to the strong model" needs a real strong cloud model.
3. **qwen3.5:9b truncation:** 66 of its 600 hard answers hit the 2,048-token limit (thinking off, step-by-step prompt) and count as failures.
4. **GSM8K prompt artefact** (qwen 0.16), kept as collected.
5. **The pre-dispatch cost estimate** uses half the output cap, overstating paid tiers' cost. It is the same for every router, so the comparison is fair, but it pushes all routers away from paid tiers.
6. **Judges, not humans:** quality on free-form answers comes from model judges (66% exact agreement between the two); the human ratings are pending.
7. **Test size:** 291 requests (72 hard, 50 hard-document), so intervals are wide for some comparisons.
8. **Calibration is unreliable for very different models** below 60 questions (E3).
9. **No pre-registered protocol document:** the design was fixed in code committed before the data. Later changes are reported as post hoc.
10. **A small label-free leak:** the embedding PCA (`features.json`) was fitted on the first QASPER workload's train split, which overlaps some new test papers. It uses no labels and is reported.
11. **Not run yet:** any cloud API (including the Gemini demo tiers), the Unlimited-OCR model, the LLM router with a real router model, Docker, PostgreSQL, the human ratings, E4/E5 and the ablations.
13. **The LLM router is not evaluated offline:** it has no E1 to E3 numbers; its choices are only seen in the demo.
12. **Single domain for documents** (NLP papers, stories, financial reports); English only.

---

## 18. Problems found and fixed

| Problem | Effect | Fix |
|---|---|---|
| GLiNER read "SmartRoute" in the gateway's system prompt as a person | Every request was confidential | The gateway's fixed prompt is not scanned; a caller's prompt is |
| GLiNER read "hello" as a PERSON | Greetings blocked from cloud | Filter for greetings, pronouns and forms of address, with tests |
| CNIC without dashes at the end of a sentence was missed | Possible leak | Regex fixed; found by the privacy suite |
| Privacy suite reloaded GLiNER per case | 25+ min | 27 s |
| Ordinary questions declined ("no excerpts") | Bad answers | Excerpt rules only when excerpts are attached |
| Ollama ignored `think`; reasoning used the output budget | Truncated answers | Think settings per family, reasoning overhead tokens |
| A model reloaded on almost every call | Inflated latency | `--by-model` collection with warm-up |
| `localhost` cost ~2.2 s per request on Windows | Slow | `127.0.0.1` |
| Word overlap misjudged answers | Wrong conclusion | Correctness judge, rubric v3 |
| C_ref default $0.002 | Strong tier never chosen | Calibrated $0.0075 from a pilot |
| Kaggle judge download failed after 5 h | Lost run | Preflight, state saved after every stage, resume from any input |
| Buffered output hid Kaggle progress for hours | Looked stuck | Unbuffered scripts (`python -u`) |
| QuALITY JSON split on U+2028 | Official release dropped | `split("\n")` |
| HumanEval full functions lost the prompt's imports | 12 / 80 correct answers graded wrong | Prompt runs before the model's code |
| Code exiting early could pass | False passes | Pass marker after the last test |
| FinQA numeric reference crashed collection | First hard run stopped | References stored as text; scorer tolerant; end-to-end collection test |
| Router v2 fallback said "not trained" when features mismatched | Misleading | Reason shown (e.g. "embeddings are off") |

---

## 19. Remaining and future work

**Before or around the FYP-I evaluation (7 Dec):**
- Activate Router v2.1 on the server (`activate_router_v2.py`) and calibrate the server's strong model (qwen3.6:27b).
- Prepare the demo and results slides.
- First real run of the Kaggle demo with the LLM router, Tesseract OCR and the Gemini tiers (`docs/demo_runbook.md`).
- Two raters fill the human rating sheet.
- Email the supervisor about the OCR scope change.

**FYP-II:**
- **Models and data:**
  - real cloud keys for cheap and strong, then recollect, retrain, and recalibrate C_ref;
  - EmbedLLM pre-training as an ablation;
  - multi-turn evaluation set.
- **Evaluation:**
  - E4 (quality drift during use) and E5 (everyday chat);
  - ablations (no retrieval features; difficulty only);
  - cost-versus-quality curves;
  - the LLM router in the offline evaluation;
  - kNN / MLP / matrix-factorisation baselines.
- **Routing improvements:**
  - per-model average output length in the cost estimate;
  - calibration that mixes random questions for unusual models;
  - escalation routing (local first, escalate when confidence is low);
  - model-profile starting cards (public benchmark scores as priors).
- **Privacy:**
  - the detector over-blocking decision;
  - mask-then-send with consent;
  - Urdu detection.
- **Deployment:**
  - Linux / WSL2 for Docker, PostgreSQL and the Unlimited-OCR model;
  - HTTPS, backups, monitoring;
  - Alembic migrations;
  - a shared rate limiter and cache for several workers;
  - a usability test with 5 students.

---

## 20. Timeline

**Project milestones:**

| Milestone | Date (2026) |
|---|---|
| Router v1 (baseline) | 10 Oct |
| Router v2.0 | 18 Oct |
| Router v2.1 | 1 Nov |
| LLM router | 20 Nov |
| FYP-I evaluation | 7 Dec |

Day-by-day progress is tracked in `PROGRESS.md`.

FYP-II runs January–May 2027 (Section 19).

---

## 21. Chart-ready data

Copy each block into a spreadsheet or plotting tool.

**Quality vs cost, E1 v2.1 (scatter; x = cost $/req, y = quality):**
```csv
policy,quality,cost_usd,reward
only local,0.689,0.00000,0.741
only cheap,0.633,0.00028,0.672
only strong,0.687,0.00829,0.511
rules,0.631,0.00122,0.660
Router v1 (server weights),0.671,0.00026,0.689
Router v1 form retrained,0.705,0.00015,0.759
Router v2.1,0.706,0.00019,0.729
oracle,0.791,0.00053,0.828
```

**Model specialisation (grouped bars; hard set):**
```csv
source,llama3.2:3b,qwen3.5:9b,phi4:14b,gpt-oss:20b
FinQA,0.40,0.77,0.65,0.62
QuALITY,0.23,0.54,0.51,0.46
MMLU-Pro,0.32,0.60,0.71,0.66
MATH-500,0.53,0.81,0.87,0.93
HumanEval,0.59,0.82,0.82,0.95
MBPP,0.57,0.68,0.74,0.88
```

**Model swap, local tier (line; x = calibration questions, y = quality):**
```csv
condition,questions,quality
inherited weights,0,0.561
cold start,0,0.570
calibrated,20,0.584
calibrated,40,0.605
calibrated,60,0.659
full refit,all,0.659
Router v1 full retrain,all,0.668
```

**Calibration curve, E3 (line; y = Brier, lower is better):**
```csv
model,n,informative,random
gpt-oss:20b,5,0.1522,0.1664
gpt-oss:20b,10,0.1577,0.1739
gpt-oss:20b,20,0.1587,0.1671
gpt-oss:20b,40,0.1580,0.1535
gpt-oss:20b,60,0.1538,0.1548
llama3.2:3b,5,0.2410,0.2222
llama3.2:3b,10,0.2252,0.2064
llama3.2:3b,20,0.2240,0.2048
llama3.2:3b,40,0.2215,0.2018
llama3.2:3b,60,0.2019,0.2004
phi4:14b,5,0.1532,0.1692
phi4:14b,10,0.1574,0.1625
phi4:14b,20,0.1604,0.1679
phi4:14b,40,0.1568,0.1574
phi4:14b,60,0.1539,0.1573
```

**Versions (bars):**
```csv
router,test_quality,test_requests
Router v1,0.653,116
Router v2.0,0.699,169
Router v2.1,0.706,291
```

**Privacy suite (bars):**
```csv
measure,regex_only,full_detectors
unauthorised_dispatches_of_150,0,0
names_detected_of_10,0,10
overblocked_of_50,3,14
```

**Judge grade distribution (r1, gemma4, 1,672 answers):**
```csv
grade,count
1,112
2,378
3,214
4,164
5,804
```

**Adaptation under drift (Router v1 stream experiment):**
```csv
learner,reward_after_drift
LinUCB,0.735
epsilon-greedy,0.694
frozen ridge,0.625
```

---

## 22. Diagrams (Mermaid)

Paste into any Mermaid renderer (mermaid.live, GitHub, Notion, Obsidian, draw.io's Mermaid import).

**22.1 System context**
```mermaid
flowchart LR
  U["User (browser)"] -->|"HTTPS, JWT"| SR["SmartRoute gateway"]
  D["Developer application"] -->|"/v1, sr- key"| SR
  A["Admin / Superadmin"] -->|"Settings"| SR
  SR --> L[("Local model: Ollama on GPU")]
  SR --> O[("OCR: Tesseract or vLLM, local")]
  SR --> RM[("Router model: qwen3:1.7b on Ollama")]
  SR -->|"only if permitted"| C1[("Cheap cloud model")]
  SR -->|"only if permitted"| C2[("Strong cloud model")]
  SR --> DB[("PostgreSQL / SQLite")]
```

**22.2 Request pipeline**
```mermaid
flowchart TD
  R["Request: chat or /v1"] --> CTX["Context: follow-up, history budget, summary"]
  CTX --> EV["Evidence: BM25 top 5 passages"]
  EV --> DET["Detect: regex, Presidio, GLiNER, labels"]
  DET --> DEC{"Decide cloud permission"}
  DEC -->|"confidential"| AUD["Audit row: hash and masked preview"]
  DEC --> ELIG["Eligibility filter: privacy, health, key, context, budget"]
  AUD --> ELIG
  ELIG -->|"none eligible"| REF["Refuse with reason (HTTP 403 on the API)"]
  ELIG --> POL["Routing policy: rules, Router v1, bandits, Router v2, LLM router"]
  POL --> FIN{"Final outbound check"}
  FIN -->|"blocked"| REF
  FIN --> DIS["Dispatch and stream the answer"]
  DIS -->|"fails"| RET["Mark unhealthy 60 s, retry once"]
  DIS --> LOG["Routing event and cost ledger"]
  LOG --> LEARN["Ratings to quality to reward; learners and cards update"]
```

**22.3 Cloud permission decision**
```mermaid
flowchart TD
  M{"Cloud master switch on?"} -->|"no"| LO["Local models only"]
  M -->|"yes"| LM{"Local-only chat or key?"}
  LM -->|"yes"| LO
  LM -->|"no"| S{"Confidential content?"}
  S -->|"no"| OK["Cloud allowed"]
  S -->|"yes"| P{"User permitted? (org default, allow, deny)"}
  P -->|"no"| LO
  P -->|"yes"| CS{"Consent for this message?"}
  CS -->|"no"| LO
  CS -->|"yes"| OK2["Cloud allowed, audited"]
```

**22.4 Router v2 model**
```mermaid
flowchart LR
  X["Request features: 19 plus 16 embedding dims"] --> STD["Standardise"]
  STD --> DIF["Difficulty d(x)"]
  STD --> SK["Skills s(x), k = 2"]
  CARD["Model card: abilities a_m, level b_m, uncertainty"] --> ETA
  SK --> ETA["a_m · s(x) + b_m - d(x)"]
  DIF --> ETA
  ETA --> SIG["sigmoid: predicted quality and its sd"]
  SIG --> UT["Utility: 0.5 Q + 0.3 cost term + 0.2 latency term"]
  UT --> FL{"Quality floor"}
  FL --> PICK["Chosen tier"]
```

**22.5 Calibration of a new model**
```mermaid
sequenceDiagram
  participant SA as Superadmin
  participant API as Gateway
  participant CB as Calibration bank
  participant M as New tier model
  SA->>API: Calibrate tier (cheap)
  API->>API: Card = prior (average model)
  loop batches of 10, up to 60 questions
    API->>CB: pick most informative questions (D-optimal)
    API->>M: ask (privacy rule applies)
    M-->>API: answers
    API->>API: auto-score, Bayesian update of the card
  end
  API-->>SA: card status = calibrated
```

**22.6 Training pipeline (Kaggle)**
```mermaid
flowchart LR
  D["data: QASPER, general, hard"] --> C1["collect r1: gpt-oss, qwen, phi4"]
  C1 --> C2["collect r2: llama3.2:3b"]
  C2 --> J["judge: gemma4 on all, mistral on 30%"]
  J --> G["grade code: sandboxed unit tests"]
  G --> T["train Router v2 and the calibration bank"]
  T --> E["evaluate E1 to E3"]
  E --> S["snapshot results"]
```

**22.7 Chat request sequence**
```mermaid
sequenceDiagram
  participant B as Browser
  participant G as Gateway
  participant P as Privacy gate
  participant R as Router
  participant M as Model
  B->>G: POST message (SSE)
  G->>P: assess all parts
  P-->>G: sensitive? decision, audit
  G->>R: eligible models + features
  R-->>G: chosen model + explanation
  G->>P: final check of exact payload
  G->>M: dispatch
  M-->>B: streamed tokens
  G-->>B: done + route details
```

**22.8 Tier card states**
```mermaid
stateDiagram-v2
  [*] --> Uncalibrated: new model in a tier
  [*] --> Trained: model in the training data
  Uncalibrated --> Calibrating: Calibrate pressed
  Calibrating --> Calibrated: questions answered
  Calibrating --> Uncalibrated: failed / cancelled
  Calibrating --> Calibrated: Stop pressed after 10 or more questions
  Trained --> Learning: ratings update the card
  Calibrated --> Learning: ratings update the card
```

**22.9 Deployment (target)**
```mermaid
flowchart TB
  subgraph Server["GPU server, Docker Compose"]
    FE["frontend: Next.js"] --> BE["backend: FastAPI"]
    BE --> PG[("postgres 16")]
    BE --> OL["ollama: local model, GPU"]
    BE --> OCR["ocr: vLLM Unlimited-OCR, GPU"]
  end
  Users["Users"] -->|"HTTPS"| FE
  Devs["Developer apps"] -->|"HTTPS /v1"| BE
  BE -->|"HTTPS, permitted only"| Cloud[("Cloud providers")]
```

**22.10 Entity relationships (main tables)**
```mermaid
erDiagram
  USERS ||--o{ CHAT_SESSIONS : owns
  CHAT_SESSIONS ||--o{ CHAT_MESSAGES : contains
  USERS ||--o{ DOCUMENTS : uploads
  DOCUMENTS ||--o{ DOCUMENT_CHUNKS : split_into
  USERS ||--o{ API_KEYS : creates
  USERS ||--o{ ROUTING_EVENTS : makes
  ROUTING_EVENTS ||--o{ ATTEMPTS : has
  ROUTING_EVENTS ||--o{ FEEDBACK : rated_by
  ROUTING_EVENTS ||--o| CONFIDENTIAL_EVENTS : audited_in
  ROUTING_EVENTS ||--o| EVENT_QUERY_FEATURES : has
  MODEL_ENTRIES ||--o| PROVIDER_CREDENTIALS : tier_key
  MODEL_ENTRIES ||--o{ MODEL_CARDS : identity
  POLICY_SETTINGS ||--o{ POLICY_CHANGES : history
  POLICY_STATES }o--|| POLICY_SETTINGS : active_learner
```

---

## 23. Artefact and file index

| What | Where | Commit / fingerprint |
|---|---|---|
| Baseline results (Router v1) | `results/2026-11-26_baseline_per_tier_ridge/` | code `b564724`, tag `baseline-per-tier-ridge` |
| Router v1 weights | `backend/artifacts/frozen_router_v3.json` (+ v1, v2) | SHA-256 `72c50237…` |
| Feature definitions | `backend/artifacts/features.json` | version `a38136b668fa`, SHA-256 `f1536d47…` |
| Router v2.0 results | `results/2026-11-29_router_v2/` | data `3df1465` |
| Router v2.1 (active) | `backend/artifacts/router_v2.json` | `v2-2026-11-30-83c41eca`, SHA-256 `5fcd45b1…` |
| Calibration bank | `backend/artifacts/calibration_bank.json` | 165 questions, SHA-256 `3a5ac4f3…` |
| Router v2.1 results | `results/2026-11-30_router_v2_hard/` | `bd766a3` |
| Evaluation code | `backend/app/evaluation/router_v2_eval.py` | first committed `11081ba` (before the data) |
| Training notebook | `kaggle/router_v2_training.ipynb` (generator `make_training_notebook.py`) | latest `25cebe4` |
| Plan and decisions | `docs/plan_router_v2.md`; remaining work in `PROGRESS.md` | — |
| Work log | `PROGRESS.md`; setup guide `SETUP.md`; context `CLAUDE.md` | — |
| Evaluation deck and jury demo | `FYP Prototypes/SmartRoute_FYP1_Final.pptx` (generator in `FYP Prototypes/source/`), `FYP Prototypes/SmartRoute_Jury_Demo.html` (offline, single file) | — |
| LLM router | `backend/app/core/routing/llm_router.py`, tests `backend/tests/test_llm_router.py` | — |
| Kaggle backend demo | `kaggle/smartroute_backend.ipynb`, run-sheet `docs/demo_runbook.md` | — |
| Human rating sheet | `backend/data/ratings_sheet.csv` (108 answers); key `ratings_key.json` must not be shown to raters | on the server |

---

## 24. Glossary

| Term | Meaning |
|---|---|
| Tier | One of three model slots: local, cheap, strong |
| Router v1 | Baseline: one ridge regressor per tier ("frozen v3" weights) |
| Router v2.0 / v2.1 | Difficulty × model-ability router; v2.1 adds the hard set |
| LLM router | Routing policy `llm`: a small local model reads a structured prompt and names one eligible model |
| Model card | A model's ability numbers and uncertainty in Router v2 |
| Calibration | Asking a new model 20–60 automatically scored questions to fit its card |
| Calibration bank | The validation questions used for calibration (165) |
| Quality floor | Minimum predicted quality for a model to be chosen while another clears it |
| Oracle | Hindsight-best model per request; an upper bound |
| Inherited weights | Router v1's tier weights kept after the tier's model changes |
| E1 / E2 / E3 | Same-models evaluation / model-swap evaluation / calibration curve |
| Clustered bootstrap | Confidence intervals resampling whole papers or documents |
| Brier score | Mean squared error of predicted probabilities (lower is better) |
| AUC | Probability a correct answer is ranked above a wrong one (0.5 = chance) |
| IRT | Item Response Theory: ability × difficulty models from psychometrics |
| D-optimal design | Choosing questions that shrink the card's uncertainty most |
| C_ref / L_ref | Reference cost ($0.0075) and latency (10 s) scaling the reward |
| Split reward mode | Learn quality; calculate cost and latency |
| Propensity | Probability with which a policy chose its action (for off-policy evaluation) |
| Fail closed | On doubt or error, block the cloud |
| Stand-in tier | A local model playing a cloud tier, with simulated price and latency |
