# SmartRoute

Privacy-constrained contextual-bandit routing for hybrid local and cloud LLMs. Final year project, FAST NUCES Karachi.

SmartRoute sits between an application and its language models. For each request it checks, on the local machine, whether the content is confidential, removes every model that is not allowed or cannot take the request, and then picks the best of the remaining models for quality, cost and speed. If no permitted model can answer, it refuses and says why.

## Two ways to use it

- **Chat interface.** Upload papers, ask questions, get summaries. Each answer shows which model wrote it, why, and what it cost.
- **Router API.** An OpenAI-compatible endpoint. A developer calls SmartRoute from their backend with a SmartRoute key; the models and provider keys behind it are the organisation's.

## Request flow

```
request
  -> local retrieval (BM25)            evidence from the user's documents
  -> confidentiality check             regex + Presidio + GLiNER, fails closed
  -> eligibility filter                privacy, credentials, health, context window, budget
  -> routing policy                    Router v2 (difficulty x model ability, default) | rules |
                                       Router v1 (frozen ridge, epsilon-greedy, LinUCB)
  -> final outbound check              re-checks the exact payload before a cloud call
  -> model                             local (Ollama) or cloud
  -> log, score, learn                 cost ledger, audit log, batched bandit update, model cards
```

Privacy is a filter in front of the router, never a term in its reward.

## Roles

| Role | Can do |
|---|---|
| superadmin | Privacy policy, who may send confidential content to cloud, the local, cheap and strong models and their provider keys, roles |
| admin | Manage ordinary users, view analytics and the confidential audit log |
| user | Chat, own documents, own SmartRoute API keys (no provider keys or models) |

## Repository layout

| Path | Contents |
|---|---|
| `backend/app/core` | Pipeline, privacy gate, routing policies, provider adapters |
| `backend/app/api` | REST endpoints, including the `/v1` router API |
| `backend/app/evaluation`, `backend/scripts` | Benchmark, privacy suite, analysis |
| `backend/artifacts` | Trained routers: `router_v2.json` (Router v2.1, active) and `calibration_bank.json`; `frozen_router_v1-3.json` (Router v1 baseline, v3 trained on judge correctness); `features.json` |
| `backend/tests` | 258 tests that need no model |
| `results/` | One folder per experiment run, with README, reports and raw answers |
| `kaggle/` | Router v2 training notebook; backend-on-Kaggle demo notebook |
| `docs/` | Project record (approach, stack, all results), report content (SRS, SDS, Final Report), Router v2 plan |
| `frontend` | Next.js web interface |
| `SETUP.md` | Downloads, server setup, experiment steps |
| `PROGRESS.md` | What is done, what is verified, what remains |

## Demo setup (laptop frontend, Kaggle backend)

See [SETUP_NEW_MACHINE.md](SETUP_NEW_MACHINE.md): the web interface on the laptop, the backend on Kaggle through a Cloudflare tunnel, and the cloud tiers set in Settings → Models.

## Quick start without any model

```bash
cd backend && python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
cp .env.example .env
.venv/Scripts/python -m uvicorn app.main:app --port 8000
```

```bash
cd frontend && npm install && npm run dev
```

Open http://localhost:3000 and sign in with the account from `backend/.env`. Three mock models stand in for the real ones.

For the GPU server and the experiments, follow [SETUP.md](SETUP.md).

## Status

The code is complete for the core scope and tested without models (258 tests).

- **26 November 2026:** it ran on the GPU server with three local Ollama models standing in for the local, cheap and strong tiers (cloud prices and latency simulated). That run covered the QASPER workload, 1,764 outcomes, a local correctness judge, Router v1 (frozen ridge) and the privacy suite with Presidio and GLiNER (0 unauthorised dispatches).
- **28–30 November:** Router v2 (question difficulty × model ability, calibration of new models) was trained on Kaggle on 5,792 graded answers from four models over eleven datasets. Router v2.1 is now the default router: it has the highest quality of any router on the held-out test set and beats Router v1's weights significantly (`results/2026-11-30_router_v2_hard`).
- **Not run yet:** cloud APIs, Docker, PostgreSQL, OCR and human ratings.

See [PROGRESS.md](PROGRESS.md) and [docs/SmartRoute_Project_Record.md](docs/SmartRoute_Project_Record.md).
