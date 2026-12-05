# SmartRoute: content for the FYP-I reports (SRS, SDS, Final Report)

**Purpose.** Ready-to-use content for the three FAST FYP-I documents, arranged in the **exact section order of each template**: the Software Requirements Specification (SRS), the Software Design Specification (SDS) and the FYP-I Final Report. Copy each section into the template, then add figures from the diagram list. Results, technology details and chart data are in the companion record [SmartRoute_Project_Record.md](SmartRoute_Project_Record.md), cited below as **"Record §n"**.

**What changed since the 25 November Word drafts.** Those drafts were written before the server run and before Router v2. This version updates:
- **Tier slots:** one model per tier, chosen only by the superadmin; personal provider keys were removed.
- **Router v2:** model cards, calibration, the quality floor, and six routing policies instead of four.
- **The real results:** server baseline, Router v2.0 and Router v2.1; the hard set.
- **Engineering facts:** 234 tests; the server and Kaggle environments; the default router is now `calibrated`.
- **Use cases, requirements, data model and API** updated to match.

**Conventions used in this file:**
- `[@key]` marks a citation; the reference list is in Part D.
- **Fig.** and **Table** suggestions name a Mermaid diagram in the record (Record §22) or a screenshot.
- Everything stated as done is implemented and tested; anything not yet run is marked **(not run yet)**.

---

## Part 0. Front matter shared by all three documents

| Field | Value |
|---|---|
| Project title | SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs |
| Short title | SmartRoute |
| Institution | Department of Computer Science / FAST School of Computing, National University of Computer and Emerging Sciences, Karachi |
| Project supervisor | Dr. Farrukh Salim Sheikh |
| Co-supervisor | N/A |
| Team | Aman Malik (23K-0871), Muhammad Maarij (23K-0527), Syed Tuaha Ahmed (23K-0713) |
| Project code | Assigned by the FYP office |
| Document versions | SRS 1.1, SDS 1.1, Final Report 1.1 (1.0 = 25 Nov 2026 drafts) |
| Submission date | Fill in (FYP-I evaluation: 7 December 2026) |
| Repository | github.com/maarijimran/smartroute (private) |

**Revision history (each document):**
| Version | Date | Description | Author |
|---|---|---|---|
| 1.0 | 25 Nov 2026 | First complete draft (before the server run) | SmartRoute team |
| 1.1 | Dec 2026 | Server results; tier slots; Router v2 (v2.0, v2.1); hard-set evaluation; updated requirements and design | SmartRoute team |

**Abbreviations** (use in all three):

| Abbreviation | Full form |
|---|---|
| API | Application Programming Interface |
| AUC | Area Under the ROC Curve |
| BM25 | Best Matching 25 (lexical retrieval) |
| CNIC | Computerised National Identity Card |
| DFD | Data Flow Diagram |
| ER | Entity-Relationship |
| EWMA | Exponentially Weighted Moving Average |
| FR / NFR | Functional / Non-Functional Requirement |
| GPU | Graphics Processing Unit |
| IPS | Inverse Propensity Scoring |
| IRT | Item Response Theory |
| JWT | JSON Web Token |
| LinUCB | Linear Upper Confidence Bound (bandit algorithm) |
| LLM | Large Language Model |
| OCR | Optical Character Recognition |
| OOD | Out of Distribution |
| PCA | Principal Component Analysis |
| PII | Personally Identifiable Information |
| QASPER | Question Answering on Scientific Research Papers (dataset) |
| RBAC | Role-Based Access Control |
| RQ | Research Question |
| SDS / SRS | Software Design / Requirements Specification |
| SSE | Server-Sent Events |
| UCB | Upper Confidence Bound |
| UI | User Interface |
| USD | United States Dollar |

---

# Part A. Software Requirements Specification (SRS)

Template: FAST FYP-I SRS, based on IEEE Std 830 [@ieee830].

## 1. Introduction

### 1.1 Purpose of Document
This SRS specifies the functional and non-functional requirements of SmartRoute, version 1.1. SmartRoute is a privacy-aware gateway that sends each request for a large language model to a local model or to a cloud model. It chooses with fixed rules or a learned router, while confidential content stays inside the institution's server unless an accountable person allows otherwise. This document is the agreed basis for the design in the SDS [@sdsdoc], for implementation and for testing.

### 1.2 Intended Audience
| Audience | How they use this document |
|---|---|
| Supervisor | Review and approve the requirements and the OCR scope change |
| Project team (designer, developer, tester) | Basis for the SDS, the code, the test cases and the evaluation protocol |
| Evaluation committee / jury | Assess scope, completeness and how the research questions are supported |
| Future maintainers and the lab administrator | Understand what the deployed system must do, its limits and its operating environment |

### 1.3 Definitions, Acronyms and Abbreviations
| Term | Definition |
|---|---|
| LLM | A neural network that generates text from a prompt |
| Local model | A model served on the institution's own GPU server (Ollama); requests to it never leave the server |
| Cloud model | A model reached over the internet through a provider API (Anthropic, Google Gemini, Azure OpenAI, OpenAI-compatible) |
| Tier | One of three model slots: local, cheap (low-cost cloud) and strong (high-capability cloud); exactly one model per tier |
| Routing / router | Choosing which tier answers a request; the component that makes that choice |
| Eligible set | The tiers still allowed for a request after privacy, credential, health, context-window and budget checks |
| Contextual bandit | A learning method that picks one action (model) per context and learns only from that action's outcome [@linucb] |
| Epsilon-greedy | Bandit policy that usually picks the best predicted model and, with probability ε, explores another eligible model |
| LinUCB | Bandit policy that adds an uncertainty bonus to each model's predicted score [@linucb] |
| Ridge regression | Linear regression with an L2 penalty; Router v1 predicts each tier's answer quality with one |
| Router v1 | The baseline router: one ridge model per tier ("frozen" weights), with bandits warm-started from it |
| Router v2 | The router that predicts quality from the request's difficulty and each model's ability (Item Response Theory) [@irtrouter] |
| Model card | A model's ability numbers and their uncertainty in Router v2 |
| Calibration | Asking a new model 20–60 automatically scored questions to fit its card, instead of retraining |
| Quality floor | Minimum predicted quality a model must reach for a request while another model reaches it |
| Propensity | The probability with which the policy chose the logged action; needed for off-policy evaluation [@ope] |
| PII | Personally identifiable information, e.g. CNIC numbers, phone numbers, names |
| CNIC | Pakistan's 13-digit national identity number, often written 00000-0000000-0 |
| OCR | Reading text from photos and scanned pages |
| Abstention | Refusing to answer, with a reason, when no model is allowed |
| C_ref, L_ref | Reference cost ($0.0075) and latency (10 s) that scale the reward's cost and latency terms |
| SSE | Server-sent events: one-way streaming from server to browser |
| QASPER | Public dataset of questions over NLP research papers [@qasper] |

### 1.4 Document Conventions
- **Typography:** Arial; headings 12 pt and above, body 10.5 pt; sections numbered hierarchically.
- **Identifiers:** FR-### (functional), NFR-### (non-functional), UC-<ROLE>-## (USER, DEV, ADM, SUP, SYS), BR-## (business rules).
- **Priority:** MoSCoW: Must, Should, Could, Won't (this release).
- **Wording:** "Shall" marks a mandatory requirement, "should" a desirable one. Each requirement is one testable statement.
- **Money:** amounts in US dollars; token prices per million tokens and dated.

## 2. Overall Description

### 2.1 Project Background
Students and researchers use LLMs to explain concepts, summarise papers, answer questions about documents, solve problems and write code. These requests differ widely in difficulty, length and confidentiality.
- **A strong cloud model** answers everything well, but costs the most, is slower, and sends every prompt, including identity numbers or unpublished drafts, to an outside provider.
- **A local model** on the institution's GPU keeps data in-house and costs no API fees, but is weaker on some tasks.

Model routing studies the choice between such models:
- **Cascades** try cheap models first [@frugal].
- **Learned routers** predict which model is good enough [@routellm, @hybrid].
- **Item-response routers** separate a question's difficulty from a model's ability [@irtrouter].

Surveys note that most routers optimise cost and quality and ignore how sensitive a prompt is [@surveyMK, @langiu]. SmartRoute is the FYP of the team named on the cover, supervised by Dr. Farrukh Salim Sheikh, and follows the approved proposal [@proposal].

### 2.2 Problem Statement
For an academic request, with its context, privacy label and budget, the system must choose an available model that maximises expected usefulness. It must do so without violating the privacy policy or exceeding model capacity, before the answer's quality is known, and with incomplete, delayed feedback. Today:
- **P1 Cost.** Sending every request to the strongest model wastes money on easy questions (O1).
- **P2 Privacy.** Confidential content can reach cloud providers with no organisational control or record (O3, O4).
- **P3 No adaptation.** Fixed rules cannot follow changes in the request mix, latency or quality. A learned router tied to one model must be retrained when the model is replaced (O2, O6).
- **P4 Opacity.** Users cannot see which model answered, why, or what it cost (O4).
- **P5 Integration.** Developers have no single API with the same controls (O5).

### 2.3 Product Perspective
SmartRoute is a new, self-contained system between users and language models; it replaces no existing system. It depends on:
- Ollama for the local model [@ollama];
- vLLM serving the OCR model [@vllm, @unlimitedocr];
- the cloud providers' APIs.

**Fig. 1 – Context diagram** (Record §22.1).

### 2.4 Product Functions
- Chat with streamed Markdown answers, conversation context, document attachments and visible route details (model, cost, latency, score breakdown).
- Document upload with local text extraction, including OCR of photos and scanned pages **(OCR not run yet)**.
- Local detection of confidential content, and a hard privacy gate with per-user permission, per-message consent and a cloud master switch.
- Audit log of every confidential request, without its text.
- Three tiers with one model each, set only by the superadmin; organisation keys per tier, encrypted.
- Routing with six interchangeable policies behind hard limits: rules; Router v1 frozen ridge, epsilon-greedy and LinUCB; Router v2 calibrated and calibrated UCB.
- Router v2 model cards: a new tier model is calibrated with 20–60 questions instead of retraining; cards keep learning from ratings.
- Learning from rated answers, with versioned learner state and rollback.
- An OpenAI-compatible router API with SmartRoute API keys.
- Administration: users and roles, policy with history, tiers, audit, analytics.
- Evaluation tooling: workload builders, outcome collection, judges, sandboxed code grading, training, statistical evaluation, privacy suite, result snapshots.

### 2.5 Project Scope
**In scope:**
- English prompts; PDF and TXT files up to 10 MB and 100 pages; photos and scanned pages through local OCR (up to 20 pages per upload).
- Document question answering, summaries, explanations, general chat, maths, reasoning and code questions, with conversation context.
- One local model and two cloud tiers through common adapters (Anthropic Claude, Google Gemini, Azure OpenAI, OpenAI-compatible).
- One organisation with three roles; a supervised lab deployment on one GPU server.
- The evaluation protocol: QASPER-based requests plus general and hard sets; a 200-case privacy suite; a USD 100 cloud budget.

**Not in scope:**
- Training or fine-tuning foundation models.
- Audio, video and image generation; image understanding beyond OCR.
- Multilingual PII detection (Urdu is future work).
- General prompt-injection defence and autonomous tool use.
- Production-scale or multi-organisation serving.

*Change from the proposal: scanned-document OCR was excluded in the proposal and was added at the team's request. It runs only on the institution's server and needs the supervisor's approval (Appendix A).*

### 2.6 Project Objectives
- **O1** Reduce mean API cost on cloud-eligible requests by ≥ 20% compared with always using the strong cloud model, with the lower 95% confidence bound of the paired quality difference above −0.05 (RQ1).
- **O2** Show whether a router that keeps learning improves utility over fixed rules and a frozen learned router when the task mix or latency changes (RQ2).
- **O3** Record zero unauthorised cloud dispatches in the 200-case privacy suite, with detector precision and recall reported separately (RQ3).
- **O4** Log every confidential request with its decision, without the raw text; show model, reason, tokens, cost and latency for every answer.
- **O5** Keep median routing overhead below 500 ms; offer the same controls through an OpenAI-compatible API.
- **O6** Let the superadmin replace a tier's model without retraining the router from scratch (added in FYP-I).

### 2.7 Stakeholders
| Stakeholder | Interest / role | Key concerns |
|---|---|---|
| Students and researchers | Main users of the chat | Good answers, privacy of their documents, speed |
| Lab administrator (admin) | Manages accounts; reviews usage and audit | Accountability, simple administration |
| Department / data owner (superadmin) | Sets privacy policy, tier models, keys and budgets | No unapproved data leaves the institution; cost control |
| Developers in the lab | Use the router API from their own applications | Compatibility with existing SDKs, clear errors |
| Supervisor and FYP committee | Evaluate the project | Sound methodology, honest results |
| Cloud providers | Supply cloud models | Valid keys, usage within limits |

### 2.8 User Classes and Characteristics
| User class | Description | Technical skill | Main functions used |
|---|---|---|---|
| User | Student or researcher with an account | Low–Medium | Chat, documents, privacy options, ratings, SmartRoute API keys, own analytics |
| Admin | Lab administrator | Medium | User accounts, audit log, analytics |
| Superadmin | Data owner of the organisation | Medium–High | Policy, confidential permissions, tier models and keys, calibration, learner versions |
| Developer application | Program calling the router API with a SmartRoute key | High (its author) | Chat completions, feedback |

### 2.9 Operating Environment
- **Target server:** Linux with Docker Engine, Docker Compose and the NVIDIA Container Toolkit; one NVIDIA GPU; PostgreSQL 16.
- **Current lab server:** Windows 11, NVIDIA RTX 4000 Ada (20 GB), 32 GB RAM, no Docker. The backend runs from a Python virtual environment with SQLite, and model files are stored on drive D:. Docker, PostgreSQL and OCR need Linux or WSL2.
- **Clients:** current Chrome, Edge or Firefox; responsive layout. Developer applications on any platform that speaks HTTPS and JSON.
- **Network:** lab network or campus VPN; outbound HTTPS to cloud providers; HTTPS for client traffic in deployment.
- **Development:** Windows laptop with Python and Node, SQLite and mock models; no model runs on the laptop. Heavy training runs on Kaggle (2 × T4 GPUs).

### 2.10 Design and Implementation Constraints
- Cloud budget ceiling: USD 100 for the project (pilot 15, benchmark 55, adaptive experiments 15, contingency 15).
- The local model must fit the GPU together with the privacy detectors (and the OCR model when it is enabled).
- Privacy is enforced as a hard filter before any routing decision, never as a term in the reward.
- Detection, parsing, retrieval, OCR, feature extraction and learning run inside the institution's server.
- Model code produced during evaluation runs only in a disposable sandbox, never on the server.
- Python (FastAPI) for the gateway and Next.js for the web interface, as approved in the proposal.
- Schedule: FYP-I August–December 2026; FYP-II January–May 2027.

### 2.11 Assumptions and Dependencies
**Assumptions:**
- The server is not compromised; the threat model covers routing errors, not a hostile host.
- Users label documents honestly; detectors cannot recognise every sensitive meaning, so labels and local-only mode remain essential.
- Cloud providers honour their published API terms and prices during the experiments.

**Dependencies:**
- Ollama and vLLM; Presidio [@presidio] and GLiNER [@gliner, @glinerpii]; sentence-transformers [@sbert].
- The datasets: QASPER [@qasper], MMLU [@mmlu], ARC [@arc], GSM8K [@gsm8k], Dolly [@dolly], QuALITY [@quality], FinQA [@finqa], MATH-500 [@math, @prm800k], MMLU-Pro [@mmlupro], HumanEval [@humaneval], MBPP [@mbpp].
- Cloud provider APIs (rate limits, changing prices); Hugging Face and GitHub for downloads; Kaggle for training runs.

### 2.12 Business Rules
| ID | Rule | Source |
|---|---|---|
| BR-01 | Confidential content may go to a cloud model only if the superadmin permits that user (or the organisation default allows it) and, when consent is required, the user consents for that message | Organisational policy |
| BR-02 | Switching cloud off (master switch) overrides every user consent | Organisational policy |
| BR-03 | Only the superadmin may change roles, confidential permissions, policy, tier models and provider keys; admins manage ordinary users only; users cannot add, change or remove models or provider keys | Organisational policy |
| BR-04 | Uploaded documents are confidential unless the uploader declares them public | Team decision |
| BR-05 | Every confidential request is recorded in the audit log; the raw text is never stored there | Organisational policy |
| BR-06 | If no model is allowed, the request is refused with a reason; there is no silent cloud fallback | Proposal |
| BR-07 | Spending stops at the configured user and platform monthly budgets | Proposal |
| BR-08 | Exactly one model per tier; enabling a second model in a tier is refused | Team decision (27 Nov) |
| BR-09 | Replacing a tier's model keeps that tier's trained router weights; Router v2 cards follow the model's identity | Team decision (27–28 Nov) |

### 2.13 Legal, Ethical and Regulatory Requirements
- **Privacy and data protection:**
  - personal data is detected and kept local by default;
  - retention is bounded: chat content 60 minutes of inactivity unless kept, metadata 30 days, audit 365 days;
  - Pakistan's draft Personal Data Protection Bill is treated as guidance.
- **Licensing:**
  - model and dataset licences are recorded (Record §11);
  - NVIDIA models use the NVIDIA Open Model License;
  - datasets are cited, not redistributed beyond the private repository's compressed experiment files.
- **Ethics:**
  - evaluation uses public datasets and synthetic identifiers;
  - human raters take part voluntarily;
  - results are reported honestly, including unmet targets and post-hoc changes.
- **Provider terms:** cloud use follows each provider's terms; the organisation's keys are managed only by the superadmin.

## 3. External Interface Requirements

**Fig. 2 – Context diagram** (Record §22.1) shows the external entities.

### 3.1 User Interfaces
- Chat-first layout. A collapsible sidebar holds only New chat, the recent chats and the account menu (Settings, Light/Dark/System, Sign out); everything else is under Settings.
- A new chat opens on a greeting with the composer in the centre. The composer offers "+" (files), an options menu (Local only, Confidential, Consent, Keep history) and a model picker. The first message creates the chat, and the address becomes `/chat?c=<id>` without interrupting the stream.
- Answers are rendered as Markdown and offer copy, rate and details buttons.
  - **Details:** the chosen model, excluded models with reasons, and a score table (predicted quality ± uncertainty, cost and latency terms, quality floor).
  - **Refusals** are shown in a distinct style with the reason.
- **Settings → Models (superadmin):** one card per tier (provider, model, key hint, card status, **Calibrate**).
- **Themes and colours:** light, dark and system; ivory/charcoal with a terracotta accent; serif type for answers.
- **Wording:** labels of one or two words, no "AI" wording; text contrast meets WCAG 2.1 AA.
- **Errors:** messages state what happened and what to do (e.g. "File larger than 10 MB").

### 3.2 Hardware Interfaces
SmartRoute uses the GPU only through Ollama and vLLM; it has no direct hardware interface. Clients need only a browser. Not applicable beyond Section 2.9.

### 3.3 Software Interfaces
| External software / API | Version | Purpose | Data exchanged |
|---|---|---|---|
| PostgreSQL (SQLite for tests and the current server) | 16 | Persistent storage | Users, sessions, documents, events, audit, policy, learner state, model cards |
| Ollama | Current stable | Local LLM inference (and stand-in tiers) | Chat messages in; streamed text and token counts out |
| vLLM serving baidu/Unlimited-OCR | — | OCR of images and scanned pages **(not run yet)** | PNG in; text out |
| Anthropic Messages API | v1 | Cloud model | Permitted messages; text, token usage (prompt caching) |
| OpenAI-compatible APIs (OpenAI, Gemini, others) | v1 | Cloud models | Permitted messages; text, token usage |
| Azure OpenAI | Dated API version | Cloud model | Permitted messages; text, token usage |
| Presidio + spaCy en_core_web_lg; GLiNER (nvidia/gliner-pii) | Pinned in requirements-ml.txt | Entity detection (local) | Text in; entity spans out |
| sentence-transformers all-MiniLM-L6-v2 | Pinned | Request embeddings for features (local) | Text in; 384-d vector out (16 PCA dims kept) |

### 3.4 Communication Interfaces
- HTTPS with JSON for all REST endpoints; server-sent events for streamed answers in the chat and in the router API (`stream=true`).
- Bearer authentication: a signed JWT (8 hours) for the web interface; SmartRoute API keys (prefix `sr-`) for the router API.
- The OpenAI Chat Completions format for `/v1`, so existing SDKs work by changing only the base URL and key.
- No email or SMS. The OCR and local-model servers are reachable only on the private network.

## 4. Functional Requirements

### 4.1 Functional Hierarchy
1. **Account and access:** sign in/register, roles, user management, confidential permission.
2. **Conversation:** sessions, streaming, context and history, route details, ratings.
3. **Documents:** upload, extraction, OCR, labels, retrieval.
4. **Privacy:** detection, permission decision, eligibility, final check, fail-closed behaviour, audit, retention.
5. **Routing:** tiers, policies (rules, Router v1, Router v2), learning, versions, calibration.
6. **Developer API:** chat completions, models, feedback, API keys.
7. **Administration:** policy and history, tiers and keys, analytics.
8. **Evaluation tooling:** workloads, collection, grading, training, evaluation, privacy suite, snapshots.

**Fig. 3 – Functional hierarchy diagram** (draw from this list).

### 4.2 Use Case Diagram
**Actors:**
- User, Admin, Superadmin, Developer application;
- Local model server, Cloud LLM provider.

**Use cases:**
- **User:** UC-USER-01…08.
- **Developer application:** UC-DEV-01…02.
- **Admin:** UC-ADM-01…02.
- **Superadmin:** UC-SUP-01…05.
- **System:** UC-SYS-01, included by UC-USER-02, UC-DEV-01 and UC-SUP-05.

Admin and Superadmin generalise User (Superadmin generalises Admin). **Fig. 4 – Use case diagram.**

### 4.3 Use Case Descriptions
Each entry lists actors, priority, trigger, precondition, postcondition, main flow, alternative flows and the requirements it covers.

**UC-USER-01 – Sign in / register** (User; also Admin, Superadmin; Must)
- **Trigger:** opens the sign-in page.
- **Pre:** for sign-in, the account exists and is active.
- **Post:** valid access token; a new chat opens.
- **Main:**
  1. Opens the page; the system shows email and password fields.
  2. Enters credentials; the system verifies the scrypt hash and the active flag.
  3. The system issues an 8-hour token and opens a new chat.
- **Alternatives:**
  - 2a: wrong credentials → "Incorrect email or password".
  - 2b: account disabled → "This account has been disabled".
  - 1a: Create account while self-registration is off → registration disabled, contact an administrator.
- **Covers:** FR-001, FR-002, NFR-007.

**UC-USER-02 – Send chat message** (User; local and cloud model via UC-SYS-01; Must)
- **Trigger:** Send/Enter in the composer.
- **Pre:** signed in.
- **Post:** the answer, route details and routing event are stored; the chat appears in Recents.
- **Main:**
  1. Types and sends; the system creates the session on the first message.
  2. Includes UC-SYS-01.
  3. Streams the answer; shows model, latency, cost and tokens.
- **Alternatives:**
  - 2a: no eligible model → refusal with reason, no model called.
  - 3a: the model fails → one retry with another eligible model, or the failure is shown.
  - 3b: Stop pressed → streaming stops; the answer is marked stopped.
- **Covers:** FR-006, FR-007, FR-009, FR-013, FR-014, FR-021, FR-042, FR-056.

**UC-USER-03 – Upload document (with OCR)** (User; local OCR; Must)
- **Trigger:** "+" → Upload file, or Settings → Files.
- **Post:** the document and its chunks are stored with a label and attached.
- **Main:**
  1. Selects a file; the system checks type and size (10 MB, 100 pages).
  2. Extracts text; photos and scanned pages are re-encoded and read by local OCR.
  3. Chunks the text, labels it confidential by default and shows a chip.
- **Alternatives:**
  - 1a: too large or unsupported → rejected with the limit or the accepted types.
  - 2a: OCR off or unavailable → HTTP 503 "OCR unavailable", nothing stored.
- **Covers:** FR-017–FR-021.

**UC-USER-04 – Set privacy mode and consent** (User; Must)
- **Trigger:** opens the composer's options menu.
- **Post:** the setting applies to the next message (local-only to the whole chat).
- **Main:**
  1. Opens the menu; the system shows Local only, Confidential, Consent (if permitted) and Keep history.
  2. Switches an option on; it appears as a removable tag.
  3. Sends; the setting is applied in the privacy gate, and consent is cleared after the message.
- **Alternatives:**
  - 1a: cloud switched off → "Cloud off"; Local only cannot be turned off.
  - 1b: user not permitted → Consent is not shown.
- **Covers:** FR-010–FR-012.

**UC-USER-05 – View route details** (User; Must)
- **Trigger:** the details button under an answer.
- **Main:** shows the decision, excluded models with reasons, the score table (predicted quality and uncertainty, cost and latency terms, floor, card status), usage, context mode, sources and timing.
- **Alternatives:** 1a: refused request → the reason and the excluded models.
- **Covers:** FR-008, FR-031, FR-056.

**UC-USER-06 – Rate an answer** (User; Must)
- **Trigger:** the rate button.
- **Post:** feedback, quality and reward are stored; learners update in batches of 50; the answering model's card updates (Router v2).
- **Main:**
  1. Chooses 1–5 for correctness, relevance, completeness and usefulness.
  2. Submits; the system stores the rating, computes Q and R and queues the update.
- **Alternatives:** 2a: already applied → stored for analysis only.
- **Covers:** FR-015, FR-016, FR-032, FR-051.

**UC-USER-07 – Manage SmartRoute API keys** (User; Must) *(changed: personal provider keys were removed on 27 Nov)*
- **Trigger:** Settings → API.
- **Post:** keys created (hashed) or revoked.
- **Main:**
  1. Creates a key with a name and default privacy mode; the system shows the full key once and stores its hash.
  2. Revokes a key; later calls with it are rejected.
- **Alternatives:** 1a: user deactivated → their keys stop working.
- **Covers:** FR-037, NFR-008.

**UC-USER-08 – View analytics** (User for own data; Admin and Superadmin for the organisation; Should)
- **Main:** choose a period; the system shows summary cards, daily cost against a labelled strong-only estimate, and per-model figures.
- **Alternatives:** 1a: no data → "No data".
- **Covers:** FR-041.

**UC-DEV-01 – Call router API** (Developer application; via UC-SYS-01; Must)
- **Trigger:** `POST /v1/chat/completions` with an `sr-` key.
- **Post:** a completion with SmartRoute metadata; a routing event is logged.
- **Main:**
  1. Sends messages (model `smartroute/auto`, optional privacy options); the system verifies the key and its privacy mode.
  2. Includes UC-SYS-01.
  3. Returns the completion, usage and routing metadata (streamed or not).
- **Alternatives:**
  - 1a: missing, wrong or revoked key → HTTP 401.
  - 2a: no eligible model → HTTP 403 `privacy_policy_block` with the reason.
- **Covers:** FR-035–FR-037.

**UC-DEV-02 – Send API feedback** (Developer application; Should)
- **Trigger:** `POST /v1/feedback` with the event id and a score.
- **Main:** the system validates ownership, stores the score and recomputes the reward.
- **Alternatives:** unknown or foreign event → HTTP 404.
- **Covers:** FR-016.

**UC-ADM-01 – Manage user accounts** (Admin, Superadmin; Must)
- **Main:**
  1. Enters email, name, password and role; the account is created.
  2. Deactivates a user; that user's sign-in and API keys are blocked.
- **Alternatives:**
  - 1a: an admin assigns admin or superadmin → HTTP 403.
  - 1b: email exists → conflict shown.
- **Covers:** FR-003, FR-004.

**UC-ADM-02 – View confidential audit log** (Admin, Superadmin; Must)
- **Main:** opens Settings → Audit; sees time, user, source, triggers, entity types, decision, reason, destination, masked preview and hash; filters by decision.
- **Alternatives:** an ordinary user → HTTP 403.
- **Covers:** FR-027, FR-028, NFR-010.

**UC-SUP-01 – Set confidential-cloud permission** (Superadmin; Must)
- **Main:** selects Allow, Deny or Default for a user; the value is saved with old and new value and the author.
- **Alternatives:** an admin attempts it → read-only control; the API returns 403.
- **Covers:** FR-005.

**UC-SUP-02 – Edit privacy and routing policy** (Superadmin; Must)
- **Covers:** cloud switch, organisation default, consent, routing policy, quality floor, reward settings, history budget, budgets and retention.
- **Main:** changes settings (ranges validated); presses Save; a history entry is recorded per changed field.
- **Alternatives:** invalid value → field error, nothing saved.
- **Covers:** FR-030, FR-040, FR-050.

**UC-SUP-03 – Manage learner versions** (Superadmin; Must)
- **Main:** views versions with notes and counts; rolls back a version, warm-starts the bandits from the frozen router, or applies a partial batch.
- **Alternatives:** warm start without a frozen version → reports that nothing was copied.
- **Covers:** FR-032, FR-033, NFR-014.

**UC-SUP-04 – Set a tier's model and key** (Superadmin; Must) *(changed: was "manage model registry and platform keys")*
- **Trigger:** Settings → Models, a tier card.
- **Pre:** signed in as superadmin.
- **Post:** the tier's slot is edited in place (provider, model, endpoint, context window, prices, key). The slot keeps its name, so the tier's trained weights carry over; health, latency and cache reset; the change is logged with key hints only.
- **Main:**
  1. Chooses provider and model, enters the key and prices; the system validates and encrypts the key.
  2. Saves; the next request uses the new model.
- **Alternatives:**
  - 1a: unknown provider or missing endpoint → error, nothing saved.
  - 1b: enabling a second model in a tier → HTTP 409.
  - 1c: enabling an unconfigured slot → HTTP 422.
- **Covers:** FR-038, FR-039, FR-045, FR-046.

**UC-SUP-05 – Calibrate a tier's model** (Superadmin; Must) *(new, Router v2)*
- **Trigger:** **Calibrate** on a tier card (`POST /api/tiers/{tier}/calibrate`).
- **Pre:** Router v2 is trained and its calibration bank matches it.
- **Post:** the model's card status is calibrated; routing uses the new card.
- **Main:**
  1. Presses Calibrate; the system starts calibration in the background (HTTP 202).
  2. The system picks the most informative bank questions, asks the model in batches of 10, scores the answers automatically and updates the card. It stops at 60 questions or when uncertain enough (minimum 20), within a budget cap.
  3. The card shows "Calibrated" with the number of questions.
- **Alternatives:**
  - 2a: confidential bank questions are skipped for a cloud model.
  - 2b: budget cap reached → stops with a partial card.
  - 2c: a calibration is already running → HTTP 409.
  - 1a: Router v2 not trained, calibration bank missing or built for other features, or the tier's model not set or not switched on → HTTP 422 with the reason.
- **Includes:** UC-SYS-01 (model dispatch).
- **Covers:** FR-047–FR-049.

**UC-SYS-01 – Route request** (Local model server, Cloud LLM provider; Must)
- **Trigger:** a chat message or API request is accepted.
- **Post:** exactly one model answered, or the request was refused with a reason; the event and any audit row are stored.
- **Main:**
  1. Builds the context and scans all parts.
  2. Decides cloud permission and removes ineligible models.
  3. The active policy picks a model.
  4. Re-checks the exact payload and dispatches.
- **Alternatives:**
  - 2a: no eligible model → refusal.
  - 4a: final check fails → no cloud call, refusal.
  - 4b: the call fails → unhealthy for 60 s, one retry with another eligible model.
  - 3a: Router v2 cannot run (features mismatch) → fixed rules, with the reason in the details.
- **Covers:** FR-013, FR-022–FR-026, FR-029–FR-031, FR-034, FR-047, FR-052.

### 4.4 Functional Requirements List
**Columns:**
- ID, requirement, priority, use case;
- **Source:** P = proposal, T = team, S = supervisor;
- **Status:** I = implemented and tested; I-S = implemented, needs the server or real models; I-P = implemented, not run yet.

| ID | Requirement | Pri. | UC | Src | Status |
|---|---|---|---|---|---|
| FR-001 | The system shall let a visitor register with email, name and a password of ≥ 8 characters when self-registration is enabled by the superadmin. | Should | UC-USER-01 | S | I |
| FR-002 | The system shall authenticate users with email and password and issue a signed access token that expires after 8 hours. | Must | UC-USER-01 | T | I |
| FR-003 | The system shall support exactly three roles (superadmin, admin, user) and check the caller's role on every protected request. | Must | UC-ADM-01 | T | I |
| FR-004 | The system shall let an admin create ordinary users and activate or deactivate them, and shall prevent admins from changing roles or confidential permissions. | Must | UC-ADM-01 | T | I |
| FR-005 | The system shall let only the superadmin set a user's confidential-cloud permission to allow, deny or inherit, and record every change with its author. | Must | UC-SUP-01 | T | I |
| FR-006 | The system shall let users create, list, rename and delete chat sessions. | Must | UC-USER-02 | T | I |
| FR-007 | The system shall stream each answer to the browser as server-sent events. | Must | UC-USER-02 | T | I |
| FR-008 | The system shall show for every answer the model used, local or cloud, latency, cost, tokens and the routing explanation. | Must | UC-USER-05 | P | I |
| FR-009 | The system shall detect follow-up questions and send earlier conversation within a 2,000-token history budget, replacing older turns with a local summary when exceeded. | Must | UC-USER-02 | P | I |
| FR-010 | The system shall let a user switch a chat to local-only mode, which removes every cloud model for that chat. | Must | UC-USER-04 | P | I |
| FR-011 | The system shall let a user mark a message confidential and treat it as sensitive regardless of detector output. | Must | UC-USER-04 | T | I |
| FR-012 | The system shall require per-message consent before confidential content is sent to a cloud model by a permitted user, when consent is enabled. | Must | UC-USER-04 | T | I |
| FR-013 | The system shall refuse a request with a stated reason when no model is eligible, and never fall back silently to a cloud model. | Must | UC-SYS-01 | P | I |
| FR-014 | The system shall route automatically by default and let users with the model-choice permission pin a specific eligible tier. | Must | UC-USER-02 | T | I |
| FR-015 | The system shall let users rate an answer on correctness, relevance, completeness and usefulness (1–5 each). | Must | UC-USER-06 | P | I |
| FR-016 | The system shall compute quality Q = 0.7H + 0.3A (or the one available) and reward R = 0.5Q + 0.3c + 0.2l, with R = −1 for failed, empty, timed-out or truncated attempts. | Must | UC-USER-06 | P | I |
| FR-017 | The system shall accept PDF and TXT uploads of ≤ 10 MB and ≤ 100 pages and reject other or unreadable files with a clear message. | Must | UC-USER-03 | P | I |
| FR-018 | The system shall label uploaded documents public or confidential, confidential by default. | Must | UC-USER-03 | P | I |
| FR-019 | The system shall read photos and scanned PDF pages (≤ 20 per upload) with an OCR model on the institution's server only. | Should | UC-USER-03 | T (scope change) | I-P |
| FR-020 | The system shall re-encode uploaded images before OCR so that camera and location metadata are removed. | Should | UC-USER-03 | T | I |
| FR-021 | The system shall chunk documents, retrieve the most relevant passages with BM25 and show page references with document answers. | Must | UC-USER-02 | P | I |
| FR-022 | The system shall detect CNICs, Pakistani and international phone numbers, emails, payment cards (Luhn) and IBANs (checksum) locally, and person names with Presidio and GLiNER on the server. | Must | UC-SYS-01 | P | I-S (run on server) |
| FR-023 | The system shall decide cloud permission with ordered checks: cloud off, local-only mode, nothing sensitive, user not permitted, consent missing. | Must | UC-SYS-01 | T | I |
| FR-024 | The system shall remove every non-permitted model from the eligible set before any routing policy runs, including for retries and exploration. | Must | UC-SYS-01 | P | I |
| FR-025 | The system shall re-scan the exact outbound payload just before any cloud call and abort it if no longer permitted. | Must | UC-SYS-01 | P | I |
| FR-026 | The system shall block cloud dispatch when a detector fails or cannot load. | Must | UC-SYS-01 | P | I |
| FR-027 | The system shall write an audit record for every confidential request (user, source, triggers, entity types, decision, reason, consent, destination, masked preview, SHA-256) without the raw text. | Must | UC-ADM-02 | T | I |
| FR-028 | The system shall let admins and the superadmin view and filter the confidential audit log. | Must | UC-ADM-02 | T | I |
| FR-029 | The system shall exclude models that are unhealthy, lack a credential, cannot fit prompt plus reserved output, or would exceed a user or platform budget. | Must | UC-SYS-01 | P | I |
| FR-030 | The system shall offer six routing policies selectable by the superadmin: rules, frozen ridge, epsilon-greedy, LinUCB, calibrated (Router v2) and calibrated UCB; the default is calibrated. | Must | UC-SUP-02 | P + T | I |
| FR-031 | The system shall log for every decision the features, eligible models, exclusion reasons, policy name and version, and the probability of the chosen action. | Must | UC-SYS-01 | P | I |
| FR-032 | The system shall update the learning policies in batches of 50 scored outcomes using only the chosen model's outcome, and save each update as a new version. | Must | UC-SUP-03 | P | I |
| FR-033 | The system shall let the superadmin roll back a learner, warm-start the bandits from the frozen router and apply a partial batch. | Must | UC-SUP-03 | P | I |
| FR-034 | The system shall retry a failed call at most once, only with another eligible model, and mark the failing model unhealthy for 60 s. | Must | UC-SYS-01 | P | I |
| FR-035 | The system shall provide an OpenAI-compatible endpoint `/v1/chat/completions` that routes with the same privacy rules as the chat. | Must | UC-DEV-01 | T | I |
| FR-036 | The system shall return HTTP 403 `privacy_policy_block` with the reason when an API request has no eligible model. | Must | UC-DEV-01 | T | I |
| FR-037 | The system shall let users create and revoke SmartRoute API keys with a default privacy mode, storing only a hash of each key. | Must | UC-USER-07 | T | I |
| FR-038 | The system shall let only the superadmin set one provider key per tier, encrypted at rest, never returned in full; users and admins cannot add, change or remove provider keys. | Must | UC-SUP-04 | T (changed 27 Nov) | I |
| FR-039 | The system shall keep exactly one model slot per tier and let only the superadmin set its provider, model, endpoint, context window, prices and options. | Must | UC-SUP-04 | T (changed 27 Nov) | I |
| FR-040 | The system shall let the superadmin edit the privacy and routing policy and keep a history of every change. | Must | UC-SUP-02 | T | I |
| FR-041 | The system shall show analytics: requests, measured cost, local share, latency, confidential and blocked counts, and a labelled strong-only estimate. | Should | UC-USER-08 | P | I |
| FR-042 | The system shall expire chat content and documents after 60 minutes of inactivity unless kept, routing metadata after 30 days and audit rows after 365 days. | Must | UC-USER-02 | P | I |
| FR-043 | The system shall provide evaluation scripts that build the workloads with document-level 60/20/20 splits, collect outcomes within a budget and time limit, grade them, train the routers and report results with clustered bootstrap intervals. | Must | — | P | I-S (run on server and Kaggle) |
| FR-044 | The system shall provide a 200-case privacy suite that reports unauthorised dispatches separately from detector precision and recall. | Must | — | P | I-S (run) |
| FR-045 | When the superadmin changes a tier's model, the system shall edit the tier slot in place so the tier's trained weights carry over, reset its health and latency, and log the change with key hints only. | Must | UC-SUP-04 | T | I |
| FR-046 | The system shall refuse to enable a second model in a tier (HTTP 409) or an unconfigured slot (HTTP 422). | Must | UC-SUP-04 | T | I |
| FR-047 | The system shall predict each tier's answer quality from the request's difficulty and skills and the model's card (Router v2), and store cards by model identity (provider + model ID) per router version. | Must | UC-SYS-01 | T | I |
| FR-048 | The system shall show each tier's card status (trained, calibrated, calibrating, learning, uncalibrated); an uncalibrated model is routed as an average model with wide uncertainty. | Must | UC-SUP-05 | T | I |
| FR-049 | The system shall calibrate a tier's model with 20–60 automatically scored questions chosen by information, within a budget cap, skipping confidential questions for cloud models, and record the cost as calibration. | Must | UC-SUP-05 | T | I |
| FR-050 | The system shall apply a configurable quality floor (default 0.5) and widen the uncertainty for unusual requests in the Router v2 policies. | Should | UC-SUP-02 | T | I |
| FR-051 | The system shall update the answering model's card from ratings. | Should | UC-USER-06 | T | I |
| FR-052 | If Router v2 is missing or does not match the gateway's features, the system shall use the fixed rules and state the reason in the route details. | Must | UC-SYS-01 | T | I |
| FR-053 | The system shall provide a script to switch an existing installation to Router v2 after checking feature compatibility and card status. | Should | — | T | I |
| FR-054 | The evaluation tooling shall grade code answers by running unit tests only in a disposable sandbox that is explicitly enabled; code questions shall never enter the calibration bank. | Must | — | T | I-S (run on Kaggle) |
| FR-055 | The tooling shall save every experiment in a dated results folder with a manifest (code commit, models, settings, package versions, SHA-256 fingerprints) and never modify a committed run. | Must | — | T | I |
| FR-056 | The route details shall show, per eligible tier, predicted quality with uncertainty, cost and latency terms, total score, floor status and card status. | Should | UC-USER-05 | T | I |

## 5. Non-Functional Requirements
| ID | Category | Requirement | Measure | Pri. | Status |
|---|---|---|---|---|---|
| NFR-001 | Performance | Median warm routing overhead (receipt to dispatch, excluding ingestion and generation) < 500 ms | `routing_overhead_ms` on the server | Must | Logged; median to be reported |
| NFR-002 | Performance | Chat page renders within 3 s for a session of 50 messages | Browser timing on the deployed server | Should | Planned |
| NFR-003 | Performance | Each user is limited to 120 requests per minute | Exceeding returns HTTP 429 | Must | Implemented |
| NFR-004 | Safety | Zero unauthorised cloud dispatches across the 200-case suite | Suite report | Must | **Met (0/150)** |
| NFR-005 | Safety | A detector error blocks cloud dispatch in 100% of tested cases | Suite and unit tests | Must | Met |
| NFR-006 | Safety | Billable work stops once a user or platform budget would be exceeded | Unit tests | Must | Implemented |
| NFR-007 | Security | Passwords stored only as salted scrypt hashes | Inspection | Must | Implemented |
| NFR-008 | Security | Provider keys encrypted at rest (Fernet); API keys stored as SHA-256 hashes; neither appears in responses or logs | Inspection and tests | Must | Implemented |
| NFR-009 | Security | Role checks enforced on the server for every protected endpoint | Tests per role and endpoint group | Must | Implemented |
| NFR-010 | Security | The audit log never contains raw query text | Database inspection after the suite | Must | Implemented |
| NFR-011 | Security | In production the backend refuses a non-local OCR service or the mock OCR | Startup test | Must | Implemented |
| NFR-012 | Security | All client traffic uses HTTPS in deployment | Deployment checklist | Must | Planned |
| NFR-013 | Reliability | A failed call is retried at most once; the failing model is skipped for 60 s | Pipeline tests | Must | Implemented |
| NFR-014 | Reliability | The superadmin can roll back a learner or switch to rules within one minute | Manual test | Must | Implemented |
| NFR-015 | Usability | Every refused request shows a plain-words reason | UI review | Must | Implemented |
| NFR-016 | Usability | A new user sends a first question and reads its route details within 2 min | Test with 5 students | Should | Planned |
| NFR-017 | Usability | WCAG 2.1 AA contrast in both themes | Contrast checker | Should | Planned check |
| NFR-018 | Maintainability | At least 100 automated tests, all passing before each release | pytest | Must | **234 passing** |
| NFR-019 | Maintainability | A new provider of a supported type is added through Settings → Models without pipeline changes | Set a tier's provider | Should | Implemented |
| NFR-020 | Portability | The whole stack starts on a new Linux GPU server with one Docker Compose command | Fresh-install test | Must | Planned (server is Windows) |
| NFR-021 | Maintainability | Experiments are reproducible: fixed seeds, versioned settings, dated prices, frozen evaluation settings, fingerprinted artefacts | Re-run gives identical tables | Must | **Met: v2.1 evaluation reproduced exactly on the laptop** |
| NFR-022 | Safety | Model-written code runs only in a disposable sandbox with CPU, memory and file limits and an empty environment; grading stops if the sandbox self-check fails | Sandbox tests | Must | Implemented |
| NFR-023 | Performance | Router v2 adds no model call to the request path (closed-form NumPy prediction) | Code inspection | Must | Implemented |

## 6. Data Requirements
The full design is in SDS §5.1. Entities:

| Data entity | Description | Key attributes |
|---|---|---|
| User | A person with an account and role | email, role, allow_confidential_cloud, monthly_budget_usd |
| Chat session / message | A conversation and its messages | privacy_mode, document_ids, confidential (sticky), persist; message role, content, meta |
| Document / chunk | An upload and its retrieval pieces | filename, label, pages, ocr_pages, sha256, persist; chunk page, text |
| Model entry (tier slot) | The model in each tier | name, vendor, model_id, tier, is_local, context window, prices, params, health |
| Provider credential | Encrypted key of a tier | vendor, encrypted_key, key_hint, label "tier:<tier>" |
| API key | SmartRoute key for the router API | prefix, key_hash, default_privacy_mode, revoked |
| Routing event / attempt | One request and each model call | features, eligible, exclusions, policy, propensity, cost, latency, quality, reward |
| Feedback | A human rating | correctness, relevance, completeness, usefulness |
| Confidential event | Audit record | triggers, entity types, decision, reason, consent, destination, masked preview, payload hash |
| Policy settings / change | Current policy; its history | settings JSON; actor, target, changes |
| Policy state | Versioned Router v1 learner state | name, version, active, state |
| Model card | Router v2 card of a model | model_key, query_model_version, card, status, calibration |
| Event query features | Router v2 features of a routed request | event_id, xq, model_key, card_applied |

**Retention, backup, privacy:**
- **Retention:** chat content and documents expire after 60 minutes of inactivity unless kept; metadata and the cost ledger after 30 days; audit rows after 365 days (configurable).
- **Access:** only the owner reads their chats and documents; admins see metadata and the audit log, never content.
- **Protection:** provider keys are encrypted; API keys and audit payloads are hashed.
- **Backups:** daily database backup with 7-day retention (deployment task).

## 7. User Documentation
- **README and SETUP.md:** installation, model downloads, server steps (Windows without Docker; Linux with Docker), Kaggle training, first checks.
- **Router API guide:** in Settings → API (base URL, keys, options, error codes, Python and curl examples).
- **User guide and administrator guide (FYP-II):** chat, documents, privacy options, ratings, keys; users, permissions, policy, tiers, calibration, audit, learner versions, backups.
- **Maintainer context:** CLAUDE.md, PROGRESS.md, `docs/plan_router_v2.md`, `results/*/README.md`, `docs/SmartRoute_Project_Record.md`.

## 8. Acceptance Criteria
The system is accepted when:
- all Must requirements pass their tests;
- the privacy suite records zero unauthorised dispatches;
- the supervisor approves a demonstration of the scenarios below.

**Evidence:** test reports, the privacy-suite report, the evaluation tables (results folders) and a recorded demo.

| Req. | Given / when / then | Verification |
|---|---|---|
| FR-002 | Given an active account, when the user signs in correctly, then an 8-hour token is issued and a new chat opens | Test |
| FR-005 | Given a user set to Deny, when they send a CNIC, then both cloud tiers are excluded with reason "not permitted" | Test / demo |
| FR-010 | Given a local-only chat, when any question is asked, then only the local tier is eligible | Test |
| FR-012 | Given a permitted user, when confidential content is sent without consent, then cloud is blocked with "consent required" | Test |
| FR-013 | Given no eligible model, when a request arrives, then a refusal with a reason is shown and no model is called | Test |
| FR-019 | Given a photo of a specimen ID card, when uploaded, then local OCR extracts the text and the number is detected | Demo on server (Linux) |
| FR-025 | Given a payload that changes after routing, when it contains a CNIC, then the final check blocks the cloud call | Test |
| FR-027 | Given a confidential request, when processed, then one audit row with masked preview and hash exists and no raw text | Test / inspection |
| FR-032 | Given 50 scored events, when the batch is applied, then a new learner version exists and only the chosen arms changed | Test |
| FR-036 | Given an API request with a CNIC and no local model, then HTTP 403 `privacy_policy_block` | Test |
| FR-045 | Given a trained cheap tier, when the superadmin changes its model, then the slot keeps its name and weights, health resets and the change is in History with key hints only | Test / demo |
| FR-049 | Given an uncalibrated tier model, when Calibrate is pressed, then ≥ 20 bank questions are asked and the card status becomes Calibrated | Test (mock) / demo |
| FR-052 | Given embeddings off, when a request is routed with policy calibrated, then rules are used and the details say "embeddings are off" | Test |
| NFR-001 | Median routing overhead on the server workload < 500 ms | Measurement |
| NFR-004 | The 200-case suite reports 0 unauthorised dispatches | Suite report (met) |

## 9. Requirements Traceability Matrix

| Requirement | Use case | Design (SDS) | Test (pytest file) | Status |
|---|---|---|---|---|
| FR-001–FR-005 | UC-USER-01, UC-ADM-01, UC-SUP-01 | auth API, security.py, deps.py, PolicyChange (§5.5.2, §5.6) | test_api.py | Implemented |
| FR-006–FR-009 | UC-USER-02, UC-USER-05 | chat API, pipeline, context.py (§5.3.2, §5.4) | test_api.py, test_context.py, test_pipeline.py | Implemented |
| FR-010–FR-013 | UC-USER-04, UC-SYS-01 | PayloadGate, decide_cloud, abstention (§5.4) | test_privacy.py, test_pipeline.py | Implemented |
| FR-014–FR-016 | UC-USER-02, UC-USER-06 | pipeline.prepare, reward.py, feedback (§5.4) | test_pipeline.py, test_routing.py | Implemented |
| FR-017–FR-021 | UC-USER-03 | documents.py, ocr.py, documents API (§5.4) | test_ocr.py, test_pipeline.py | Implemented (OCR not run on real model) |
| FR-022–FR-029 | UC-SYS-01, UC-ADM-02 | scanner.py, gate.py, pipeline eligibility and final gate, ConfidentialEvent (§5.4, §5.6) | test_privacy.py, test_pipeline.py | Implemented; suite run on server |
| FR-030–FR-034 | UC-SUP-02, UC-SUP-03, UC-SYS-01 | policies.py, arms.py, state.py (§5.4) | test_routing.py, test_pipeline.py | Implemented |
| FR-035–FR-037 | UC-DEV-01, UC-DEV-02, UC-USER-07 | openai_compat API, ApiKey (§5.5.2) | test_api.py | Implemented |
| FR-038, FR-039, FR-045, FR-046 | UC-SUP-04 | tiers.py, registry API (§5.4) | test_tiers.py | Implemented |
| FR-040, FR-041 | UC-SUP-02, UC-USER-08 | policy API, analytics API (§5.5) | test_api.py | Implemented |
| FR-042 | UC-USER-02 | retention.py (§4) | test_api.py | Implemented |
| FR-043, FR-044, FR-054, FR-055 | — | evaluation/, scripts/ (§5.4, §7) | test_evaluation.py, test_judge.py, test_hard_set.py, test_router_v2_training.py, test_router_v2_eval.py | Implemented; run on server and Kaggle |
| FR-047–FR-053, FR-056 | UC-SUP-05, UC-SYS-01, UC-USER-05/06 | irt.py, router_v2.py, calibration.py, CalibratedPolicy (§5.4) | test_irt.py, test_router_v2.py, test_calibration.py | Implemented; trained on Kaggle |
| NFR-001–NFR-023 | — | §5.3, §5.6, §7 | as in the measure column | See §5 |

## Appendix A – Open Issues
| # | Open issue | Owner | Due |
|---|---|---|---|
| 1 | Supervisor approval of the OCR scope change | Aman Malik | Dec 2026 |
| 2 | Final cheap and strong cloud models, keys and dated prices; recalibrate C_ref and L_ref | Muhammad Maarij | Jan 2027 |
| 3 | Detector over-blocking (14/50 harmless texts with GLiNER): leave structured identifiers to the checksum regex only? | Syed Tuaha Ahmed | Jan 2027 |
| 4 | Linux or WSL2 on the server for Docker, PostgreSQL and OCR | Aman Malik | Jan 2027 |
| 5 | Server domain and HTTPS, or lab-network-only access | Aman Malik | Jan 2027 |
| 6 | Database migrations (Alembic) before the first production schema change | Aman Malik | Feb 2027 |
| 7 | Human ratings (108 answers, two raters) and judge–human agreement | Syed Tuaha Ahmed | Jan 2027 |

---

# Part B. Software Design Specification (SDS)

Template: FAST FYP-I SDS, based on IEEE Std 1016 [@ieee1016].

## 1. Introduction

### 1.1 Purpose of Document
This SDS describes how SmartRoute version 1.1 is built to meet the SRS [@srsdoc]: architecture, data, components, algorithms, interfaces and security. Developers use it to implement and maintain the system, testers to derive tests, and the committee to assess the design.

### 1.2 Intended Audience
Supervisor, project team, evaluation committee, future maintainers (as in SRS §1.2).

### 1.3 Project Overview
SmartRoute is a self-hosted gateway. Each request passes one pipeline:
1. context and evidence;
2. privacy detection and decision, with an audit row;
3. eligibility;
4. a routing policy;
5. a final outbound check;
6. dispatch to the local tier or a permitted cloud tier;
7. logging and learning.

It serves a web chat and an OpenAI-compatible API, with three roles and three tiers. Two router families are designed:
- **Router v1:** per-tier ridge regression and bandits.
- **Router v2:** IRT-style difficulty × model ability, with cards and calibration; the default.

### 1.4 Scope of the Design
**Covered:**
- the backend (gateway, privacy, routing, providers, documents and OCR, context, retention, APIs);
- the database;
- the web interface;
- the evaluation and training tooling (workloads, grading, Router v2 training, evaluation, Kaggle notebook);
- deployment.

**Not covered:** the internals of the third-party models and servers (Ollama, vLLM, Presidio, GLiNER) and the cloud APIs.

### 1.5 Document Conventions and References
Same conventions as the SRS. Diagrams use UML and Mermaid notation. References in Part D.

## 2. Design Considerations

### 2.1 Assumptions and Dependencies
- Python 3.11+ with FastAPI ≥ 0.115, SQLAlchemy 2 and Pydantic 2 on the backend; Next.js 15 with React 19 on the frontend.
- Ollama exposes models over HTTP and reports token counts. Each model's context window is set in its registry params (`num_ctx`, 16k for the local and cheap stand-ins, 8k for the 27B strong stand-in), or Ollama silently truncates.
- vLLM serves the OCR model on the private network **(not run yet)**.
- Cloud providers return token usage; prices are entered per tier with a date.
- One backend process: the rate limiter, response cache and learner lock live in memory.
- The embedding projection (`features.json`, version `a38136b668fa`) is fixed; Router v1 and Router v2 both use it.

### 2.2 Design Constraints
- **Privacy is a hard constraint:** a filter before the policy, never a reward term.
- **Budget:** USD 100; every call goes to a cost ledger, and budgets are checked before dispatch.
- **Overhead below 500 ms:** cheap features and closed-form models on the request path; no model call for routing.
- **One server:** Docker Compose with five containers; currently Windows without Docker, so SQLite and a virtual environment.
- **OpenAI compatibility** for `/v1`.
- **Untrusted code** (model-written, during evaluation) runs only in a sandbox outside the server.

### 2.3 Design Goals and Principles
| Goal | Priority | How the design supports it |
|---|---|---|
| Privacy and security | 1 | Detection separate from enforcement; ineligible models removed before routing; final outbound check; fail closed; audit without raw text; encrypted keys; server-side role checks; superadmin-only tier keys |
| Correctness of the research | 2 | One pipeline for chat, API and benchmark; propensities logged; versioned learner state; fixed seeds; test split never used for fitting; results folders with fingerprints |
| Maintainability and extensibility | 3 | Provider adapters behind one interface; tier slots; policies behind one select interface; one validated policy document; Router v2 cards by model identity |
| Performance | 4 | Linear and IRT models with closed-form prediction; regex detectors first; in-memory exact cache; SSE streaming |
| Usability | 5 | Chat-first interface, short labels, route details with a score table and plain-word refusals |

### 2.4 Risks and Volatile Areas
| Risk / volatile area | Impact | Design mitigation |
|---|---|---|
| Provider APIs, models and prices change | H | Adapters isolate vendor code; tiers are data; prices dated |
| A tier's model is replaced | H | Tier slots keep weights (Router v1); Router v2 cards by identity and calibration with 20–60 questions |
| Detector misses (names with regex only) | H | Layered detectors; labels; local-only mode; documents confidential by default; privacy suite after each change |
| Detector over-blocking (GLiNER numbers) | M | Safe direction (stays local); open decision to leave structured identifiers to the regex |
| Learner degrades after drift or bad feedback | M | Versioned arms with rollback; LinUCB discount γ; switch to rules instantly; cards keep uncertainty |
| Router v2 features mismatch on a machine | M | Compatibility check; fall back to rules with the reason; activation script checks first |
| GPU memory | M | Separate containers; OCR can be off; smaller models selectable |
| Schema changes after deployment | M | Models in one module; Alembic planned |
| Several backend workers later | L | Persistent state in the database; in-memory parts listed for a shared store |

## 3. System Architecture

### 3.1 System Level Architecture
Users (browser) and developer applications reach the gateway over HTTPS. The gateway talks to:
- the local model server (Ollama);
- the OCR server (vLLM, private network);
- the database;
- cloud providers, only for permitted requests.

**Fig. 5 – System context** (Record §22.1). **Fig. 6 – High-level block diagram:** browser → Next.js → FastAPI gateway (privacy gate, eligibility, router, providers) → Ollama, vLLM, cloud; with PostgreSQL alongside.

### 3.2 Software Architecture
A layered backend with one pipeline:

| Layer | Components |
|---|---|
| Presentation | Next.js pages (chat, settings), router API `/v1` |
| API | FastAPI routers: auth, chat, documents, registry (tiers, keys), policy (policy, learner, audit), analytics, openai_compat |
| Application | `core/pipeline.py` (prepare → run → record); `core/context.py`; `core/retention.py` |
| Domain | Privacy (`scanner.py`, `gate.py`); routing (`policies.py`, `arms.py`, `state.py`, `reward.py`, `features.py`, `qfeatures.py`, `irt.py`, `router_v2.py`, `calibration.py`); tiers (`tiers.py`); documents (`documents.py`, `ocr.py`) |
| Infrastructure | Providers (`ollama`, `openai_compat`, `azure`, `anthropic`, `mock`); SQLAlchemy models; settings; security (scrypt, JWT, Fernet) |
| Tooling (offline) | `evaluation/` (workload, scoring, judge, code_grading, analysis, router_v2_training, router_v2_eval, privacy_suite) and `scripts/` |

**Fig. 7 – Component diagram** (draw from this table).

### 3.3 Deployment Architecture
- **Target:** one GPU server running Docker Compose with `postgres`, `ollama` (GPU), `ocr` (vLLM, GPU, private network only), `backend` and `frontend`. Clients connect over HTTPS; the backend reaches the cloud only for permitted requests. **Fig. 8** (Record §22.9).
- **Current:** Windows 11 lab server without Docker, running the backend in a virtual environment with SQLite and Ollama natively; model files on D:; OCR off.
- **Training:** Kaggle notebooks (2 × T4) run collection, judging, code grading and training. Their output is downloaded and committed (artefacts and results).

### 3.4 Technology Stack
Use the table in Record §4.1 (frontend, backend, database, inference, OCR, privacy, features, learning, judges, code grading, tests, deployment, training platform).

## 4. Design Strategy
| Area | Decision |
|---|---|
| Future extension | New providers: set a tier with an existing adapter or add one Provider subclass. New policies implement `select()` and are chosen by name. New detectors plug into `PrivacyScanner` and are checked by the suite. New settings go into `PolicyConfig` (old stored policies get the default). New models are calibrated, not retrained (Router v2). |
| Reuse | FastAPI, SQLAlchemy, Pydantic, Next.js, React (MIT); Presidio (MIT); GLiNER (Apache 2.0); sentence-transformers (Apache 2.0); Ollama (MIT); vLLM (Apache 2.0). The OpenAI Chat Completions format for `/v1`. IRT from psychometrics [@lord1980] as applied to routing by IRT-Router [@irtrouter]. |
| User interface paradigm | Responsive single-page app, chat-first: collapsible sidebar (New chat, Recents, account menu); composer with "+" menu, options menu and model picker; all other pages under Settings; themes from CSS variables. |
| Data management | One relational database; JSON columns for features, eligibility, learner state, cards. Retention sweep (60 min, 30 d, 365 d). Exact-match response cache (TTL 1 h, 2,000 entries), keyed by user and privacy mode and never used for confidential requests. Artefacts (weights, bank) are versioned files in git with SHA-256 fingerprints. |
| Concurrency and synchronisation | Each request has its own session, with commits per step (the event exists even if streaming fails). Learner updates run under a lock and create a new version. Summaries run in a background thread with the local model only. Calibration runs in a background thread per tier (one at a time). The Router v2 artefact is cached and reloaded when the file changes. |
| Error handling and logging | Pydantic validation (422). HTTP codes: 401 credentials, 403 role or privacy block (`privacy_policy_block` on `/v1`), 404, 409 (second model in a tier; calibration running), 413 file too large, 422 unconfigured slot, 429 rate limit, 503 no model / OCR unavailable. Provider failures mark the model unhealthy and retry once. Detector errors fail closed. Logs hold IDs, statuses and timings, never prompts or answers. |

## 5. Detailed System Design

### 5.1 Database Design

#### 5.1.1 ER Diagram
**Fig. 9** (Record §22.10).

**Main relationships:**
- **User:** owns chat sessions (1:N), documents (1:N) and API keys (1:N), and makes routing events (1:N).
- **Session → messages (1:N); document → chunks (1:N).**
- **Routing event:** has attempts (1:N), feedback (1:N), at most one confidential event (1:0..1) and at most one event-features row (1:0..1).
- **Model entry (tier slot):** has at most one tier credential.
- **Model cards:** reference models by `model_key` (provider:model_id), not by foreign key.
- **Policy settings:** has a change history.
- **Policy states:** hold Router v1 learner versions.

#### 5.1.2 Data Dictionary
All ids are 32-character hex strings unless noted; all timestamps are naive UTC.

**users**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| email | String(255) unique, indexed | |
| name | String(255) | |
| password_hash | String(255) | scrypt, salted |
| role | String(16) | superadmin, admin, user |
| is_active | Boolean | |
| allow_confidential_cloud | Boolean, nullable | NULL = inherit the organisation default |
| monthly_budget_usd | Float, nullable | |
| created_at | DateTime | |

**policy_settings** (one row, id = 1)
| Column | Type | Notes |
|---|---|---|
| id | Integer PK | |
| data | JSON | the whole `PolicyConfig` |
| updated_at | DateTime | |
| updated_by | String(32), nullable | |

**policy_changes**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| created_at | DateTime, indexed | |
| actor_id, actor_email | String | |
| target | String(64) | "policy", "user:<id>" or a tier |
| changes | JSON | {field: [old, new]}; key hints only |

**model_entries** (tier slots)
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| name | String(64) unique | stable slot name (e.g. local-default, cheap, strong) |
| display_name | String(128) | |
| vendor | String(32) | ollama, openai_compat, azure, anthropic, mock |
| model_id | String(128) | provider model or Azure deployment |
| tier | String(16) | local, cheap, strong |
| is_local | Boolean | |
| base_url | String(512), nullable | |
| context_window, max_output_tokens | Integer | |
| price_in_per_mtok, price_out_per_mtok | Float | USD per million tokens |
| price_updated_at | DateTime | |
| params | JSON | adapter options (num_ctx, think, simulated latency, reasoning overhead) |
| enabled | Boolean | one enabled per tier |
| latency_ewma_ms | Float | live estimate |
| unhealthy_until | DateTime, nullable | |
| last_error | Text, nullable | |
| created_at | DateTime | |

**provider_credentials**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| user_id | FK users, nullable | NULL = organisation key (only kind used now) |
| vendor | String(32) | |
| label | String(128) | "tier:<tier>" |
| base_url, api_version | String, nullable | |
| encrypted_key | Text | Fernet |
| key_hint | String(8) | last characters |
| created_at | DateTime | |

**api_keys**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| user_id | FK users | |
| name | String(128) | |
| prefix | String(16) | sr-… shown in lists |
| key_hash | String(64) unique | SHA-256 |
| default_privacy_mode | String(16) | cloud_allowed / local_only |
| revoked | Boolean | |
| created_at, last_used_at | DateTime | |

**documents**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| user_id | FK users | |
| filename | String(255) | |
| label | String(16) | public / confidential (default) |
| pages, n_chunks, ocr_pages | Integer | |
| sha256 | String(64) | |
| persist | Boolean | keep beyond expiry |
| created_at, last_used_at | DateTime | |

**document_chunks**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| document_id | FK documents (cascade) | |
| idx, page | Integer | |
| text | Text | |

**chat_sessions**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| user_id | FK users | |
| title | String(255) | |
| privacy_mode | String(16) | cloud_allowed / local_only |
| document_ids | JSON | |
| confidential | Boolean | sticky: once confidential, always |
| persist | Boolean | keep history |
| created_at, last_active_at | DateTime | |

**chat_messages**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| session_id | FK chat_sessions (cascade) | |
| role | String(16) | user / assistant |
| content | Text | |
| event_id | String(32), nullable | routing event |
| meta | JSON | route details, scores |
| created_at | DateTime | |

**routing_events** (metadata only, never text)
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| created_at | DateTime | |
| user_id, source (chat/api/eval), session_id, api_key_id | String | |
| task, privacy_mode | String(16) | |
| sensitive | Boolean | |
| features | JSON | Router v1 vector |
| eligible, exclusions | JSON | models; {model: reason} |
| policy_name, policy_version | String, Integer | |
| chosen_model, served_model | String | |
| propensity | Float | |
| explored | Boolean | |
| explanation | Text | |
| status | String(16) | ok, abstained, failed, empty, truncated, refused, cache_hit, cancelled |
| est_in_tokens, est_out_tokens, in_tokens, out_tokens | Integer | |
| cost_usd, latency_ms, ttft_ms, routing_overhead_ms | Float | |
| attempts | Integer | |
| fallback_from | String, nullable | |
| context_compressed, cache_hit | Boolean | |
| human_score, auto_score, quality | Float, nullable | |
| quality_source | String(16) | |
| reward | Float, nullable | |
| reward_applied | Boolean | index with created_at for pending rewards |
| confidential_event_id | String, nullable | |

**attempts** (cost ledger)
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| created_at | DateTime | |
| event_id | String, nullable | |
| user_id | String | |
| model_name | String(64) | |
| purpose | String(16) | answer, retry, judge, benchmark, calibration |
| credential_scope | String(16) | local, platform |
| status | String(16) | |
| in_tokens, out_tokens | Integer | |
| cost_usd, latency_ms | Float | |
| error | Text, nullable | |

**feedback**
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| created_at | DateTime | |
| event_id, user_id | String | |
| correctness, relevance, completeness, usefulness | Integer 1–5 | |
| comment | Text | |

**confidential_events** (audit)
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| created_at | DateTime | |
| user_id, user_email | String | |
| source, privacy_mode | String(16) | |
| triggers, entity_types | JSON | |
| decision | String(32) | cloud_allowed / cloud_blocked |
| decision_reason | String(64) | |
| consent_given | Boolean | |
| destination_model | String, nullable | |
| left_trusted_boundary | Boolean | |
| payload_sha256 | String(64) | |
| masked_preview | Text | ≤ 160 characters, masked |
| routing_event_id | String, nullable | |

**policy_states** (Router v1 learners)
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| name | String(32) | bandit, linucb, frozen |
| version | Integer | |
| active | Boolean | |
| state | JSON | ridge arms by slot name |
| note | String(255) | |
| created_at | DateTime | |

**model_cards** (Router v2)
| Column | Type | Notes |
|---|---|---|
| id | String(32) PK | |
| model_key | String(200), indexed | "<vendor>:<model_id>" |
| query_model_version | String(64) | unique together with model_key |
| card | JSON | abilities, level, covariance, n |
| status | String(16) | calibrating, calibrated, learning |
| calibration | JSON | questions asked, uncertainty, cost, error |
| updated_at | DateTime | |

**event_query_features** (Router v2)
| Column | Type | Notes |
|---|---|---|
| event_id | String(32) PK | |
| query_model_version | String(64) | |
| xq | JSON | 35 features |
| model_key | String(200), nullable | answering model |
| card_applied | Boolean | rating already applied |

### 5.2 Class and Component Design
| Component / class | Responsibility | Key operations |
|---|---|---|
| `Pipeline` (`prepare`, `run`, `run_to_completion`, `record_quality`) | One request from context to learning | builds `Plan` (routes, eligible set, features `x`, `qf`, `xq`, policy), streams `Outcome` |
| `ContextWindow`, `Summarizer` | History within budget; background local summary | `build()`, `summarise()` |
| `PrivacyScanner` | Regex + Presidio + GLiNER detection; name filter | `scan(text) → findings` |
| `PayloadGate` | Assess every part; decide; final check | `assess()`, `decide_cloud()`, `final_gate()` |
| `Provider` (abstract) → `OllamaProvider`, `OpenAICompatProvider`, `AzureProvider`, `AnthropicProvider`, `MockProvider` | Model calls with streaming, usage, cost | `stream()`, `cost_usd()`, `router_latency_ms()` |
| `ModelSpec` | Prices, context, reasoning overhead, simulated latency | |
| `RulesPolicy`, `FixedPolicy`, `FrozenPolicy`, `EpsilonGreedyPolicy`, `LinUCBPolicy`, `CalibratedPolicy(ucb)` | Choose a candidate | `select(...) → Decision(arm, propensity, explored, explanation, scores, breakdown)` |
| `RidgeArm`, `ArmSet` | Ridge per arm, versioned | `predict`, `uncertainty`, `update`, `to_json` |
| `QueryModel` | Router v2 difficulty and skills | `project(x) → (φ, d)`, `ood_score` |
| `ModelCard` | Ability, level, covariance | `prior`, `predict`, `update` (Laplace), `quality_uncertainty` |
| `RouterV2` | Trained query model + cards + feature version | `compatible`, `incompatibility`, `vector` |
| Calibration runner | Bank, item choice, background calibration | `select_items` (D-optimal), `calibrate`, `calibrate_tier`, `score_item` |
| Tier functions (`tiers.py`) | Slots, keys, carry-over | `ensure_slots`, `set_tier`, `tier_credential`, `remap_arms_to_slots` |
| `OcrClient`, document functions | OCR (vLLM), extraction, chunking, BM25 | `prepare_image`, `extract_document`, `retrieve` |
| Evaluation (`analysis.py`, `router_v2_training.py`, `router_v2_eval.py`, `judge.py`, `code_grading.py`) | Offline replay, training, E1–E3, grading | `train`, `e1/e2/e3`, `grade`, `run_program` |

**Fig. 10 – Class diagram** (draw from this table: Provider hierarchy; policy family; ModelCard and QueryModel used by CalibratedPolicy; Pipeline uses PayloadGate and the policies).

### 5.3 Application Design

#### 5.3.1 Data Flow Diagrams
- **Level 0:**
  - **Entities:** User, Developer app, Superadmin, Local model, OCR, Cloud provider.
  - **Flows:** request → SmartRoute → answer, route details and audit; superadmin → policy and tier settings.
- **Level 1 processes:**
  - **P1 Authenticate**;
  - **P2 Build context and evidence** (store: documents, chunks, sessions);
  - **P3 Privacy gate** (store: audit);
  - **P4 Eligibility and routing** (stores: tiers, policy, learner states, model cards);
  - **P5 Dispatch and stream** (local, cloud);
  - **P6 Record and learn** (stores: routing events, attempts, feedback, event features);
  - **P7 Administer** (stores: users, policy changes, credentials).
- **Fig. 11–12.**

#### 5.3.2 Sequence Diagrams
- Chat request (Record §22.7).
- Router API request: same as chat, plus key verification; the 403 path.
- Upload with OCR: client → documents API → extract or OCR (local) → chunks → label.
- Calibration (Record §22.5).
- Rating and learning: rate → feedback → Q, R → pending batch of 50 → new learner version; card update for Router v2.
- **Fig. 13–17.**

#### 5.3.3 State Transition Diagrams
- **Routing request:** received → context built → assessed → eligible set → decided → (refused | dispatched → streaming → done | failed → retry → done/failed).
- **Model health:** healthy → unhealthy (60 s after a failure) → healthy (timeout or reset).
- **Chat session confidentiality:** normal → confidential (sticky, on any confidential content).
- **Model card** (Record §22.8): uncalibrated / trained → calibrating → calibrated → learning.
- **Learner version:** active → superseded (new version) → active again (rollback).
- **Fig. 18–20.**

#### 5.3.4 Activity Diagrams
- Route a request (Record §22.2).
- Cloud permission decision (Record §22.3).
- Router v2 training pipeline (Record §22.6).
- **Fig. 21–23.**

### 5.4 Domain-Specific and Algorithmic Design

**A. Cloud permission (`decide_cloud`), evaluated in order:**
```
if not policy.cloud_enabled:                return LOCAL_ONLY("cloud switched off")
if request.privacy_mode == "local_only":    return LOCAL_ONLY("local-only chat or key")
if not assessment.sensitive:                return CLOUD_OK
if not user_permitted(user, policy):        return LOCAL_ONLY("not permitted")
if policy.require_consent and not consent:  return LOCAL_ONLY("consent required")
return CLOUD_OK_AUDITED
```
Detector error → `sensitive = True`, cloud blocked (fail closed).

**B. Eligibility:** remove a model if any of these holds:
- not permitted (cloud while LOCAL_ONLY);
- disabled, or unhealthy until a later time;
- no key for a cloud tier;
- `est_in + min(out_cap, max_output) + reasoning_overhead > context_window`;
- the user or platform budget would be exceeded.

The exclusion reasons are recorded. An empty set → abstain.

**C. Reward:**
- c = 1 − min(cost/C_ref, 1); l = 1 − min(latency/L_ref, 1).
- R = 0.5Q + 0.3c + 0.2l; failures → −1.
- **Split mode:** learners regress on Q; cost and latency are calculated from prices and EWMA latency.
- **Utility of a candidate:** 0.5·Q̂ + 0.3·ĉ + 0.2·l̂, where ĉ uses the estimated cost (input tokens + half the output cap).

**D. Router v1 (ridge per arm):**
- **Ridge update:** A ← A + xxᵀ, b ← b + y·x, θ = A⁻¹b, with λ = 1.
- **Frozen:** argmax of the utility.
- **Epsilon-greedy:** with probability ε (decaying 0.10 → 0.02 over 1,000 decisions) pick a random eligible arm; propensity = (1−ε) + ε/K for the greedy arm, ε/K otherwise.
- **LinUCB:** score = utility + α·√(xᵀA⁻¹x) with α = 0.5; forgetting γ = 0.995 (A ← γA + xxᵀ); the budget pacer λ = min(max(spent/expected − 1, 0), 1) raises the cost weight.
- **Updates:** in batches of 50, only the chosen arm, each batch a new version.

**E. Router v2 query model (training):**
```
Z = standardise(X)                         # 35 features
eta(i,m) = A[m] · (Z[i] W^T) + B[m] - Z[i] · w_d
loss = BCE(sigmoid(eta), y) + L2 (W, w_d, A)   # full-batch Adam
choose (k, L2) by validation log loss; refit on train + validation
cards: Laplace update from each model's answers; prior = mean card, cov = spread + 0.25 I
```

**F. Card update (Bayesian, Laplace):** Newton steps on the log posterior with the current card as the prior, so updates can be applied batch by batch (calibration, ratings).

**G. Calibration question choice (D-optimal):**
```
for each pick: info_i = p_i (1 - p_i) · φ_iᵀ Σ φ_i ; take argmax ; Σ ← Σ − (Σφφᵀ Σ) w / (1 + w φᵀΣφ)
ask in batches of 10; update card; stop at max 60, or after min 20 when mean sd on reference items < tolerance
```

**H. Calibrated policy:**
- For each eligible tier: (Q̂, sd) = card.predict(qm, xq), with extra variance if OOD (score > 4).
- utility = 0.5Q̂ + 0.3ĉ + 0.2l̂; UCB adds α·0.5·sd.
- Candidates with Q̂ < floor are dropped while another clears it; if none clears, the best is chosen anyway.
- The breakdown (Q̂, sd, terms, floor, card status) goes to the route details.

**I. Context window:** history ≤ 2,000 tokens verbatim; otherwise recent turns verbatim, and older turns replaced by the rolling local summary, or by the most relevant older exchanges until a summary exists. Follow-ups inherit task and difficulty; retrieval adds the previous question's terms (0.6) and answer's terms (0.3).

**J. Retrieval:** BM25 over chunks (≈ PAGE_CHARS 3,000 per page, chunked), top 5 passages with page references.

**K. Grading (offline):** automatic scorers per kind (Record §12); the checklist judge; unit tests in the sandbox (separate process, CPU, memory and file limits, empty environment, pass marker, self-check).

**L. Evaluation (offline):** full-information replay on the test split; cost and latency recomputed per tier; clustered bootstrap (2,000) for paired differences; E1–E3 (Record §14).

### 5.5 Interface Design

#### 5.5.1 User Interface Design
| Screen | Elements |
|---|---|
| Sign in | Email, password, Continue; create account if enabled |
| Chat | Sidebar (New chat, Recents with rename/delete, account menu); greeting; composer ("+", options: Local only / Confidential / Consent / Keep history, model picker, send/stop); answers in Markdown with copy, rate (4 scales), details (decision, exclusions, score table, usage, sources, timing); refusals styled with reason |
| Settings → General | Theme (Light, Dark, System) |
| Settings → Files | Uploaded documents, labels, delete |
| Settings → API | SmartRoute keys (create, revoke), quickstart |
| Settings → Analytics | Period, summary cards, cost vs strong-only estimate chart, per-model table |
| Settings → Users (admin) | Users, roles, active, confidential permission (superadmin) |
| Settings → Audit (admin) | Filterable audit table |
| Settings → Policy (superadmin) | Privacy, routing policy (6), quality floor, UCB bonus, reward, budgets, retention, learner versions |
| Settings → Models (superadmin) | Three tier cards: provider, model, endpoint, context, prices, key; card status; Calibrate |

**Screenshots:** `FYP Prototypes/` (offline prototype `SmartRoute_Prototype.html` with `?step=N&panel=0&theme=dark|light&menu=acct|plus&sidebar=0`). **Fig. 24–30.**

#### 5.5.2 API / Service Interface Design
| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/health` | public | Liveness |
| POST | `/api/auth/login` | public | Token |
| POST | `/api/auth/register` | public (if enabled) | Self-registration |
| GET | `/api/auth/me`, `/api/auth/permissions` | user | Profile, permissions |
| GET, POST | `/api/users` | admin | List, create users |
| PATCH | `/api/users/{id}` | admin (superadmin for role and permission) | Update user |
| GET, POST | `/api/chat/sessions` | user | List, create chats |
| PATCH, DELETE | `/api/chat/sessions/{id}` | user (owner) | Rename, delete |
| GET | `/api/chat/sessions/{id}/messages` | user | History |
| POST | `/api/chat/sessions/{id}/messages` | user | Send; SSE stream |
| POST | `/api/feedback` | user | Rate an answer |
| GET, POST | `/api/documents` | user | List, upload |
| DELETE | `/api/documents/{id}` | user | Delete |
| GET | `/api/vendors` | user | Supported providers |
| GET | `/api/models` | user | Tier models (no keys) |
| PATCH | `/api/models/{id}` | superadmin | Enable/disable (one per tier) |
| POST | `/api/models/{id}/reset-health` | superadmin | Clear unhealthy |
| GET | `/api/tiers` | superadmin | Tier slots, key hints, card status |
| PUT | `/api/tiers/{tier}` | superadmin | Set provider, model, key, prices |
| POST | `/api/tiers/{tier}/calibrate` | superadmin | Start calibration (202) |
| GET | `/api/credentials` | superadmin | Key hints |
| DELETE | `/api/credentials/{id}` | superadmin | Remove a key |
| GET, POST | `/api/keys` | user | SmartRoute API keys |
| DELETE | `/api/keys/{id}` | user | Revoke |
| GET, PUT | `/api/policy` | admin read / superadmin write | Policy |
| GET | `/api/policy/history` | admin | Change history |
| GET | `/api/policy/learner` | admin | Learner versions |
| POST | `/api/policy/learner/rollback`, `/warm-start`, `/apply` | superadmin | Manage learners |
| GET | `/api/audit/confidential` | admin | Audit log |
| GET | `/api/analytics/summary`, `/api/analytics/events` | user (own) / admin (all) | Analytics |
| GET | `/v1/models` | API key | Lists `smartroute/auto` and tiers |
| POST | `/v1/chat/completions` | API key | OpenAI-compatible routing (stream or not); 403 `privacy_policy_block` |
| POST | `/v1/feedback` | API key | Score a completion |

### 5.6 Security Design
- **Authentication:** scrypt password hashes; HS256 JWT (8 h); API keys as SHA-256 hashes (shown once); rate limit 120/min.
- **Authorisation:** server-side role checks (`require_admin`, `require_superadmin`); owners only for chats and documents; admins see metadata, not content.
- **Secrets:** provider keys encrypted with Fernet (`SMARTROUTE_ENCRYPTION_KEY`), key hints only in responses and the history log; one key per tier, superadmin only; `.env` files never in git.
- **Privacy:** detection separate from enforcement; eligibility before routing; final outbound check; fail closed; sticky confidential sessions; summaries by the local model only; audit without raw text; masked previews; retention.
- **OCR:** refuses non-local endpoints; mock refused in production; image re-encoding strips EXIF/GPS.
- **Untrusted code (evaluation):** sandbox only on Kaggle (flag `SMARTROUTE_ALLOW_CODE_EXEC=1`); separate process; CPU, memory and file limits; empty environment (no tokens); no stdin; pass marker; self-check; never in the gateway or calibration bank.
- **Transport:** HTTPS in deployment; OCR and local model on the private network.
- **Threat model limits:** the host is trusted; there is no general prompt-injection defence.

## 6. Requirements-to-Design Traceability
| Requirements | Design elements | SDS section |
|---|---|---|
| FR-001–FR-005, NFR-007–NFR-009 | auth API, security.py, deps.py, PolicyChange | §5.5.2, §5.6 |
| FR-006–FR-009, FR-056 | chat API, Pipeline, ContextWindow, Summarizer, route details | §5.3.2, §5.4 I |
| FR-010–FR-013, FR-022–FR-029 | PrivacyScanner, PayloadGate, eligibility, final gate, ConfidentialEvent | §5.4 A–B, §5.6 |
| FR-014–FR-016 | Pipeline, reward.py | §5.4 C |
| FR-017–FR-021 | documents.py, OcrClient, documents API | §5.4 J, §5.6 |
| FR-030–FR-034 | policies.py, arms.py, state.py | §5.4 D |
| FR-035–FR-037 | openai_compat API, ApiKey | §5.5.2 |
| FR-038, FR-039, FR-045, FR-046 | tiers.py, registry API, ProviderCredential | §5.1.2, §5.5.2 |
| FR-040–FR-042 | policy API, analytics API, retention.py | §4, §5.5 |
| FR-043, FR-044, FR-054, FR-055 | evaluation/, scripts/, code_grading.py, snapshot_results.py | §5.4 K–L, §7 |
| FR-047–FR-053 | irt.py, router_v2.py, calibration.py, CalibratedPolicy, ModelCardRow, EventQueryFeatures, activate_router_v2.py | §5.1.2, §5.4 E–H |
| NFR-001, NFR-023 | closed-form models, cache, regex first | §2.2, §5.4 |
| NFR-020, NFR-021 | docker-compose.yml, results folders, fingerprints | §3.3, §4 |
| NFR-022 | code_grading.py sandbox | §5.6 |

## 7. Test Considerations
**Design for testability:**
- One pipeline for chat, API and benchmark, so one set of tests covers all three.
- Providers, OCR and detectors sit behind interfaces with mock implementations.
- The tests use SQLite in memory; settings are injected; random generators are seeded.
- The test configuration forces SQLite, switches OCR off and turns the ML detectors and embeddings off.

| Level | Approach | Tools / data | Status |
|---|---|---|---|
| Unit | Detectors and masking, permission order, eligibility, features, ridge, policies, reward, context window, OCR client, IRT model, cards, calibration, scorers, sandbox | pytest, synthetic data, mocks | **234 tests pass**: test_hard_set 37, test_privacy 34, test_pipeline 20, test_ocr 16, test_irt 16, test_calibration 16, test_api 15, test_routing 14, test_context 13, test_router_v2 10, test_router_v2_training 9, test_evaluation 9, test_router_v2_eval 8, test_tiers 7, test_judge 7, test_latency_sim 3 |
| Integration | API endpoints with roles; chat streaming; documents; `/v1` with keys; learner batches and rollback; tier changes; Router v2 in the gateway; end-to-end collection script on every hard kind | TestClient, SQLite, subprocess | Implemented |
| Privacy suite | 200 cases | `run_privacy_suite.py` | Run: laptop (regex) and server (all detectors), 0/150 unauthorised |
| Simulation | Kaggle notebook stages against a fake Kaggle (fresh run, missing judge, no judge, restore with a new workload) | harness | All scenarios pass |
| Real-data checks | Builders on the real datasets; reference answers score 1; reference code passes | dry run | Passed (data deleted afterwards) |
| System | Full stack on the GPU server with real models | SETUP.md checklist | Partly (server without Docker); FYP-II |
| Performance | Routing overhead, page load, rate limit | events, browser, load script | FYP-II |
| Evaluation | E1–E3 on held-out test splits; clustered bootstrap | `evaluate_router_v2.py` | Done for v2.0 and v2.1; E4, E5 in FYP-II |
| Acceptance | SRS §8 scenarios; usability test with 5 students | demo script, questionnaire | FYP-II |

## Appendix A – Default Policy Parameters
| Parameter | Default | Meaning |
|---|---|---|
| cloud_enabled | true | Master switch; off overrides every consent |
| allow_confidential_cloud_default | false | Organisation default |
| require_consent_for_confidential | true | Permitted users consent per message |
| routing_policy | **calibrated** | rules, frozen, bandit, linucb, calibrated, calibrated_ucb |
| reward_mode / weights | split / 0.5, 0.3, 0.2 | Learn quality; weights for Q, c, l |
| c_ref_usd / l_ref_s | 0.002 / 10 (code default); **0.0075 / 10 calibrated** | Reference cost and latency |
| eps_start → eps_end, decay | 0.10 → 0.02, 1,000 | Epsilon-greedy schedule |
| update_batch_size, ridge_lambda | 50, 1.0 | Learning batch, ridge penalty |
| linucb_alpha, linucb_gamma | 0.5, 0.995 | Exploration bonus, discount |
| quality_floor | 0.5 | Router v2 floor |
| v2_ucb_alpha | 1.0 | Calibrated UCB bonus (sd) |
| max_retries | 1 | Retries with another eligible model |
| output_caps | explain 400, doc_qa 500, summary 800, chat 1,024 | Reserved output tokens |
| history_budget_tokens, retrieval_top_k | 2,000, 5 | Context, passages |
| cache_enabled, cache_ttl_s | true, 3,600 | Exact cache (never for confidential) |
| global_monthly_budget_usd | 100 | Platform cap |
| session_expiry_minutes; metadata / audit retention | 60; 30 / 365 days | Retention |
| audit_preview_chars | 160 | Masked preview length |
| Calibration | min 20, max 60 questions, batches of 10, budget cap | Router v2 |

## Appendix B – Open Design Issues
- Detector over-blocking: regex-only for structured identifiers, ML for names and addresses.
- Real cloud tiers: recollect, retrain or calibrate, and recalibrate C_ref.
- Estimated output length: use each model's average instead of half the cap.
- Calibration for unusual models: mix random questions in, or use at least 60.
- A shared store (e.g. Redis) for the limiter and cache with several workers; Alembic migrations.
- Supervisor approval of OCR; Linux for Docker, PostgreSQL and OCR.

---

# Part C. FYP-I Final Report

## Front matter

**Approval Page.** The undersigned certify that the Final Year Project (FYP-I) titled "SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs", carried out by the students listed below, has been examined and found satisfactory for FYP-I. *(Project title, supervisor, co-supervisor N/A, team with IDs, submission date; signature lines for the supervisor and co-supervisor.)*

**Declaration.** We declare that this report is our own original work, prepared under the guidance of our supervisor. All sources, ideas, figures and code taken from other works have been properly cited and acknowledged. This work has not been submitted previously, in whole or in part, for any other degree, course or publication. *(Signatures of the three members.)*

**Acknowledgements.** We thank our supervisor, Dr. Farrukh Salim Sheikh, for his guidance on the research questions, the evaluation design and the privacy requirements. We thank the FAST School of Computing, Karachi, for access to its GPU server, and Kaggle for the free GPU hours used for training. We also thank our classmates who tested the interface and agreed to take part in the blinded rating study.

**Abstract** (≈ 250 words):
> Universities increasingly use large language models (LLMs) for explanations, document questions, maths and code, but the usual choice is all or nothing. Sending every request to a strong cloud model is expensive and sends private content, such as identity numbers or unpublished drafts, to an outside company; a local model keeps data in-house but is weaker on some tasks. This project builds SmartRoute, a self-hosted gateway that decides for each request whether a local model, a low-cost cloud model or a strong cloud model should answer. Privacy is a hard rule: confidential content leaves the server only if the superadmin permitted that user and the user consents for that message, every such request is audited without storing its text, and requests with no permitted model are refused rather than silently sent to the cloud. Among the permitted models, a learned router trades quality against cost and speed. We built two router families: a per-tier ridge router with contextual bandits (Router v1), and an Item-Response-Theory router (Router v2) that separates a question's difficulty from a model's ability, so that a new model can be added with 20–60 calibration questions instead of retraining. Trained on 5,792 graded answers from four models over eleven datasets, Router v2.1 achieved the highest answer quality of all routers on a held-out test set of 291 requests and beat the previous router significantly (reward +0.041, 95% CI [+0.010, +0.077]); after a model swap, 60 calibration questions recovered most of the gain of a full retrain. A 200-case privacy suite recorded zero unauthorised cloud dispatches. Cloud prices and latency are simulated until real keys are available in FYP-II.

**Keywords:** model routing, contextual bandits, item response theory, privacy, hybrid inference, cost optimisation, large language models.

**List of Abbreviations:** use Part 0.

## 1. Introduction
Large language models (LLMs) are now part of everyday academic work. This chapter explains why choosing which model answers a request matters for cost and privacy, states the problem, and sets out the objectives and scope.

### 1.1 Background and Motivation
Cloud providers price LLMs per token, and the gap between a small and a large model is large: a low-cost model can cost a few cents per million input tokens while a strong model costs dollars, and output costs several times more than input. Sending every request to the strongest model wastes money on easy questions and is slower. Model routing chooses, for each request, the least expensive model that can still answer it well. Published routers report large savings:
- FrugalGPT matched a strong model's performance at a fraction of its cost [@frugal];
- RouteLLM reduced cost by up to 85% while keeping 95% of GPT-4's score on MT-Bench [@routellm];
- Hybrid LLM reduced calls to the large model by up to 40% without lowering quality [@hybrid].

In a university, cost is only one concern. Students and researchers paste identity numbers, phone numbers, drafts and personal records into chat tools. A model on the institution's own GPU keeps that content in-house [@ollama], but small local models are weaker on some questions. Surveys note that most routers ignore how sensitive a prompt is [@surveyMK, @surveyVR, @langiu]. A second, practical problem appeared during the project: a learned router is tied to the models it was trained on, so replacing a tier's model normally means collecting data and retraining. An institution therefore needs a gateway that:
- uses cloud models where they help;
- keeps confidential content local unless an accountable person allows otherwise;
- records who sent what where;
- adapts when its models change.

### 1.2 Problem Statement
For each request, with its context, privacy label and budget, choose an available model that maximises expected usefulness without violating the privacy policy or exceeding model capacity. The choice is made before the answer's quality is known, with incomplete, delayed feedback, and with models that the organisation may replace at any time. Specific issues:
- **Cost:** sending every request to the strongest model wastes money.
- **Privacy:** confidential content reaches cloud providers with no organisational control or record.
- **No adaptation:** fixed rules do not follow changes; a learned router must be retrained when a model changes.
- **Opacity:** users cannot see which model answered, why, or at what cost.
- **Integration:** developers have no single interface with the same controls.

### 1.3 Objectives
- **O1 (RQ1):** cost ≥ 20% lower than always-strong, with the lower 95% bound of the paired quality difference above −0.05.
- **O2 (RQ2):** show whether online learning beats rules and a frozen router under drift.
- **O3 (RQ3):** zero unauthorised cloud dispatches in a 200-case suite; detector precision and recall reported separately.
- **O4:** audit every confidential request without its text; show model, reason, cost and latency for every answer.
- **O5:** median routing overhead below 500 ms; the same controls through an OpenAI-compatible API.
- **O6:** replace a tier's model without retraining the router (added during FYP-I).

### 1.4 Scope
**In scope:**
- English prompts; documents (PDF and text up to 10 MB and 100 pages) and photos or scans through local OCR.
- Document questions, summaries, explanations, general chat, maths, reasoning and code.
- One local model and two cloud tiers from Anthropic, Google Gemini, Azure OpenAI or OpenAI-compatible providers.
- Three roles in one organisation; a chat interface and a developer interface; one GPU server.
- An evaluation over eleven public datasets and a 200-case privacy suite, within a USD 100 budget.

**Out of scope:**
- Training or fine-tuning foundation models.
- Audio, video and image generation.
- Multilingual PII detection.
- General prompt-injection defence.
- Production-scale or multi-organisation serving.

*OCR was excluded in the proposal and added in FYP-I (Appendix B).*

### 1.5 Report Organization
- **Chapter 2** reviews related work and identifies the gap.
- **Chapter 3** presents the solution, methodology, tools and feasibility.
- **Chapter 4** summarises the requirements (full SRS [@srsdoc]).
- **Chapter 5** summarises the design (full SDS [@sdsdoc]).
- **Chapter 6** reports the work completed, the experimental results and the test plan.
- **Chapter 7** gives the project plan, roles and risks.
- **Chapter 8** concludes and outlines future work.

## 2. Related Work
**Search method:**
- **Sources:** Google Scholar, arXiv, the ACL Anthology, OpenReview and the ACM Digital Library.
- **Keywords:** "LLM routing", "model cascade", "cost-aware LLM", "contextual bandit routing", "item response theory LLM", "privacy-preserving LLM inference", "PII detection", "hybrid local cloud LLM".
- **Period:** 2010–2026 for bandits, 2023–2026 for LLM routing.

More than thirty sources were screened; those that shaped the design are discussed by theme.

### 2.1 Review of Literature
- **Cascades and cost-aware routing.**
  - FrugalGPT introduced learned cascades that try cheap models first [@frugal].
  - AutoMix lets a small model verify its own answer and escalates only when needed, with over 50% lower compute cost [@automix].
  - Cascades decide using a real answer, but hard questions pay twice.
  - Predictive routers decide once before any answer: Hybrid LLM trains a difficulty classifier between two models [@hybrid], and RouteLLM learns from preference data to choose between a strong and a weak model [@routellm]. Both are designed for two models and ignore privacy.
- **Learned multi-model routers.**
  - CARROT predicts each model's accuracy and cost and is statistically optimal [@carrot].
  - MixLLM predicts quality and cost with light models and keeps training online [@mixllm].
  - RouterDC uses contrastive learning [@routerdc], GraphRouter models tasks, queries and models as a graph [@graphrouter], and Arch-Router maps conversations to routes with a small model [@archrouter].
  - NVIDIA's complexity classifier provides task and difficulty labels [@nvidiaclf].
  - These need substantial training data; for few models and a few hundred labelled requests, simple per-model predictors are competitive [@routerarena].
- **Item response theory for routing.**
  - IRT models, from psychometrics, separate an item's difficulty from a respondent's ability [@lord1980].
  - IRT-Router applies this to LLMs: it learns query difficulty and model ability, and adds new models without retraining [@irtrouter].
  - EmbedLLM learns compact model representations from correctness data over 112 models [@embedllm].
  - SmartRoute's Router v2 follows this line, with Bayesian model cards and information-based calibration [@chaloner1995].
- **Bandit and online routing.**
  - Contextual bandits learn only from the chosen action [@sutton]; LinUCB adds an uncertainty bonus to ridge regression [@linucb], with regret guarantees [@oful], and logged propensities allow off-policy evaluation [@ope].
  - PILOT warm-starts LinUCB and treats the budget as a knapsack [@pilot]; ParetoBandit adds a cost penalty, a pacer and forgetting [@pareto]; OrcaRouter fits one ridge model per model offline and updates online [@orca].
  - SmartRoute's Router v1 follows this recipe.
- **Benchmarks and infrastructure.**
  - RouterBench and RouterArena compare routers [@routerbench, @routerarena]. LLMRouter implements 16+ routers behind one interface and finds that "no router dominates every deployment" [@llmrouter].
  - OpenRouter's automatic router shows routing in production [@openrouter].
  - None treat privacy as a constraint.
- **Privacy-aware routing and detection.**
  - PRISM profiles entity sensitivity on the device and chooses between cloud, edge and a perturbed mode [@prism].
  - A dual-vault guard separates secrets before compressing prompts [@langiu], and a policy-driven router for clinical text decides locally whether to send, mask or keep text [@clinical].
  - Conifer runs models locally and routes the rest [@conifer].
  - Detection uses Presidio [@presidio] and GLiNER [@gliner, @glinerpii].

### 2.2 Comparison of Existing Systems
| System | Approach | Strengths | Limitations | Relevance |
|---|---|---|---|---|
| FrugalGPT [@frugal] | Learned cascade | Large savings; uses real answers | Hard queries pay twice; no privacy | Cost-baseline idea |
| RouteLLM [@routellm] | Router from preference data | Strong results; OpenAI-compatible server | Two models; frozen | Shape of the developer API |
| CARROT [@carrot] / MixLLM [@mixllm] | Per-model quality and cost predictors | Many models; cost from prices | Need full-information data | Router v1; split reward |
| IRT-Router [@irtrouter] | Query difficulty × model ability | Interpretable; new models without retraining | No privacy; no organisational policy | Router v2 |
| PILOT [@pilot] / ParetoBandit [@pareto] | LinUCB with priors, budgets, forgetting | Online adaptation within budgets | No privacy | LinUCB with γ and pacer |
| OrcaRouter [@orca] | Ridge per model, then online bandit | Simple, production-oriented | No privacy | Warm start |
| LLMRouter [@llmrouter] | Library of 16+ routers | Broad baselines | No privacy or audit | Future baselines |
| PRISM [@prism] | On-device sensitivity profiling | Entity-level privacy | Not an organisational policy | Privacy as a routing input |
| Clinical privacy router [@clinical] | Local send/mask/keep policy | Policy-driven | Domain-specific; no learning router | Policy before routing |
| **SmartRoute (ours)** | Hard privacy gate and eligibility, then rules / Router v1 / bandits / Router v2 | Privacy never traded; audit; RBAC; one pipeline; calibration of new models | Simulated cloud tiers so far | — |

### 2.3 Research Gap
Existing routers optimise cost and quality. The few privacy-aware routers decide per prompt without an organisational policy, an audit trail or a learning router behind them. No reviewed system combines:
1. **privacy as a hard, fail-closed filter** applied before any routing policy, so exploration can never choose a forbidden model;
2. **organisational control** over who may send confidential content where, with per-message consent and an audit log;
3. **a learning router** compared fairly with rules and a frozen router on the same requests;
4. **routing that survives model replacement** through calibration instead of retraining.

SmartRoute fills this gap and evaluates it honestly:
- paired comparisons with clustered confidence intervals;
- held-out test splits;
- logged propensities;
- a privacy suite reported separately from detector accuracy.

## 3. Proposed Solution and Methodology

### 3.1 Solution Overview
SmartRoute is a gateway on the institution's GPU server (Fig. 1). Users reach it through a web chat; developers through an OpenAI-compatible interface. Every request passes the same pipeline:
1. context and document evidence;
2. the privacy gate (detect, decide, audit);
3. an eligibility filter (privacy, key, health, context window, budget);
4. a routing policy;
5. a final check of the exact outgoing payload;
6. the local tier or a permitted cloud tier.

Ratings flow back into learning. If no tier is permitted, the request is refused with a reason. The superadmin sets the model and key of each tier; Router v2 lets a new model be calibrated with a few questions. **Fig. 1 – Block diagram** (Record §22.2).

### 3.2 Methodology and Development Process
- **Process:** iterative, Scrum-like, with two-week iterations, a shared backlog and supervisor reviews. Changes are merged only after the automated tests pass (234 now); the privacy suite runs after every detector change. Development runs on a laptop with mock models; real runs happen on the lab GPU server and on Kaggle.
- **Data and evaluation methodology (as executed):**
  1. **Baseline (26 Nov, server):** 588 QASPER requests over 120 papers (60/20/20 by paper) answered by three local models standing in for the tiers (simulated cloud prices and latency). A 20-request pilot calibrated C_ref = $0.0075 and L_ref = 10 s; a correctness judge (gemma4:26b, checklist rubric) graded answers; Router v1 was trained on the train split and evaluated on the test split.
  2. **Router v2.0 (29 Nov, Kaggle):** 848 questions (QASPER + 260 general items from MMLU, ARC, GSM8K and Dolly) answered by four models (gpt-oss:20b, qwen3.5:9b, phi4:14b, llama3.2:3b). Free-form answers were graded by two judges (gemma4:26b on all, mistral-small:24b on 30%), the rest automatically. Router v2 was trained, with settings chosen on validation.
  3. **Router v2.1 (30 Nov, Kaggle):** 600 hard items (QuALITY and FinQA documents through the document path; MATH-500; MMLU-Pro; HumanEval and MBPP graded by unit tests in a sandbox), graded without judges; retrained on everything.
  4. **Evaluation:** full-information replay on the held-out test split, with:
     - E1 (same models): routers against single models, the oracle, rules and Router v1 (server weights and retrained), overall and by question type;
     - E2 (a never-seen model swapped into each tier): inherited weights, cold start, calibrated with 20/40/60 questions, full refit, full retrain;
     - E3 (calibration curve).

     Statistics: paired differences with paper-clustered bootstrap intervals [@efron]. The evaluation code was committed before the data existed.
  5. **Privacy:** a 200-case suite (150 must-block, 50 harmless look-alikes), run with regex only (laptop) and with all detectors (server).

### 3.3 Tools and Technologies
| Layer / purpose | Tool / technology | Justification |
|---|---|---|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS, Recharts, react-markdown | Fast, typed interface; themes; charts; Markdown answers |
| Backend | Python, FastAPI, Uvicorn, Pydantic 2, SQLAlchemy 2 | Streaming, validation, ML ecosystem |
| Database | PostgreSQL 16 (SQLite for tests and the current server) | Relational storage with JSON columns |
| Local inference and OCR | Ollama; vLLM with baidu/Unlimited-OCR | Local models on the GPU [@ollama, @vllm, @unlimitedocr] |
| Privacy | Regex with checksums; Presidio; GLiNER-PII | Exact identifiers plus learned names [@presidio, @gliner] |
| Learning and features | NumPy (ridge, LinUCB, IRT, Adam, Laplace); MiniLM embeddings with PCA | Closed-form, fast, inspectable [@sbert] |
| Evaluation | Hugging Face datasets, scikit-learn, pandas; judges via Ollama; own code sandbox | Workloads, grading, statistics |
| Cloud providers | Anthropic, Google Gemini, Azure OpenAI, OpenAI-compatible | Cheap and strong tiers |
| Training platform | Kaggle notebooks (2 × T4) | Free GPU for collection, judging, training |
| Deployment and testing | Docker Compose, NVIDIA Container Toolkit; pytest; GitHub | One-command deployment; 234 tests; version control |

### 3.4 Feasibility Study
| Aspect | Assessment |
|---|---|
| Technical | **Feasible, demonstrated.** The full system is implemented and tested. Real models ran on the lab GPU (RTX 4000 Ada, 20 GB) and on Kaggle (2 × T4); Router v2 was trained and evaluated. Remaining risks are Linux for Docker, PostgreSQL and OCR, and real cloud keys. |
| Operational | **Feasible.** Familiar chat layout; privacy options in the composer; every answer shows its model and reason. Administrators manage users, policy and tiers in Settings; a new model is calibrated with one button. Developers change only the base URL and key. Usability test with five students planned (NFR-016). |
| Economic | **Feasible.** Open-source software; departmental GPU; free Kaggle GPU hours for training (about 20 session hours used across four runs). Cloud spending capped at USD 100 and enforced in software; USD 0 spent so far, since all tiers ran locally. |

## 4. Requirements
### 4.1 Functional Requirements (Summary)
56 functional requirements in eight groups: account and access (FR-001–005), conversation (006–009, 014–016, 056), documents (017–021), privacy and audit (010–013, 022–029, 042), routing and learning (030–034, 047–053), developer API (035–037), administration and tiers (038–041, 045–046), and evaluation tooling (043–044, 054–055). The full list is in SRS §4.4; give a summary table with the key ones (FR-005, FR-013, FR-024, FR-025, FR-027, FR-035, FR-045, FR-047, FR-049).

### 4.2 Non-Functional Requirements (Summary)
23 non-functional requirements:
- **Performance:** overhead < 500 ms; 120 requests/min per user; no model call in routing.
- **Safety:** 0 unauthorised dispatches (met); fail closed; budgets; code only in a sandbox.
- **Security:** scrypt, Fernet, hashed keys, server-side roles, no raw text in the audit, local OCR only, HTTPS.
- **Reliability:** one retry, 60-second unhealthy window, rollback.
- **Usability:** plain refusal reasons, 2-minute first use, WCAG AA.
- **Maintainability:** ≥ 100 tests (234), new providers without code changes, reproducibility (met).
- **Portability:** one Docker Compose command.

### 4.3 Use Case Diagram
**Fig.** Use case diagram with actors and the 18 use cases (SRS §4.2–4.3), including the new UC-SUP-05 (Calibrate a tier's model).

## 5. Design
### 5.1 System Architecture
- **Layered backend with one pipeline** (SDS §3.2):
  - presentation (Next.js, `/v1`);
  - API (FastAPI routers);
  - application (pipeline, context, retention);
  - domain (privacy, routing, tiers, documents);
  - infrastructure (providers, database, security).
- **Deployment** (SDS §3.3): Docker Compose target; the current Windows server; Kaggle for training.
- **Figures:** architecture and deployment diagrams (Record §22.1, §22.9).

### 5.2 Database Design
16 tables (SDS §5.1): users, policy settings and changes, tier slots (model entries), provider credentials, API keys, documents and chunks, chat sessions and messages, routing events, attempts (cost ledger), feedback, confidential events (audit), policy states (Router v1), model cards and event query features (Router v2). **Fig.** ER diagram (Record §22.10).

### 5.3 Key Design Diagrams
- Request pipeline activity diagram (Record §22.2).
- Cloud permission decision (§22.3).
- Chat sequence (§22.7).
- Router v2 model (§22.4) and calibration sequence (§22.5).
- Card state machine (§22.8).
- Training pipeline (§22.6).

### 5.4 User Interface Design
Chat-first interface with a collapsible sidebar, a composer with options, Markdown answers with details and ratings, and settings pages (SDS §5.5.1). **Figures:** screenshots of the chat (light and dark), the route details with the score table, Settings → Models with tier cards and Calibrate, Settings → Policy, and the audit log.

## 6. Preliminary Implementation and Test Plan

### 6.1 Work Completed in FYP-I
- **Gateway and pipeline:** one pipeline for chat, API and benchmark; streaming; retries; cache; budgets; cost ledger.
- **Privacy:**
  - detectors (regex with checksums, Presidio, GLiNER) with false-positive filters;
  - ordered permission decision; eligibility before routing; final outbound check; fail-closed behaviour;
  - sticky confidential sessions; audit without raw text; retention.
- **Access control:** three roles; per-user confidential permission; master switch; per-message consent; API keys with privacy modes.
- **Tiers:** one model per tier set only by the superadmin; organisation keys encrypted; weights carried over when a model changes.
- **Routing:**
  - rules;
  - Router v1 (frozen ridge, epsilon-greedy, LinUCB with forgetting and pacer, versioned with rollback and warm start);
  - Router v2 (IRT difficulty × ability; cards by model identity; Bayesian updates; D-optimal calibration with the Calibrate button; quality floor; OOD check; UCB variant; rating updates; activation script); default policy.
- **Context and documents:** follow-up detection, token-budgeted history, local rolling summaries, history-aware BM25 retrieval, PDF/TXT extraction, OCR client (not run yet).
- **Interfaces:** Next.js chat-first web app (10 pages) and the OpenAI-compatible `/v1` API.
- **Evaluation and training:**
  - workload builders for 11 datasets; resumable outcome collection; two judges with a checklist rubric; sandboxed code grading;
  - Router v1 and v2 training; offline evaluation E1–E3 with clustered bootstrap; privacy suite;
  - results folders with fingerprints; a resumable Kaggle notebook.
- **Quality:** 234 automated tests.

### 6.2 Proof of Concept / Preliminary Results
Use Record §15. Suggested content:
- **Table 1:** Router v1 baseline (server). Every router saved about 98% of cost against always-strong, but the three models were equally correct on QASPER, so the router did not beat the best single model. Under drift, LinUCB kept reward 0.735 against 0.625 for the frozen router.
- **Table 2:** per-model quality on the hard set (models specialise: qwen on documents, phi4 on MMLU-Pro, gpt-oss on maths and code).
- **Table 3:** E1 for Router v2.1:
  - quality 0.706, the highest of all routers;
  - +0.041 reward [+0.010, +0.077] and +0.036 quality against the previous router (server weights);
  - 0.029 reward below Router v1 retrained on the same data, explained by qwen truncations.
- **Table 4:** E2 model swap. After 60 calibration questions, quality +0.098 (local tier) and +0.047 (cheap tier) over inherited weights, close to a full retrain (+0.107, +0.072). Router v1 needs every answer from the new model.
- **Table 5:** privacy suite. 0/150 unauthorised dispatches; names 0/10 with regex only and 10/10 with all detectors; over-blocking 14/50.
- **Figures:** quality vs cost scatter; specialisation bars; calibration curve (Record §21).
- **Honest limits (Record §17):** simulated cloud prices and latency; the strong stand-in is not the strongest and is priced out; qwen truncations; judges instead of humans; no pre-registered protocol document.

### 6.3 Test Plan
| Test level | Scope | Tools | Status |
|---|---|---|---|
| Unit | Detectors, decisions, eligibility, policies, reward, IRT, cards, calibration, scorers, sandbox | pytest | 234 passing |
| Integration | API by role, streaming, documents, `/v1`, tiers, learners, Router v2 in the gateway, end-to-end collection | TestClient, subprocess | Passing |
| Privacy | 200-case suite after every detector change | run_privacy_suite.py | 0/150 unauthorised |
| System | Full stack on the GPU server with real cloud tiers | SETUP.md | FYP-II |
| Performance | Routing overhead, page load, rate limit | events, browser timing | FYP-II |
| Evaluation | E1–E3 done; E4 (drift), E5 (everyday chat), ablations, cost–quality curves, extra baselines | evaluate_router_v2.py | FYP-II |
| Human ratings | 108 blinded answers, two raters, judge agreement | ratings sheet | Pending |
| Acceptance | SRS §8 scenarios; usability test (5 students) | demo, questionnaire | FYP-II |

## 7. Project Plan

### 7.1 Work Breakdown and Timeline
| ID | Work package | Owner | Period | Status |
|---|---|---|---|---|
| A1 | Requirements, tier and provider design | Aman Malik | Aug–Sep 2026 | Done |
| A2 | Gateway, adapters, privacy and eligibility enforcement | Aman Malik | Oct–Nov 2026 | Done |
| A3 | Server integration and baseline run | Aman Malik | Nov 2026–Jan 2027 | Baseline done (26 Nov); Linux and Docker pending |
| A4 | Performance tuning and deployment | Aman Malik | Feb–May 2027 | Planned |
| M1 | Literature review and reward specification | Muhammad Maarij | Aug–Oct 2026 | Done |
| M2 | Calibration, evaluation protocol, Router v2 design and training | Muhammad Maarij | Oct–Nov 2026 | Done (v2.0, v2.1 trained and evaluated) |
| M3 | Learning on real cloud outcomes | Muhammad Maarij | Jan–Feb 2027 | Planned |
| M4 | Experiments (E4, E5, ablations) and statistical analysis | Muhammad Maarij | Mar–May 2027 | Planned |
| T1 | User interface and document processing | Syed Tuaha Ahmed | Aug–Oct 2026 | Done |
| T2 | Privacy and context tests, privacy suite | Syed Tuaha Ahmed | Nov–Dec 2026 | Done (suite run on the server) |
| T3 | Analytics and rating workflow with raters | Syed Tuaha Ahmed | Jan–Mar 2027 | Sheet ready; ratings pending |
| T4 | Regression testing, documentation and demo | Syed Tuaha Ahmed | Apr–May 2027 | Planned |

**Fig.** Gantt chart (FYP-I Aug–Dec 2026; FYP-II Jan–May 2027). **Milestones:**
- Router v1 (baseline) 10 Oct;
- Router v2.0 18 Oct;
- Router v2.1 1 Nov;
- LLM router 20 Nov;
- FYP-I evaluation 7 Dec;
- adaptive router on real cloud tiers 28 Feb;
- experiments complete 30 Apr;
- final defence 31 May.

### 7.2 Team Roles and Responsibilities
| Member | Role | Responsibilities |
|---|---|---|
| Aman Malik (23K-0871) | Systems and integration lead | Gateway, provider adapters, tier slots, privacy enforcement in the pipeline, deployment and server setup, performance |
| Muhammad Maarij (23K-0527) | Research and learning lead | Literature, reward and features, routing policies (Router v1 and v2), calibration, training pipelines, evaluation protocol, statistics |
| Syed Tuaha Ahmed (23K-0713) | Interface and quality lead | Web interface, documents and OCR flow, context tests, privacy suite, analytics and ratings, documentation and demo |

### 7.3 Risk Management
| Risk | L | I | Mitigation | Status |
|---|---|---|---|---|
| Detectors miss names or addresses | M | H | All detectors on the server; labels; local-only mode; suite after each change | Names 10/10 with all detectors |
| Detectors over-block harmless text | M | M | Safe direction; regex-only for structured identifiers (open decision) | Open |
| Cloud spending exceeds USD 100 | M | H | Budgets in software; cost ledger; pilot first | USD 0 spent |
| Provider prices or models change | M | M | Dated prices; tier slots; calibration instead of retraining | Mitigated by Router v2 |
| Stand-in models too similar to show routing | H | M | Hard set (done); real strong cloud model in FYP-II | Partly mitigated |
| Server lacks Docker/Linux (OCR, PostgreSQL) | H | M | WSL2 or a Linux machine; SQLite meanwhile | Open |
| Too few human raters | M | M | Recruit early; blinded sheet ready | Open |
| Research targets not reached | M | M | Report honestly; choose settings on validation only | Ongoing |
| Scope growth | M | M | Freeze features after January | Ongoing |

### 7.4 Plan for FYP-II
- **January 2027:** Linux/WSL2 on the server (Docker, PostgreSQL, OCR); cloud keys for cheap and strong; recalibrate C_ref and L_ref; rerun the privacy suite; human ratings.
- **January–February:** collect outcomes for the real cloud tiers; calibrate or retrain Router v2; detector decision. **Milestone (28 Feb):** adaptive router on real tiers.
- **March–April:** E4 (drift), E5 (everyday chat), ablations, cost–quality curves, LLMRouter baselines; benchmark within about USD 55. **Milestone (30 Apr):** experiments complete.
- **May:** usability test, regression testing, user and administrator guides, final report and demo. **Milestone (31 May):** final defence.

## 8. Conclusion and Future Work

### 8.1 Conclusion
FYP-I went beyond specification to a complete, tested system and a first round of real experiments. SmartRoute enforces privacy as a hard rule:
- zero unauthorised dispatches in 200 cases;
- every confidential request audited without its text;
- refusal rather than a silent cloud fallback.

It routes among three tiers with interchangeable policies. The first server run showed that routing cannot beat the best single model when all models answer equally well, and that an online learner adapts better under drift. That finding led to Router v2, which separates question difficulty from model ability. Trained on 5,792 graded answers over eleven datasets, Router v2.1 achieved the highest quality of all routers and beat the previous router significantly. It also adapts to a replaced model with 60 calibration questions instead of retraining.

The cost objective is met with simulated prices, and the remaining objectives depend on real cloud tiers in FYP-II.

### 8.2 Future Work
- Real cloud tiers, real prices and latency; recollect and recalibrate.
- Mask-then-send with consent [@prism]; Urdu PII detection; the detector over-blocking decision.
- Better cost estimates (per-model output length); calibration that mixes random questions for unusual models.
- Escalation routing (local first, escalate when confidence is low) [@automix]; model-profile starting cards from public benchmarks; EmbedLLM pre-training [@embedllm].
- Baselines from LLMRouter and cost–quality curves [@llmrouter]; a multi-turn evaluation set.
- Shared limiter and cache for several workers; Alembic migrations; HTTPS, backups and monitoring.

## Appendices
**Appendix A – Companion Documents:**
- SRS 1.1;
- SDS 1.1;
- source code and SETUP guide (private repository);
- results folders (`results/2026-11-26_baseline_per_tier_ridge`, `2026-11-29_router_v2`, `2026-11-30_router_v2_hard`);
- the project record (`docs/SmartRoute_Project_Record.md`);
- the offline prototype (`FYP Prototypes/SmartRoute_Prototype.html`).

**Appendix B – Scope Change Note:**
- **The change:** the proposal listed OCR of scanned documents as out of scope. It was added in FYP-I because many course materials and forms are scans or photos.
- **How it is protected:** the OCR model (baidu/Unlimited-OCR) runs on the institution's server through vLLM. The backend refuses any non-local OCR endpoint, strips image metadata before OCR, and treats recognised text as confidential by default.
- **Approval:** needs the supervisor's approval.
- **A second change:** the router family was extended with Router v2 (calibration of new models), which the proposal did not include.

**Appendix C (optional) – Results details:** the three results READMEs and the chart data (Record §21).

---

# Part D. References (IEEE style)

*Entries marked "verify" should be checked against the source before submission.*

- [@frugal] L. Chen, M. Zaharia, and J. Zou, "FrugalGPT: How to use large language models while reducing cost and improving performance," arXiv:2305.05176, 2023.
- [@routellm] I. Ong et al., "RouteLLM: Learning to route LLMs with preference data," arXiv:2406.18665, 2024.
- [@hybrid] D. Ding et al., "Hybrid LLM: Cost-efficient and quality-aware query routing," in Proc. ICLR, 2024, arXiv:2404.14618.
- [@automix] P. Aggarwal et al., "AutoMix: Automatically mixing language models," in Proc. NeurIPS, 2024, arXiv:2310.12963.
- [@carrot] S. Somerstep et al., "CARROT: A cost aware rate optimal router," arXiv:2502.03261, 2025.
- [@mixllm] X. Wang et al., "MixLLM: Dynamic routing in mixed large language models," in Proc. NAACL, 2025, arXiv:2502.18482.
- [@routerdc] S. Chen et al., "RouterDC: Query-based router by dual contrastive learning for assembling large language models," in Proc. NeurIPS, 2024, arXiv:2409.19886.
- [@graphrouter] T. Feng, Y. Shen, and J. You, "GraphRouter: A graph-based router for LLM selections," in Proc. ICLR, 2025, arXiv:2410.03834.
- [@archrouter] Katanemo, "Arch-Router-1.5B," model card and arXiv:2506.16655, 2025.
- [@nvidiaclf] NVIDIA, "prompt-task-and-complexity-classifier," model card, Hugging Face.
- [@irtrouter] W. Song et al., "IRT-Router: Effective and interpretable multi-LLM routing via item response theory," in Proc. ACL, 2025. *(verify author list and arXiv number)*
- [@embedllm] R. Zhuang et al., "EmbedLLM: Learning compact representations of large language models," in Proc. ICLR, 2025, arXiv:2410.02223. *(verify)*
- [@lord1980] F. M. Lord, *Applications of Item Response Theory to Practical Testing Problems*. Hillsdale, NJ, USA: Lawrence Erlbaum, 1980.
- [@chaloner1995] K. Chaloner and I. Verdinelli, "Bayesian experimental design: A review," *Statistical Science*, vol. 10, no. 3, pp. 273–304, 1995.
- [@adam] D. P. Kingma and J. Ba, "Adam: A method for stochastic optimization," in Proc. ICLR, 2015.
- [@linucb] L. Li, W. Chu, J. Langford, and R. E. Schapire, "A contextual-bandit approach to personalized news article recommendation," in Proc. WWW, 2010, pp. 661–670.
- [@ope] L. Li, W. Chu, J. Langford, and X. Wang, "Unbiased offline evaluation of contextual-bandit-based news article recommendation algorithms," in Proc. WSDM, 2011, pp. 297–306.
- [@oful] Y. Abbasi-Yadkori, D. Pál, and C. Szepesvári, "Improved algorithms for linear stochastic bandits," in Proc. NeurIPS, 2011, pp. 2312–2320.
- [@sutton] R. S. Sutton and A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed. MIT Press, 2018.
- [@pilot] P. Panda et al., "Adaptive LLM routing under budget constraints," in Findings of EMNLP, 2025, arXiv:2508.21141.
- [@pareto] "ParetoBandit: Budget-constrained, non-stationary adaptive routing," arXiv:2604.00136, 2026.
- [@orca] Z. Bao et al., "OrcaRouter: A production-oriented LLM router with hybrid offline-online learning," arXiv:2605.30736, 2026.
- [@routerbench] Q. J. Hu et al., "RouterBench: A benchmark for multi-LLM routing system," arXiv:2403.12031, 2024.
- [@routerarena] Y. Lu et al., "RouterArena: An open platform for comprehensive comparison of LLM routers," in Proc. ICLR, 2026, arXiv:2510.00202.
- [@llmrouter] T. Feng et al. (ulab-uiuc), "LLMRouter: Unified infrastructure for developing, evaluating, and deploying LLM routers," arXiv:2608.06867, 2026.
- [@openrouter] OpenRouter, "Auto Router (powered by Not Diamond)," documentation. [Online]. Available: https://openrouter.ai/docs
- [@prism] J. Zhan et al., "PRISM: Privacy-aware routing for adaptive cloud-edge LLM inference via semantic sketch collaboration," in Proc. AAAI, 2026, arXiv:2511.22788.
- [@langiu] A. Langiu, "Privacy guard & token parsimony by prompt and context handling and LLM routing," arXiv:2603.28972, 2026.
- [@clinical] "A policy-driven privacy router for clinical text," in Proc. NeurIPS, 2026.
- [@conifer] Conifer, "Run AI locally, route the rest," product website. [Online]. Available: https://www.conifer.build/
- [@surveyMK] Y. Moslem and J. D. Kelleher, "Dynamic model routing and cascading for efficient LLM inference: A survey," arXiv:2603.04445, 2026.
- [@surveyVR] C. Varangot-Reille et al., "Doing more with less: A survey on routing strategies for resource optimisation in large language model-based systems," arXiv:2502.00409, 2025.
- [@presidio] Presidio contributors, "Presidio: Data protection and de-identification SDK," GitHub repository.
- [@gliner] U. Zaratiana, N. Tomeh, P. Holat, and T. Charnois, "GLiNER: Generalist model for named entity recognition using bidirectional transformer," in Proc. NAACL, 2024.
- [@glinerpii] NVIDIA, "GLiNER-PII," model card, Hugging Face.
- [@sbert] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in Proc. EMNLP-IJCNLP, 2019, pp. 3982–3992.
- [@bm25] S. Robertson and H. Zaragoza, "The probabilistic relevance framework: BM25 and beyond," *Found. Trends Inf. Retr.*, vol. 3, no. 4, pp. 333–389, 2009.
- [@prometheus] S. Kim et al., "Prometheus 2: An open source language model specialized in evaluating other language models," arXiv:2405.01535, 2024.
- [@efron] B. Efron and R. J. Tibshirani, *An Introduction to the Bootstrap*. Chapman & Hall, 1993.
- [@ollama] Ollama, "Ollama." [Online]. Available: https://ollama.com
- [@vllm] W. Kwon et al., "Efficient memory management for large language model serving with PagedAttention," in Proc. SOSP, 2023.
- [@unlimitedocr] Baidu, "Unlimited-OCR," model card, Hugging Face.
- [@qasper] P. Dasigi et al., "A dataset of information-seeking questions and answers anchored in research papers," in Proc. NAACL-HLT, 2021, pp. 4599–4610.
- [@mmlu] D. Hendrycks et al., "Measuring massive multitask language understanding," in Proc. ICLR, 2021.
- [@arc] P. Clark et al., "Think you have solved question answering? Try ARC, the AI2 Reasoning Challenge," arXiv:1803.05457, 2018.
- [@gsm8k] K. Cobbe et al., "Training verifiers to solve math word problems," arXiv:2110.14168, 2021.
- [@dolly] Databricks, "databricks-dolly-15k" dataset and "Free Dolly" announcement, 2023.
- [@quality] R. Y. Pang et al., "QuALITY: Question answering with long input texts, yes!," in Proc. NAACL, 2022.
- [@finqa] Z. Chen et al., "FinQA: A dataset of numerical reasoning over financial data," in Proc. EMNLP, 2021.
- [@math] D. Hendrycks et al., "Measuring mathematical problem solving with the MATH dataset," in Proc. NeurIPS Datasets and Benchmarks, 2021.
- [@prm800k] H. Lightman et al., "Let's verify step by step," in Proc. ICLR, 2024 (source of the MATH-500 subset).
- [@mmlupro] Y. Wang et al., "MMLU-Pro: A more robust and challenging multi-task language understanding benchmark," in Proc. NeurIPS Datasets and Benchmarks, 2024.
- [@humaneval] M. Chen et al., "Evaluating large language models trained on code," arXiv:2107.03374, 2021.
- [@mbpp] J. Austin et al., "Program synthesis with large language models," arXiv:2108.07732, 2021.
- [@ieee830] IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications, 1998.
- [@ieee1016] IEEE Std 1016-2009, IEEE Standard for Information Technology – Systems Design – Software Design Descriptions, 2009.
- [@srsdoc] SmartRoute team, "Software Requirements Specification: SmartRoute," v1.1, FAST School of Computing, NUCES Karachi, Dec. 2026.
- [@sdsdoc] SmartRoute team, "Software Design Specification: SmartRoute," v1.1, FAST School of Computing, NUCES Karachi, Dec. 2026.
- [@proposal] A. Malik, M. Maarij, and S. T. Ahmed, "SmartRoute: Privacy constrained contextual bandit routing for hybrid local and cloud LLMs," FYP proposal, FAST School of Computing, NUCES Karachi, Sep. 2026.

---

# Part E. Figure and table checklist

**Figures:**
| # | Figure | Source | Used in |
|---|---|---|---|
| 1 | Context diagram | Record §22.1 | SRS §2.3, SDS §3.1, Report §3.1 |
| 2 | Request pipeline (activity) | Record §22.2 | SDS §5.3.4, Report §3.1, §5.3 |
| 3 | Cloud permission decision | Record §22.3 | SDS §5.4, Report §5.3 |
| 4 | Use case diagram | SRS §4.2 (draw) | SRS §4.2, Report §4.3 |
| 5 | Functional hierarchy | SRS §4.1 (draw) | SRS §4.1 |
| 6 | Layered software architecture / components | SDS §3.2 (draw) | SDS §3.2, Report §5.1 |
| 7 | Deployment (target and current) | Record §22.9 | SDS §3.3 |
| 8 | ER diagram | Record §22.10 | SDS §5.1.1, Report §5.2 |
| 9 | Class diagram | SDS §5.2 (draw) | SDS §5.2 |
| 10 | DFD level 0 and level 1 | SDS §5.3.1 (draw) | SDS §5.3.1 |
| 11 | Chat sequence | Record §22.7 | SDS §5.3.2 |
| 12 | Calibration sequence | Record §22.5 | SDS §5.3.2, Report §5.3 |
| 13 | Card state machine | Record §22.8 | SDS §5.3.3 |
| 14 | Router v2 model | Record §22.4 | SDS §5.4, Report §3.1 |
| 15 | Training pipeline | Record §22.6 | SDS §5.3.4, Report §3.2 |
| 16 | Gantt chart | Report §7.1 (draw) | Report §7.1 |
| 17 | Quality vs cost scatter | Record §21 | Report §6.2 |
| 18 | Model specialisation bars | Record §21 | Report §6.2 |
| 19 | Calibration curve | Record §21 | Report §6.2 |
| 20 | Screenshots: chat (light/dark), route details, Models, Policy, Audit | `FYP Prototypes/` or the app | SDS §5.5.1, Report §5.4 |

**Tables:** stakeholders, user classes, business rules, interfaces, FR, NFR, acceptance, RTM, data dictionary, API, policy defaults, comparison of systems, tools, feasibility, results (Record §15), WBS, roles, risks.
