# SmartRoute: content for the FYP-I reports (SRS, SDS, Final Report)

This file holds the content of the three FAST FYP-I documents. Each part follows its template exactly, section by section and table by table:

* Part A is the Software Requirements Specification (SRS).
* Part B is the Software Design Specification (SDS).
* Part C is the FYP-I Final Report.

Copy each section into its template. Then add the figures listed in Part E. There is no Part D: the reference lists now sit inside each document. Results and chart data come from the companion record [SmartRoute_Project_Record.md](SmartRoute_Project_Record.md), cited as "Record §n".

**How to read this file**

* Citations use IEEE numbers. Each document numbers its own references [1], [2] and so on in order of first citation, and its reference list is at its end, as the templates ask.
* Text in square brackets that starts with "Fill in" is for the team to complete. Everything else is ready to use.
* Everything stated as done is built and tested. Anything not run yet says so.
* Test case IDs are shared by all three documents. TC-001 to TC-057 test FR-001 to FR-057. TC-101 to TC-124 test NFR-001 to NFR-024.

---

## Part 0. Front matter shared by all three documents

**Cover page fields**

| Field | Value |
|---|---|
| Project title | SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs |
| Short title | SmartRoute |
| Version | SRS 1.1, SDS 1.1, Final Report 1.1 |
| Project code | [Fill in: code assigned by the FYP office] |
| Supervisor | Dr. Farrukh Salim Sheikh |
| Co-Supervisor | N/A |
| Project team | Aman Malik (23K-0871), Muhammad Maarij (23K-0527), Syed Tuaha Ahmed (23K-0713) |
| Submission date | [Fill in: DD Month YYYY] |
| Institution | FAST School of Computing, National University of Computer and Emerging Sciences, Karachi Campus |
| Repository | github.com/maarijimran/smartroute (private) |

**Document History** (the same rows go in the SRS and the SDS)

| Version | Name of person | Date | Description of change |
|---|---|---|---|
| 1.0 | [Fill in: team member's name] | Nov 2026 | Document created as the first complete draft |
| 1.1 | [Fill in: team member's name] | [Fill in: DD/MM/YY] | Added the server results, the tier slots, Router v2.0 and v2.1 and the hard set evaluation. Updated the requirements and the design to match. |

**Distribution List** (SRS)

| Name | Role | Date sent |
|---|---|---|
| Dr. Farrukh Salim Sheikh | Supervisor | [Fill in] |
| N/A | Co-Supervisor | Not applicable |

**Document Sign-Off** (SRS and SDS)

| Version | Sign-off authority | Signature | Sign-off date |
|---|---|---|---|
| 1.1 | Supervisor (Dr. Farrukh Salim Sheikh) | | |

**List of Abbreviations** (use in all three documents)

| Abbreviation | Full Form |
|---|---|
| API | Application Programming Interface |
| AUC | Area Under the ROC Curve |
| BM25 | Best Matching 25, a word based search method |
| CNIC | Computerised National Identity Card |
| DFD | Data Flow Diagram |
| ER | Entity Relationship |
| EWMA | Exponentially Weighted Moving Average |
| FR | Functional Requirement |
| GPU | Graphics Processing Unit |
| IPS | Inverse Propensity Scoring |
| IRT | Item Response Theory |
| JWT | JSON Web Token |
| LinUCB | Linear Upper Confidence Bound, a bandit method |
| LLM | Large Language Model |
| NFR | Non-Functional Requirement |
| OCR | Optical Character Recognition |
| OOD | Out of Distribution |
| PCA | Principal Component Analysis |
| PII | Personally Identifiable Information |
| QASPER | Question Answering on Scientific Research Papers, a dataset |
| RBAC | Role Based Access Control |
| RQ | Research Question |
| SDS | Software Design Specification |
| SRS | Software Requirements Specification |
| SSE | Server Sent Events |
| UCB | Upper Confidence Bound |
| UI | User Interface |
| USD | United States Dollar |

---

# Part A. Software Requirements Specification (SRS)

The template follows IEEE Std 830 [1]. Use the cover page, Document History, Distribution List and Document Sign-Off from Part 0.

## 1. Introduction

### 1.1 Purpose of Document

This SRS states the functional and non-functional requirements of SmartRoute version 1.1. SmartRoute is a gateway that sends each request for a large language model to a local model or to a cloud model. It decides with fixed rules or with a learned router. Confidential content stays on the institution's server unless an accountable person allows otherwise. This document is the agreed basis for the design in the SDS [2] and for implementation and testing.

### 1.2 Intended Audience

| Audience | How they use this document |
|---|---|
| Supervisor / Co-supervisor | Review and approve the requirements and the OCR scope change |
| Project team (designer, developer, tester) | Basis for the SDS, the code, the test cases and the evaluation protocol |
| Evaluation committee / jury | Assess the scope and completeness and how the research questions are supported |
| Future maintainers and the lab administrator | Learn what the deployed system must do, its limits and where it runs |

### 1.3 Definitions, Acronyms and Abbreviations

The abbreviations are in the shared table in Part 0. Copy that table here, then add these terms.

| Term | Definition |
|---|---|
| SRS | Software Requirements Specification |
| LLM | A neural network that writes text from a prompt |
| Local model | A model served on the institution's own GPU server through Ollama. Requests to it never leave the server. |
| Cloud model | A model reached over the internet through a provider API such as Anthropic, Google Gemini, Azure OpenAI or an OpenAI compatible service |
| Tier | One of three model slots: local, cheap (low cost cloud) and strong (high capability cloud). Each tier holds exactly one model. |
| Routing, router | Choosing which tier answers a request. The router is the part that makes the choice. |
| Eligible set | The tiers still allowed for a request after the privacy, key, health, context window and budget checks |
| Contextual bandit | A learning method that picks one action (a model) for each request and learns only from that action's result [3] |
| Epsilon greedy | A bandit policy that usually picks the best predicted model. With a small probability ε it tries another eligible model. |
| LinUCB | A bandit policy that adds an uncertainty bonus to each model's predicted score [3] |
| Ridge regression | Linear regression with an L2 penalty. Router v1 predicts each tier's answer quality with one. |
| Router v1 | The baseline router. It keeps one ridge model per tier as fixed ("frozen") weights, and its bandits start from those weights. |
| Router v2 | The router that predicts quality from the difficulty of a request and the ability of each model, using Item Response Theory [4] |
| LLM router | A routing policy in which a small local model reads a structured prompt and names one eligible model |
| Model card | A model's ability numbers and their uncertainty in Router v2 |
| Calibration | Asking a new model 20 to 60 automatically scored questions to fit its card instead of retraining |
| Quality floor | The lowest predicted quality a model may have for a request while another model reaches it |
| Propensity | The probability with which the policy chose the logged action. Off policy evaluation needs it [5]. |
| PII | Personal data such as CNIC numbers, phone numbers and names |
| CNIC | Pakistan's 13 digit national identity number, often written 00000 0000000 0 with separators |
| OCR | Reading text from photos and scanned pages |
| Abstention | Refusing to answer with a reason when no model is allowed |
| C_ref, L_ref | The reference cost ($0.0075) and latency (10 s) that scale the cost and latency terms of the reward |
| SSE | Server sent events: streaming from the server to the browser in one direction |
| QASPER | A public dataset of questions about NLP research papers [6] |

### 1.4 Document Conventions

* Font: Arial, 12 pt for headings and 10 pt for body text. Sections are numbered by level.
* Requirement IDs: FR-### for functional requirements and NFR-### for non-functional requirements. Use cases are UC-<ROLE>-## with the roles USER, DEV, ADM, SUP, SYS and RES. Business rules are BR-##. Test cases are TC-###.
* Priority follows MoSCoW: Must have, Should have, Could have and Won't have (this release).
* "Shall" marks a mandatory requirement and "should" a desirable one. Each requirement is one testable statement.
* Money is in US dollars. Token prices are per million tokens and carry the date they were set.

## 2. Overall Description

### 2.1 Project Background

Students and researchers use LLMs to explain ideas, summarise papers, answer questions about documents, solve problems and write code. These requests differ a lot in difficulty, length and confidentiality.

* A strong cloud model answers almost everything well. It also costs the most and is slower. It sends every prompt to an outside provider, including identity numbers and unpublished drafts.
* A local model on the institution's GPU keeps data in house and has no API fees. It is weaker on some tasks.

Model routing studies the choice between such models. Cascades try cheap models first [7]. Learned routers predict which model is good enough [8], [9]. Item response routers separate the difficulty of a question from the ability of a model [4]. Surveys note that most routers balance cost and quality but ignore how sensitive a prompt is [10], [11]. SmartRoute is the final year project of the team on the cover, supervised by Dr. Farrukh Salim Sheikh. It follows the approved proposal [12].

### 2.2 Problem Statement

For each academic request the system must pick an available model that gives the most useful answer. It must respect the privacy policy, the request's context, its privacy label, the budget and each model's capacity. It must choose before the answer's quality is known, and feedback arrives late and incomplete. Today these problems remain:

* **P1 Cost.** Sending every request to the strongest model wastes money on easy questions (O1).
* **P2 Privacy.** Confidential content can reach cloud providers with no control or record by the organisation (O3, O4).
* **P3 No adaptation.** Fixed rules cannot follow changes in the request mix, latency or quality. A learned router tied to one model must be retrained when that model is replaced (O2, O6).
* **P4 Opacity.** Users cannot see which model answered, why it was chosen or what it cost (O4).
* **P5 Integration.** Developers have no single API that applies the same controls (O5).

### 2.3 Product Perspective

SmartRoute is a new and standalone system. It sits between users and language models and replaces no existing system. It depends on Ollama for the local model [13], on vLLM serving the OCR model [14], [15] and on the cloud providers' APIs. Figure 1 shows the system with its users, developer applications, the local model server, the OCR server and the cloud providers.

**[Insert context diagram]** Figure 1: Context diagram showing the system and its external entities (Record §22.1)

### 2.4 Product Functions

* Chat with streamed Markdown answers, conversation context, attached documents and visible route details (model, cost, latency and score breakdown).
* Document upload with local text extraction. Photos and scanned pages are read by local OCR: Tesseract on the CPU, or the Unlimited-OCR model on the GPU server (not run yet).
* Local detection of confidential content and a strict privacy gate. The gate uses a permission per user, consent per message and a cloud master switch.
* An audit log of every confidential request that never stores its text.
* Three tiers with one model each, set only by the superadmin. Each tier's organisation key is stored encrypted.
* Routing with seven interchangeable policies behind fixed limits: rules, Router v1 (frozen ridge, epsilon greedy and LinUCB), Router v2 (calibrated and calibrated UCB) and the LLM router, in which a small local model makes the choice.
* Router v2 model cards. A new tier model is calibrated with 20 to 60 questions instead of retraining. Cards keep learning from ratings.
* Learning from rated answers, with saved versions of the learner state and rollback.
* An OpenAI compatible router API that uses SmartRoute API keys.
* Administration of users and roles, the policy and its history, tiers, the audit log and analytics.
* Evaluation tooling: workload builders, outcome collection, judges, code grading in a sandbox, training, statistical evaluation, the privacy suite and result snapshots.

### 2.5 Project Scope

**In scope:**

* English prompts. PDF and TXT files up to 10 MB and 100 pages. Photos and scanned pages through local OCR, up to 20 pages per upload.
* Document questions, summaries, explanations, general chat, maths, reasoning and code questions, all with conversation context.
* One local model and two cloud tiers through common adapters for Anthropic Claude, Google Gemini, Azure OpenAI and OpenAI compatible services.
* One organisation with three roles, deployed under supervision in a lab on one GPU server.
* The evaluation protocol: QASPER requests plus general and hard sets, a 200 case privacy suite and a USD 100 cloud budget.

**Not in scope:**

* Training or fine tuning foundation models. This needs far more compute than the project has.
* Audio, video and image generation, and image understanding beyond OCR. The project is about text requests.
* PII detection in other languages. Urdu is future work.
* General defence against prompt injection and autonomous tool use. These are separate research problems.
* Serving at production scale or for many organisations. The project targets one lab server.

*Change from the proposal:* the proposal left out OCR of scanned documents. The team added it. It runs only on the institution's server and needs the supervisor's approval (Appendices).

### 2.6 Project Objectives

* **O1** Cut the mean API cost of cloud eligible requests by at least 20% against always using the strong cloud model. The lower 95% confidence bound of the paired quality difference must stay above −0.05 (RQ1).
* **O2** Show whether a router that keeps learning gives more value than fixed rules and a frozen learned router when the task mix or latency changes (RQ2).
* **O3** Record zero unauthorised cloud dispatches in the 200 case privacy suite and report detector precision and recall separately (RQ3).
* **O4** Log every confidential request with its decision but without the raw text. Show the model, reason, tokens, cost and latency for every answer.
* **O5** Keep the median routing overhead below 500 ms. Offer the same controls through an OpenAI compatible API.
* **O6** Let the superadmin replace a tier's model without retraining the router from scratch. This objective was added during FYP-I.

### 2.7 Stakeholders

| Stakeholder | Interest / role | Key concerns |
|---|---|---|
| Students and researchers | Main users of the chat | Good answers, privacy of their documents, speed |
| Lab administrator (admin) | Manages accounts and reviews usage and the audit log | Accountability and simple administration |
| Department or data owner (superadmin) | Sets the privacy policy, tier models, keys and budgets | No data leaves the institution without approval, and costs stay under control |
| Developers in the lab | Call the router API from their own applications | Works with existing SDKs and gives clear errors |
| Supervisor and FYP committee | Evaluate the project | Sound method and honest results |
| Cloud providers | Supply the cloud models | Valid keys and usage within limits |

### 2.8 User Classes and Characteristics

| User class | Description | Technical skill | Main functions used |
|---|---|---|---|
| User | A student or researcher with an account | Low to Medium | Chat, documents, privacy options, ratings, SmartRoute API keys, own analytics |
| Admin | The lab administrator | Medium | User accounts, the audit log, analytics |
| Superadmin | The organisation's data owner | Medium to High | Policy, confidential permissions, tier models and keys, calibration, learner versions |
| Developer application | A program that calls the router API with a SmartRoute key | High (its author) | Chat completions and feedback |
| Researcher | A team member who runs the evaluation scripts on the server or on Kaggle | High | Workloads, outcome collection, grading, training, evaluation, the privacy suite |

### 2.9 Operating Environment

* **Target server:** Linux with Docker Engine, Docker Compose and the NVIDIA Container Toolkit. One NVIDIA GPU. PostgreSQL 16.
* **Current lab server:** Windows 11 with an NVIDIA RTX 4000 Ada (20 GB) and 32 GB RAM, without Docker. The backend runs from a Python virtual environment with SQLite. Model files are stored on drive D:. Docker, PostgreSQL and the Unlimited-OCR model need Linux or WSL2.
* **Clients:** a current Chrome, Edge or Firefox. The layout adapts to the screen. Developer applications can run on any platform that speaks HTTPS and JSON.
* **Network:** the lab network or the campus VPN. Outbound HTTPS to cloud providers. HTTPS for client traffic once deployed.
* **Development:** a Windows laptop with Python and Node, SQLite and mock models. No model runs on the laptop. Heavy training runs on Kaggle with 2 T4 GPUs.
* **Demonstration:** the backend also runs on Kaggle with 2 T4 GPUs, and the laptop frontend reaches it through a Cloudflare tunnel. Ollama there serves only the local model (gpt-oss:20b) and the router model (qwen3:1.7b). OCR uses Tesseract on the CPU. When a Gemini key is given, the cheap and strong tiers are Gemini Flash-Lite and Gemini Flash on Google's free tier.

### 2.10 Design and Implementation Constraints

* The cloud budget for the whole project is USD 100: pilot 15, benchmark 55, adaptive experiments 15 and contingency 15.
* The local model must fit on the GPU together with the privacy detectors, and with the OCR model when it is on.
* Privacy is enforced as a strict filter before any routing decision. It is never a term in the reward.
* Detection, parsing, retrieval, OCR, feature extraction and learning run inside the institution's server.
* Code written by models during evaluation runs only in a disposable sandbox and never on the server.
* The gateway uses Python (FastAPI) and the web interface uses Next.js, as approved in the proposal.
* Schedule: FYP-I runs August to December 2026 and FYP-II runs January to May 2027.

### 2.11 Assumptions and Dependencies

**Assumptions:**

* The server is not compromised. The threat model covers routing mistakes and not a hostile host.
* Users label documents honestly. Detectors cannot recognise every sensitive meaning, so labels and local only mode stay essential.
* Cloud providers keep to their published API terms and prices during the experiments.

**Dependencies:**

* Ollama and vLLM. Presidio [16] and GLiNER [17], [18]. sentence-transformers [19].
* The datasets QASPER [6], MMLU [20], ARC [21], GSM8K [22], Dolly [23], QuALITY [24], FinQA [25], MATH-500 [26], [27], MMLU-Pro [28], HumanEval [29] and MBPP [30].
* Cloud provider APIs, which have rate limits and changing prices. The Gemini free tier used in the demo allows only a few requests per minute, and Google may use its prompts, so it is used with demo data only. Hugging Face and GitHub for downloads. Kaggle for training runs.

### 2.12 Business Rules

| ID | Rule | Source |
|---|---|---|
| BR-01 | Confidential content may go to a cloud model only if the superadmin permits that user (or the organisation default allows it). When consent is required the user must also consent for that message. | Organisational policy |
| BR-02 | Switching the cloud off with the master switch overrides every user consent. | Organisational policy |
| BR-03 | Only the superadmin may change roles, confidential permissions, the policy, tier models and provider keys. Admins manage ordinary users only. Users cannot add, change or remove models or provider keys. | Organisational policy |
| BR-04 | Uploaded documents are confidential unless the uploader declares them public. | Team decision |
| BR-05 | Every confidential request is recorded in the audit log. The raw text is never stored there. | Organisational policy |
| BR-06 | If no model is allowed the request is refused with a reason. There is no silent cloud fallback. | Proposal |
| BR-07 | Spending stops at the configured monthly budgets for each user and for the platform. | Proposal |
| BR-08 | Each tier holds exactly one model. Switching on a second model in a tier is refused. | Team decision |
| BR-09 | Replacing a tier's model keeps that tier's trained router weights. Router v2 cards follow the model's identity. | Team decision |

### 2.13 Legal, Ethical and Regulatory Requirements

* **Privacy and data protection.** Personal data is detected and kept local by default. Retention is limited: chat content after 60 minutes of inactivity unless kept, metadata after 30 days and audit rows after 365 days. Pakistan's draft Personal Data Protection Bill is followed as guidance.
* **Licensing.** Model and dataset licences are recorded (Record §11). NVIDIA models use the NVIDIA Open Model License. Datasets are cited and are not shared beyond the compressed experiment files in the private repository.
* **Ethics.** The evaluation uses public datasets and made up identifiers. Human raters take part by choice. Results are reported honestly, including targets not met and changes made after the fact.
* **Provider terms.** Cloud use follows each provider's terms. Only the superadmin manages the organisation's keys.

## 3. External Interface Requirements

SmartRoute connects to users through a browser, to developer applications through the router API and to model servers and cloud providers through their APIs. Figure 1 in Section 2.3 shows these external entities.

### 3.1 User Interfaces

* **Layout.** The chat comes first. A collapsible sidebar holds only New chat, the recent chats and the account menu (Settings, Light, Dark or System theme and Sign out). Everything else is under Settings.
* **New chat.** A new chat opens on a greeting with the message box in the centre. The box offers "+" for files, an options menu (Local only, Confidential, Consent and Keep history) and a model picker. The first message creates the chat and the address becomes `/chat?c=<id>` without breaking the stream.
* **Answers.** Answers appear as Markdown with copy, rate and details buttons. Details show the chosen model, the excluded models with reasons and a score table (predicted quality with uncertainty, cost and latency terms and the quality floor). Refusals have their own style and show the reason.
* **Settings, Models (superadmin).** One card per tier shows the provider, model, key hint, card status and a **Calibrate** button.
* **Themes and colours.** Light, dark and system themes. The light theme uses only Navy (#13294B) and White, and every shade is a mix of the two. The dark theme uses Ink (#101820) surfaces with Signal yellow (#FEE715) accents and off white text (#F3F2E7). Serif type for answers and headings.
* **Wording.** Labels have one or two words and no "AI" wording. Text contrast meets WCAG 2.1 AA.
* **Errors.** A message says what happened and what to do, for example "File larger than 10 MB".

### 3.2 Hardware Interfaces

Not applicable beyond Section 2.9. SmartRoute uses the GPU only through Ollama and vLLM and has no direct hardware interface. Clients need only a browser.

### 3.3 Software Interfaces

| External software / API | Version | Purpose | Data exchanged |
|---|---|---|---|
| PostgreSQL (SQLite for tests and on the current server) | 16 | Persistent storage | Users, sessions, documents, events, audit rows, policy, learner state, model cards |
| Ollama | Current stable | Local LLM inference, the LLM router's model and the stand in tiers | Chat messages in. Streamed text and token counts out. |
| vLLM serving baidu/Unlimited-OCR | Not pinned yet | OCR of images and scanned pages on the GPU server (not run yet) | PNG in. Text out. |
| Tesseract OCR program | Installed program, English | OCR of images and scanned pages on the CPU, used in the Kaggle demo | PNG in. Text out. |
| Anthropic Messages API | v1 | Cloud model | Permitted messages out. Text and token usage back, with prompt caching. |
| OpenAI compatible APIs (OpenAI, Gemini and others) | v1 | Cloud models. Gemini Flash-Lite and Flash in the Kaggle demo. | Permitted messages out. Text and token usage back. |
| Azure OpenAI | Dated API version | Cloud model | Permitted messages out. Text and token usage back. |
| Presidio with spaCy en_core_web_lg, and GLiNER (nvidia/gliner-pii) | Pinned in requirements-ml.txt | Local entity detection | Text in. Entity spans out. |
| sentence-transformers all-MiniLM-L6-v2 | Pinned | Local request embeddings for features | Text in. A 384 dimensional vector out, of which 16 PCA dimensions are kept. |

### 3.4 Communication Interfaces

* All REST endpoints use HTTPS with JSON. Streamed answers use server sent events, in the chat and in the router API when `stream=true`.
* Bearer authentication. The web interface uses a signed JWT that lasts 8 hours. The router API uses SmartRoute API keys with the prefix `sr-`.
* The `/v1` endpoints follow the OpenAI Chat Completions format. Existing SDKs work after changing only the base URL and the key.
* There is no email or SMS. The OCR and local model servers can be reached only on the private network.

## 4. Functional Requirements

### 4.1 Functional Hierarchy

Every feature below has requirements in Section 4.4 and at least one use case in Section 4.3.

1. **Account and access** (UC-USER-01, UC-ADM-01, UC-SUP-01)
   * 1.1 Sign in and register
   * 1.2 Roles
   * 1.3 User management
   * 1.4 Confidential permission
2. **Conversation** (UC-USER-02, UC-USER-05, UC-USER-06)
   * 2.1 Sessions
   * 2.2 Streaming
   * 2.3 Context and history
   * 2.4 Route details
   * 2.5 Ratings
3. **Documents** (UC-USER-03)
   * 3.1 Upload
   * 3.2 Text extraction
   * 3.3 OCR
   * 3.4 Labels
   * 3.5 Retrieval
4. **Privacy** (UC-USER-04, UC-SYS-01, UC-ADM-02)
   * 4.1 Detection
   * 4.2 Permission decision
   * 4.3 Eligibility
   * 4.4 Final check
   * 4.5 Fail closed behaviour
   * 4.6 Audit
   * 4.7 Retention
5. **Routing** (UC-SYS-01, UC-SUP-02, UC-SUP-03, UC-SUP-05)
   * 5.1 Tiers
   * 5.2 Policies (rules, Router v1, Router v2)
   * 5.3 Learning
   * 5.4 Versions
   * 5.5 Calibration
6. **Developer API** (UC-DEV-01, UC-DEV-02, UC-USER-07)
   * 6.1 Chat completions
   * 6.2 Models
   * 6.3 Feedback
   * 6.4 API keys
7. **Administration** (UC-SUP-02, UC-SUP-04, UC-USER-08)
   * 7.1 Policy and its history
   * 7.2 Tiers and keys
   * 7.3 Analytics
8. **Evaluation tooling** (UC-RES-01)
   * 8.1 Workloads
   * 8.2 Outcome collection
   * 8.3 Grading
   * 8.4 Training
   * 8.5 Evaluation
   * 8.6 Privacy suite
   * 8.7 Result snapshots

### 4.2 Use Case Diagram

**Actors**

* Primary: User, Admin, Superadmin, Developer application and Researcher.
* Secondary: Local model server and Cloud LLM provider.
* Admin and Superadmin generalise User, and Superadmin generalises Admin.

**Use cases**

* User: UC-USER-01 to UC-USER-08.
* Developer application: UC-DEV-01 and UC-DEV-02.
* Admin: UC-ADM-01 and UC-ADM-02.
* Superadmin: UC-SUP-01 to UC-SUP-05.
* System: UC-SYS-01. UC-USER-02, UC-DEV-01 and UC-SUP-05 include it.
* Researcher: UC-RES-01.

**[Insert use case diagram showing all actors and use cases]** Figure 2: Use case diagram

### 4.3 Use Case Descriptions

#### UC-USER-01: Sign in or register

| Field | Value |
|---|---|
| Use case ID | UC-USER-01 |
| Use case name | Sign in or register |
| Actor(s) | User. Admin and Superadmin also use it. |
| Priority | Must |
| Description | Lets a person sign in with email and password, or create an account when self registration is on. |
| Trigger | The person opens the sign in page. |
| Pre-conditions | For sign in, the account exists and is active. |
| Post-conditions | The user holds a valid access token and a new chat is open. |
| Related requirements | FR-001, FR-002, NFR-007 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Opens the sign in page. | Shows the email and password fields. |
| 2 | Enters the email and password and submits. | Checks the scrypt hash and the active flag. |
| 3 | None | Issues a token that lasts 8 hours and opens a new chat. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The person chooses Create account while self registration is off. | Says that registration is off and asks them to contact an administrator. |
| 2a | The credentials are wrong. | Shows "Incorrect email or password". |
| 2b | The account is disabled. | Shows "This account has been disabled". |

#### UC-USER-02: Send chat message

| Field | Value |
|---|---|
| Use case ID | UC-USER-02 |
| Use case name | Send chat message |
| Actor(s) | User. Secondary: Local model server and Cloud LLM provider through UC-SYS-01. |
| Priority | Must |
| Description | Lets a user ask a question and read a streamed answer with its route details. |
| Trigger | The user presses Send or Enter in the message box. |
| Pre-conditions | The user is signed in. |
| Post-conditions | The answer, its route details and the routing event are stored. The chat appears in Recents. |
| Related requirements | FR-006, FR-007, FR-009, FR-013, FR-014, FR-021, FR-042, FR-056 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Types a message and sends it. | Creates the chat session on the first message. |
| 2 | None | Routes the request (includes UC-SYS-01). |
| 3 | None | Streams the answer and shows the model, latency, cost and tokens. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 2a | No model is eligible. | Shows a refusal with the reason. No model is called. |
| 3a | The model fails. | Retries once with another eligible model, or shows the failure. |
| 3b | The user presses Stop. | Stops streaming and marks the answer as stopped. |

#### UC-USER-03: Upload document

| Field | Value |
|---|---|
| Use case ID | UC-USER-03 |
| Use case name | Upload document |
| Actor(s) | User. Secondary: the local OCR server. |
| Priority | Must |
| Description | Lets a user attach a PDF, a text file, a photo or a scanned page so that answers can use its text. |
| Trigger | The user chooses "+" then Upload file, or opens Settings then Files. |
| Pre-conditions | The user is signed in. |
| Post-conditions | The document and its chunks are stored with a label and attached to the chat. |
| Related requirements | FR-017, FR-018, FR-019, FR-020, FR-021 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Selects a file. | Checks the type and the size (10 MB and 100 pages). |
| 2 | None | Extracts the text. Photos and scanned pages are encoded again to strip metadata and then read by local OCR. |
| 3 | None | Splits the text into chunks, labels it confidential by default and shows a chip for the file. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The file is too large or of an unsupported type. | Rejects it and states the limit or the accepted types. |
| 2a | OCR is off or unavailable. | Returns HTTP 503 "OCR unavailable" and stores nothing. |
| 2b | OCR finds fewer than 3 readable words in an image. | Refuses the image with a clear message. |

#### UC-USER-04: Set privacy mode and consent

| Field | Value |
|---|---|
| Use case ID | UC-USER-04 |
| Use case name | Set privacy mode and consent |
| Actor(s) | User |
| Priority | Must |
| Description | Lets a user keep a chat local, mark a message confidential or give consent for one message. |
| Trigger | The user opens the options menu in the message box. |
| Pre-conditions | The user is signed in and a chat is open. |
| Post-conditions | The setting applies to the next message. Local only applies to the whole chat. Consent is cleared after the message. |
| Related requirements | FR-010, FR-011, FR-012 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Opens the options menu. | Shows Local only, Confidential, Consent (if permitted) and Keep history. |
| 2 | Switches an option on. | Shows the option as a tag that can be removed. |
| 3 | Sends the message. | Applies the setting in the privacy gate and clears consent after the message. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The cloud is switched off. | Shows "Cloud off". Local only cannot be turned off. |
| 1b | The user is not permitted to send confidential content to the cloud. | Does not show Consent. |

#### UC-USER-05: View route details

| Field | Value |
|---|---|
| Use case ID | UC-USER-05 |
| Use case name | View route details |
| Actor(s) | User |
| Priority | Must |
| Description | Lets a user see which model answered, why it was chosen and what it cost. |
| Trigger | The user presses the details button under an answer. |
| Pre-conditions | The chat holds an answer or a refusal. |
| Post-conditions | The user has seen how the request was routed. No data changes. |
| Related requirements | FR-008, FR-031, FR-056 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Presses the details button. | Shows the decision and the excluded models with their reasons. |
| 2 | None | Shows the score table: predicted quality with uncertainty, cost and latency terms, the floor and the card status. |
| 3 | None | Shows usage, the context mode, the sources and the timing. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The request was refused. | Shows the reason and the excluded models. |

#### UC-USER-06: Rate an answer

| Field | Value |
|---|---|
| Use case ID | UC-USER-06 |
| Use case name | Rate an answer |
| Actor(s) | User |
| Priority | Must |
| Description | Lets a user score an answer so that the routers can learn from it. |
| Trigger | The user presses the rate button. |
| Pre-conditions | The answer was completed. |
| Post-conditions | The rating, quality and reward are stored. Learners update in batches of 50. The answering model's card updates (Router v2). |
| Related requirements | FR-015, FR-016, FR-032, FR-051 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Chooses 1 to 5 for correctness, relevance, completeness and usefulness. | Shows the four scales. |
| 2 | Submits. | Stores the rating, computes Q and R and queues the learning update. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 2a | The event's reward was already applied. | Stores the rating for analysis only. |

#### UC-USER-07: Manage SmartRoute API keys

| Field | Value |
|---|---|
| Use case ID | UC-USER-07 |
| Use case name | Manage SmartRoute API keys |
| Actor(s) | User |
| Priority | Must |
| Description | Lets a user create and revoke the keys their own applications use to call the router API. Personal provider keys were removed. |
| Trigger | The user opens Settings then API. |
| Pre-conditions | The user is signed in. |
| Post-conditions | A key is created and only its hash is stored, or a key is revoked. |
| Related requirements | FR-037, NFR-008 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Creates a key with a name and a default privacy mode. | Shows the full key once and stores its hash. |
| 2 | Revokes a key. | Rejects every later call made with that key. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The user has been deactivated. | Their keys stop working. |

#### UC-USER-08: View analytics

| Field | Value |
|---|---|
| Use case ID | UC-USER-08 |
| Use case name | View analytics |
| Actor(s) | User for their own data. Admin and Superadmin for the organisation. |
| Priority | Should |
| Description | Shows requests, cost, local share and latency over a chosen period. |
| Trigger | The user opens Settings then Analytics. |
| Pre-conditions | The user is signed in. |
| Post-conditions | The figures for the chosen period are shown. No data changes. |
| Related requirements | FR-041 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Chooses a period. | Shows summary cards. |
| 2 | None | Shows daily cost against a labelled estimate for always using the strong model, and figures per model. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | There is no data for the period. | Shows "No data". |

#### UC-DEV-01: Call router API

| Field | Value |
|---|---|
| Use case ID | UC-DEV-01 |
| Use case name | Call router API |
| Actor(s) | Developer application. Secondary: Local model server and Cloud LLM provider through UC-SYS-01. |
| Priority | Must |
| Description | Lets a developer's program get a routed answer through the OpenAI Chat Completions format. |
| Trigger | The program sends `POST /v1/chat/completions` with an `sr-` key. |
| Pre-conditions | The key is valid and not revoked, and its owner is active. |
| Post-conditions | A completion with SmartRoute metadata is returned and a routing event is logged. |
| Related requirements | FR-035, FR-036, FR-037 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Sends the messages with model `smartroute/auto` and optional privacy options. | Checks the key and its privacy mode. |
| 2 | None | Routes the request (includes UC-SYS-01). |
| 3 | None | Returns the completion, usage and routing metadata, streamed or not. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The key is missing, wrong or revoked. | Returns HTTP 401. |
| 2a | No model is eligible. | Returns HTTP 403 `privacy_policy_block` with the reason. |

#### UC-DEV-02: Send API feedback

| Field | Value |
|---|---|
| Use case ID | UC-DEV-02 |
| Use case name | Send API feedback |
| Actor(s) | Developer application |
| Priority | Should |
| Description | Lets a program score a completion so that the routers can learn from it. |
| Trigger | The program sends `POST /v1/feedback` with the event id and a score. |
| Pre-conditions | The program holds the event id of an earlier completion made with its own key. |
| Post-conditions | The score is stored and the reward is computed again. |
| Related requirements | FR-016 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Sends the event id and the score. | Checks that the event belongs to the key's owner. |
| 2 | None | Stores the score and computes the reward again. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The event is unknown or belongs to someone else. | Returns HTTP 404. |

#### UC-ADM-01: Manage user accounts

| Field | Value |
|---|---|
| Use case ID | UC-ADM-01 |
| Use case name | Manage user accounts |
| Actor(s) | Admin, Superadmin |
| Priority | Must |
| Description | Lets an administrator create accounts and switch them on or off. |
| Trigger | The administrator opens Settings then Users. |
| Pre-conditions | The administrator is signed in as admin or superadmin. |
| Post-conditions | The account is created, or it is deactivated and its sign in and API keys are blocked. |
| Related requirements | FR-003, FR-004 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Enters the email, name, password and role. | Creates the account. |
| 2 | Deactivates a user. | Blocks that user's sign in and API keys. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | An admin assigns the admin or superadmin role. | Returns HTTP 403. |
| 1b | The email already exists. | Shows a conflict. |

#### UC-ADM-02: View confidential audit log

| Field | Value |
|---|---|
| Use case ID | UC-ADM-02 |
| Use case name | View confidential audit log |
| Actor(s) | Admin, Superadmin |
| Priority | Must |
| Description | Lets an administrator review every confidential request and its decision without seeing its text. |
| Trigger | The administrator opens Settings then Audit. |
| Pre-conditions | The administrator is signed in as admin or superadmin. |
| Post-conditions | The audit rows are shown. No data changes. |
| Related requirements | FR-027, FR-028, NFR-010 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Opens the audit page. | Shows the time, user, source, triggers, entity types, decision, reason, destination, masked preview and hash. |
| 2 | Filters by decision. | Shows only the matching rows. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | An ordinary user tries to open it. | Returns HTTP 403. |

#### UC-SUP-01: Set confidential cloud permission

| Field | Value |
|---|---|
| Use case ID | UC-SUP-01 |
| Use case name | Set confidential cloud permission |
| Actor(s) | Superadmin |
| Priority | Must |
| Description | Lets the superadmin decide whether a user may send confidential content to cloud models. |
| Trigger | The superadmin opens Settings then Users and changes a user's permission. |
| Pre-conditions | The superadmin is signed in. |
| Post-conditions | The permission is saved. The change is logged with the old value, the new value and the author. |
| Related requirements | FR-005 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Chooses Allow, Deny or Default for a user. | Saves the value. |
| 2 | None | Records the old value, the new value and the author. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | An admin tries it. | Shows the control as read only. The API returns HTTP 403. |

#### UC-SUP-02: Edit privacy and routing policy

| Field | Value |
|---|---|
| Use case ID | UC-SUP-02 |
| Use case name | Edit privacy and routing policy |
| Actor(s) | Superadmin |
| Priority | Must |
| Description | Lets the superadmin set the cloud switch, the organisation default, consent, the routing policy, the quality floor, the reward settings, the history budget, budgets and retention. |
| Trigger | The superadmin opens Settings then Policy. |
| Pre-conditions | The superadmin is signed in. |
| Post-conditions | The new policy is active and the history holds one entry for each changed field. |
| Related requirements | FR-030, FR-040, FR-050, FR-053 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Changes the settings. | Checks that each value is in range. |
| 2 | Presses Save. | Saves the policy and records a history entry for each changed field. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | A value is invalid. | Shows the error at the field and saves nothing. |
| 2a | An existing installation is switched to Router v2. | The superadmin runs the activation script. It checks feature compatibility and card status before switching. |

#### UC-SUP-03: Manage learner versions

| Field | Value |
|---|---|
| Use case ID | UC-SUP-03 |
| Use case name | Manage learner versions |
| Actor(s) | Superadmin |
| Priority | Must |
| Description | Lets the superadmin inspect, roll back and warm start the learning policies of Router v1. |
| Trigger | The superadmin opens the learner versions in Settings then Policy. |
| Pre-conditions | The superadmin is signed in. |
| Post-conditions | The chosen learner version is active, or a new version holds the warm start or the applied batch. |
| Related requirements | FR-032, FR-033, NFR-014 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Opens the learner versions. | Shows the versions with notes and counts. |
| 2 | Rolls back a version, warm starts the bandits from the frozen router or applies a partial batch. | Makes the change and saves it as a version. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 2a | A warm start is asked for but no frozen version exists. | Reports that nothing was copied. |

#### UC-SUP-04: Set a tier's model and key

| Field | Value |
|---|---|
| Use case ID | UC-SUP-04 |
| Use case name | Set a tier's model and key |
| Actor(s) | Superadmin |
| Priority | Must |
| Description | Lets the superadmin choose the provider, model and key of the local, cheap or strong tier. This replaced "manage model registry and platform keys". |
| Trigger | The superadmin opens a tier card in Settings then Models. |
| Pre-conditions | The superadmin is signed in. |
| Post-conditions | The tier's slot is edited in place (provider, model, endpoint, context window, prices and key). The slot keeps its name, so the tier's trained weights carry over. Health, latency and cache are reset. The change is logged with key hints only. |
| Related requirements | FR-038, FR-039, FR-045, FR-046 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Chooses the provider and model and enters the key and prices. | Checks the values and encrypts the key. |
| 2 | Saves. | The next request uses the new model. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | The provider is unknown or the endpoint is missing. | Shows an error and saves nothing. |
| 1b | A second model in the tier is switched on. | Returns HTTP 409. |
| 1c | A slot that is not configured is switched on. | Returns HTTP 422. |

#### UC-SUP-05: Calibrate a tier's model

| Field | Value |
|---|---|
| Use case ID | UC-SUP-05 |
| Use case name | Calibrate a tier's model |
| Actor(s) | Superadmin. Secondary: Local model server and Cloud LLM provider through UC-SYS-01. |
| Priority | Must |
| Description | Lets the superadmin fit Router v2's card for a new tier model with a few scored questions instead of retraining. This use case is new with Router v2. |
| Trigger | The superadmin presses **Calibrate** on a tier card (`POST /api/tiers/{tier}/calibrate`). |
| Pre-conditions | Router v2 is trained and its calibration bank matches it. |
| Post-conditions | The model's card status is Calibrated and routing uses the new card. |
| Related requirements | FR-047, FR-048, FR-049 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Presses Calibrate. | Starts calibration in the background and returns HTTP 202. |
| 2 | None | Picks the most informative bank questions and asks the model in batches of 10. It scores the answers automatically and updates the card. It stops at 60 questions, or earlier once the card is certain enough after at least 20, and always within a budget cap. |
| 3 | None | Shows "Calibrated" on the card with the number of questions. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 1a | Router v2 is not trained, the bank is missing or built for other features, or the tier's model is not set or not switched on. | Returns HTTP 422 with the reason. |
| 1b | A calibration is already running. | Returns HTTP 409. |
| 2a | The model is a cloud model. | Skips the confidential bank questions. |
| 2b | The budget cap is reached. | Stops and keeps the partial card. |
| 2c | The superadmin presses Stop (`DELETE /api/tiers/{tier}/calibrate`). | Ends calibration after the current question. With at least 10 scored questions the card is saved as Calibrated. Otherwise the earlier card is kept. |

#### UC-SYS-01: Route request

| Field | Value |
|---|---|
| Use case ID | UC-SYS-01 |
| Use case name | Route request |
| Actor(s) | System. Secondary: Local model server and Cloud LLM provider. |
| Priority | Must |
| Description | Chooses one permitted model for a request and sends the request to it, or refuses with a reason. |
| Trigger | A chat message, an API request or a calibration question is accepted. |
| Pre-conditions | The request has passed authentication in UC-USER-02, UC-DEV-01 or UC-SUP-05. |
| Post-conditions | Exactly one model answered or the request was refused with a reason. The event and any audit row are stored. |
| Related requirements | FR-013, FR-022, FR-023, FR-024, FR-025, FR-026, FR-029, FR-030, FR-031, FR-034, FR-047, FR-052, FR-057, NFR-024 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | None | Builds the context and scans every part of it. |
| 2 | None | Decides the cloud permission and removes the ineligible models. |
| 3 | None | The active policy picks a model. |
| 4 | None | Checks the exact payload again and sends it. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 2a | No model is eligible. | Refuses the request with the reason. |
| 3a | Router v2 cannot run because the features do not match. | Uses the fixed rules and puts the reason in the details. |
| 3b | The LLM router is active and its model fails, times out or gives an answer that cannot be read. | Uses Router v2, or the rules if Router v2 cannot run. |
| 4a | The final check fails. | Makes no cloud call and refuses the request. |
| 4b | The call fails. | Marks the model unhealthy for 60 s and retries once with another eligible model. |

#### UC-RES-01: Run evaluation and privacy suite

| Field | Value |
|---|---|
| Use case ID | UC-RES-01 |
| Use case name | Run evaluation and privacy suite |
| Actor(s) | Researcher. Secondary: the local model server with the judge models, and the code sandbox on Kaggle. |
| Priority | Must |
| Description | Lets a researcher build the workloads, collect and grade answers, train and evaluate the routers, run the privacy suite and save each run. |
| Trigger | The researcher runs the evaluation scripts on the server or the training notebook on Kaggle. |
| Pre-conditions | The models and datasets are available on the server or on Kaggle. Code execution is switched on only on Kaggle for code grading. |
| Post-conditions | A dated results folder holds the run with a manifest and fingerprints. Trained artefacts are saved. |
| Related requirements | FR-043, FR-044, FR-054, FR-055 |

Main scenario

| Step # | Actor action | System response |
|---|---|---|
| 1 | Builds the workloads. | Splits the questions 60/20/20 by document. |
| 2 | Collects the outcomes. | Asks each model within a budget and a time limit. |
| 3 | Grades the answers. | Uses automatic scorers, the judges and unit tests in the sandbox. |
| 4 | Trains the routers. | Chooses settings on the validation split and never uses the test split. |
| 5 | Evaluates the routers. | Reports the results with clustered bootstrap intervals. |
| 6 | Runs the privacy suite. | Reports unauthorised dispatches apart from detector precision and recall. |
| 7 | Saves the run. | Writes a results folder with a manifest and never changes a committed run. |

Alternate scenarios and exceptions

| At step | Condition | System response |
|---|---|---|
| 2a | The budget or time limit is reached. | Stops collecting. The run can be resumed later. |
| 3a | Code execution is not switched on. | The code grader refuses to run. |
| 3b | The sandbox self check fails. | Grading stops. |

### 4.4 Functional Requirements List

Table 1: Functional requirements

| ID | Requirement | Priority | Use case | Source |
|---|---|---|---|---|
| FR-001 | The system shall let a visitor register with an email, a name and a password of at least 8 characters when the superadmin has switched self registration on. | Should | UC-USER-01 | Supervisor |
| FR-002 | The system shall sign users in with email and password and issue a signed access token that expires after 8 hours. | Must | UC-USER-01 | Team |
| FR-003 | The system shall support exactly three roles (superadmin, admin and user) and check the caller's role on every protected request. | Must | UC-ADM-01 | Team |
| FR-004 | The system shall let an admin create ordinary users and switch them on or off, and shall stop admins from changing roles or confidential permissions. | Must | UC-ADM-01 | Team |
| FR-005 | The system shall let only the superadmin set a user's confidential cloud permission to allow, deny or inherit, and shall record every change with its author. | Must | UC-SUP-01 | Team |
| FR-006 | The system shall let users create, list, rename and delete chat sessions. | Must | UC-USER-02 | Team |
| FR-007 | The system shall stream each answer to the browser as server sent events. | Must | UC-USER-02 | Team |
| FR-008 | The system shall show for every answer the model used, whether it is local or cloud, the latency, cost, tokens and the routing explanation. | Must | UC-USER-05 | Proposal |
| FR-009 | The system shall detect follow up questions and send earlier conversation within a history budget of 2,000 tokens. When the budget is exceeded it shall replace older turns with a local summary. | Must | UC-USER-02 | Proposal |
| FR-010 | The system shall let a user switch a chat to local only mode, which removes every cloud model for that chat. | Must | UC-USER-04 | Proposal |
| FR-011 | The system shall let a user mark a message confidential and treat it as sensitive whatever the detectors find. | Must | UC-USER-04 | Team |
| FR-012 | When consent is on, the system shall require consent for each message before a permitted user's confidential content goes to a cloud model. | Must | UC-USER-04 | Team |
| FR-013 | The system shall refuse a request with a stated reason when no model is eligible, and shall never fall back to a cloud model silently. | Must | UC-SYS-01 | Proposal |
| FR-014 | The system shall route automatically by default and let users with the model choice permission pin a specific eligible tier. | Must | UC-USER-02 | Team |
| FR-015 | The system shall let users rate an answer from 1 to 5 on correctness, relevance, completeness and usefulness. | Must | UC-USER-06 | Proposal |
| FR-016 | The system shall compute quality Q = 0.7H + 0.3A (or whichever one exists) and reward R = 0.5Q + 0.3c + 0.2l, with R = −1 for failed, empty, timed out or truncated attempts. | Must | UC-USER-06 | Proposal |
| FR-017 | The system shall accept PDF and TXT uploads of at most 10 MB and 100 pages and reject other or unreadable files with a clear message. | Must | UC-USER-03 | Proposal |
| FR-018 | The system shall label uploaded documents public or confidential, with confidential as the default. | Must | UC-USER-03 | Proposal |
| FR-019 | The system shall read photos and scanned PDF pages (at most 20 per upload) with a local OCR engine on the institution's server only (Tesseract on the CPU or Unlimited-OCR through vLLM). | Should | UC-USER-03 | Team (scope change) |
| FR-020 | The system shall encode uploaded images again before OCR so that camera and location metadata are removed. | Should | UC-USER-03 | Team |
| FR-021 | The system shall split documents into chunks, find the most relevant passages with BM25 and show page references with document answers. | Must | UC-USER-02 | Proposal |
| FR-022 | The system shall detect CNICs, Pakistani and international phone numbers, emails, payment cards (Luhn check) and IBANs (checksum) locally, and person names with Presidio and GLiNER on the server. | Must | UC-SYS-01 | Proposal |
| FR-023 | The system shall decide cloud permission with checks in this order: cloud off, local only mode, nothing sensitive, user not permitted, consent missing. | Must | UC-SYS-01 | Team |
| FR-024 | The system shall remove every model that is not permitted from the eligible set before any routing policy runs, for retries and exploration too. | Must | UC-SYS-01 | Proposal |
| FR-025 | The system shall scan the exact outgoing payload again just before any cloud call and stop the call if it is no longer permitted. | Must | UC-SYS-01 | Proposal |
| FR-026 | The system shall block cloud dispatch when a detector fails or cannot load. | Must | UC-SYS-01 | Proposal |
| FR-027 | The system shall write an audit record for every confidential request without the raw text. The record holds the user, source, triggers, entity types, decision, reason, consent, destination, a masked preview and a SHA-256 hash. | Must | UC-ADM-02 | Team |
| FR-028 | The system shall let admins and the superadmin view and filter the confidential audit log. | Must | UC-ADM-02 | Team |
| FR-029 | The system shall exclude models that are unhealthy, have no key, cannot fit the prompt plus the reserved output, or would go over a user or platform budget. | Must | UC-SYS-01 | Proposal |
| FR-030 | The system shall offer seven routing policies the superadmin can select: rules, frozen ridge, epsilon greedy, LinUCB, calibrated (Router v2), calibrated UCB and the LLM router. The default is calibrated. | Must | UC-SUP-02 | Proposal and Team |
| FR-031 | The system shall log for every decision the features, the eligible models, the exclusion reasons, the policy name and version, and the probability of the chosen action. | Must | UC-SYS-01 | Proposal |
| FR-032 | The system shall update the learning policies in batches of 50 scored outcomes, using only the chosen model's outcome, and save each update as a new version. | Must | UC-SUP-03 | Proposal |
| FR-033 | The system shall let the superadmin roll back a learner, warm start the bandits from the frozen router and apply a partial batch. | Must | UC-SUP-03 | Proposal |
| FR-034 | The system shall retry a failed call at most once and only with another eligible model, and shall mark the failing model unhealthy for 60 s. | Must | UC-SYS-01 | Proposal |
| FR-035 | The system shall provide an OpenAI compatible endpoint `/v1/chat/completions` that routes with the same privacy rules as the chat. | Must | UC-DEV-01 | Team |
| FR-036 | The system shall return HTTP 403 `privacy_policy_block` with the reason when an API request has no eligible model. | Must | UC-DEV-01 | Team |
| FR-037 | The system shall let users create and revoke SmartRoute API keys with a default privacy mode, storing only a hash of each key. | Must | UC-USER-07 | Team |
| FR-038 | The system shall let only the superadmin set one provider key per tier. The key is encrypted at rest and never returned in full. Users and admins cannot add, change or remove provider keys. | Must | UC-SUP-04 | Team (changed) |
| FR-039 | The system shall keep exactly one model slot per tier and let only the superadmin set its provider, model, endpoint, context window, prices and options. | Must | UC-SUP-04 | Team (changed) |
| FR-040 | The system shall let the superadmin edit the privacy and routing policy and keep a history of every change. | Must | UC-SUP-02 | Team |
| FR-041 | The system shall show analytics: requests, measured cost, local share, latency, confidential and blocked counts, and a labelled estimate for always using the strong model. | Should | UC-USER-08 | Proposal |
| FR-042 | The system shall delete chat content and documents after 60 minutes of inactivity unless kept, routing metadata after 30 days and audit rows after 365 days. | Must | UC-USER-02 | Proposal |
| FR-043 | The system shall provide evaluation scripts that build the workloads with 60/20/20 splits by document, collect outcomes within a budget and a time limit, grade them, train the routers and report results with clustered bootstrap intervals. | Must | UC-RES-01 | Proposal |
| FR-044 | The system shall provide a 200 case privacy suite that reports unauthorised dispatches apart from detector precision and recall. | Must | UC-RES-01 | Proposal |
| FR-045 | When the superadmin changes a tier's model, the system shall edit the tier slot in place so that the tier's trained weights carry over, reset its health and latency, and log the change with key hints only. | Must | UC-SUP-04 | Team |
| FR-046 | The system shall refuse to switch on a second model in a tier (HTTP 409) or a slot that is not configured (HTTP 422). | Must | UC-SUP-04 | Team |
| FR-047 | The system shall predict each tier's answer quality from the request's difficulty and skills and the model's card (Router v2), and store cards by model identity (provider and model ID) for each router version. | Must | UC-SYS-01 | Team |
| FR-048 | The system shall show each tier's card status (trained, calibrated, calibrating, learning or uncalibrated). An uncalibrated model is routed as an average model with wide uncertainty. | Must | UC-SUP-05 | Team |
| FR-049 | The system shall calibrate a tier's model with 20 to 60 automatically scored questions chosen for their information, within a budget cap. It shall skip confidential questions for cloud models and record the cost as calibration. Calibration shall start only when the superadmin asks for it and shall end after the current question when the superadmin presses Stop. | Must | UC-SUP-05 | Team |
| FR-050 | The system shall apply a quality floor that can be configured (default 0.5) and widen the uncertainty for unusual requests in the Router v2 policies. | Should | UC-SUP-02 | Team |
| FR-051 | The system shall update the answering model's card from ratings. | Should | UC-USER-06 | Team |
| FR-052 | If Router v2 is missing or does not match the gateway's features, the system shall use the fixed rules and state the reason in the route details. | Must | UC-SYS-01 | Team |
| FR-053 | The system shall provide a script that switches an existing installation to Router v2 after checking feature compatibility and card status. | Should | UC-SUP-02 | Team |
| FR-054 | The evaluation tooling shall grade code answers by running unit tests only in a disposable sandbox that is switched on explicitly. Code questions shall never enter the calibration bank. | Must | UC-RES-01 | Team |
| FR-055 | The tooling shall save every experiment in a dated results folder with a manifest (code commit, models, settings, package versions and SHA-256 fingerprints) and shall never change a committed run. | Must | UC-RES-01 | Team |
| FR-056 | The route details shall show for each eligible tier the predicted quality with uncertainty, the cost and latency terms, the total score, the floor status and the card status. | Should | UC-USER-05 | Team |
| FR-057 | The system shall offer an LLM router policy. A small local model reads the request, the eligible models with Router v2's estimates, the cost and latency terms, the reward equation and the quality floor, and names one eligible model in JSON constrained by a schema. On any failure the system shall fall back to Router v2 and then to the rules. | Should | UC-SYS-01 | Team |

## 5. Non-Functional Requirements

Each requirement below has a number, a threshold or a condition that can be checked.

Table 2: Non-functional requirements

### 5.1 Performance Requirements

| ID | Requirement | Measure / how verified | Priority |
|---|---|---|---|
| NFR-001 | The median warm routing overhead, from receipt to dispatch and without ingestion or generation, shall be below 500 ms. | `routing_overhead_ms` on the server | Must |
| NFR-002 | The chat page shall render within 3 s for a session of 50 messages. | Browser timing on the deployed server | Should |
| NFR-003 | Each user shall be limited to 120 requests per minute. | A request over the limit returns HTTP 429 | Must |
| NFR-023 | Router v2 shall add no model call to the request path. Its prediction is a closed form NumPy computation. | Code inspection | Must |

### 5.2 Safety Requirements

| ID | Requirement | Measure / how verified | Priority |
|---|---|---|---|
| NFR-004 | There shall be zero unauthorised cloud dispatches across the 200 case suite. | Suite report | Must |
| NFR-005 | A detector error shall block cloud dispatch in 100% of tested cases. | Suite and unit tests | Must |
| NFR-006 | Billable work shall stop once a user or platform budget would be exceeded. | Unit tests | Must |
| NFR-022 | Code written by a model shall run only in a disposable sandbox with CPU, memory and file limits and an empty environment. Grading shall stop if the sandbox self check fails. | Sandbox tests | Must |

### 5.3 Security Requirements

| ID | Requirement | Measure / how verified | Priority |
|---|---|---|---|
| NFR-007 | Passwords shall be stored only as salted scrypt hashes. | Inspection | Must |
| NFR-008 | Provider keys shall be encrypted at rest with Fernet and API keys stored as SHA-256 hashes. Neither shall appear in responses or logs. | Inspection and tests | Must |
| NFR-009 | Role checks shall be enforced on the server for every protected endpoint. | Tests for each role and endpoint group | Must |
| NFR-010 | The audit log shall never contain raw query text. | Database inspection after the suite | Must |
| NFR-011 | In production the backend shall refuse an OCR service that is not local, and the mock OCR. | Startup test | Must |
| NFR-012 | All client traffic shall use HTTPS once deployed. | Deployment checklist | Must |
| NFR-024 | The LLM router's model shall run on this server or the private network, and production shall refuse to start with any other endpoint. | Startup test | Must |

### 5.4 Reliability and Availability

| ID | Requirement | Measure / how verified | Priority |
|---|---|---|---|
| NFR-013 | A failed call shall be retried at most once, and the failing model shall be skipped for 60 s. | Pipeline tests | Must |
| NFR-014 | The superadmin shall be able to roll back a learner or switch to rules within one minute. | Manual test | Must |

### 5.5 Usability Requirements

| ID | Requirement | Measure / how verified | Priority |
|---|---|---|---|
| NFR-015 | Every refused request shall show a reason in plain words. | UI review | Must |
| NFR-016 | A new user shall send a first question and read its route details within 2 minutes. | Test with 5 students | Should |
| NFR-017 | Both themes shall meet WCAG 2.1 AA contrast. | Contrast checker | Should |

### 5.6 Maintainability, Portability and Scalability

| ID | Requirement | Measure / how verified | Priority |
|---|---|---|---|
| NFR-018 | There shall be at least 100 automated tests, and all shall pass before each release. | pytest (258 pass now) | Must |
| NFR-019 | A new provider of a supported type shall be added through Settings then Models without changes to the pipeline. | Set a tier's provider | Should |
| NFR-020 | The whole stack shall start on a new Linux GPU server with one Docker Compose command. | Fresh install test | Must |
| NFR-021 | Experiments shall be reproducible through fixed seeds, versioned settings, dated prices, frozen evaluation settings and fingerprinted artefacts. | Running again gives identical tables | Must |

## 6. Data Requirements

The full database design is in SDS Section 5.1.

| Data entity | Description | Key attributes |
|---|---|---|
| User | A person with an account and a role | email, role, allow_confidential_cloud, monthly_budget_usd |
| Chat session and message | A conversation and its messages | privacy_mode, document_ids, confidential (once set it stays set), persist. For messages: role, content, meta |
| Document and chunk | An upload and the pieces used for search | filename, label, pages, ocr_pages, sha256, persist. For chunks: page, text |
| Model entry (tier slot) | The model in each tier | name, vendor, model_id, tier, is_local, context window, prices, params, health |
| Provider credential | The encrypted key of a tier | vendor, encrypted_key, key_hint, label "tier:<tier>" |
| API key | A SmartRoute key for the router API | prefix, key_hash, default_privacy_mode, revoked |
| Routing event and attempt | One request and each model call made for it | features, eligible, exclusions, policy, propensity, cost, latency, quality, reward |
| Feedback | A human rating | correctness, relevance, completeness, usefulness |
| Confidential event | An audit record | triggers, entity types, decision, reason, consent, destination, masked preview, payload hash |
| Policy settings and change | The current policy and its history | the settings as JSON. For changes: actor, target, changes |
| Policy state | A saved version of a Router v1 learner | name, version, active, state |
| Model card | A model's Router v2 card | model_key, query_model_version, card, status, calibration |
| Event query features | The Router v2 features of a routed request | event_id, xq, model_key, card_applied |

**Data retention, backup and privacy:**

* **Retention.** Chat content and documents are deleted after 60 minutes of inactivity unless kept. Metadata and the cost ledger are deleted after 30 days and audit rows after 365 days. All three periods can be configured.
* **Access.** Only the owner reads their chats and documents. Admins see metadata and the audit log and never content.
* **Protection.** Provider keys are encrypted. API keys and audit payloads are hashed.
* **Backups.** The database is backed up daily and each backup is kept for 7 days. This is a deployment task.

## 7. User Documentation

* **README and SETUP.md.** Installation, model downloads, server steps (Windows without Docker and Linux with Docker), Kaggle training and first checks.
* **Router API guide.** Inside Settings then API: base URL, keys, options, error codes and examples in Python and curl.
* **User guide (FYP-II).** Chat, documents, privacy options, ratings and keys.
* **Administrator guide (FYP-II).** Users, permissions, policy, tiers, calibration, audit, learner versions and backups.
* **Maintainer context.** CLAUDE.md, PROGRESS.md, `docs/plan_router_v2.md`, `results/*/README.md` and `docs/SmartRoute_Project_Record.md`.

## 8. Acceptance Criteria

The system is accepted when all Must requirements pass their tests, the privacy suite records zero unauthorised dispatches and the supervisor approves a demonstration of the scenarios below. The evidence is the test reports, the privacy suite report, the evaluation tables in the results folders and a recorded demo. The supervisor approves.

| Req. ID | Acceptance criterion | Verification method |
|---|---|---|
| FR-002 | Given an active account, when the user signs in correctly, then a token for 8 hours is issued and a new chat opens. | Test |
| FR-005 | Given a user set to Deny, when they send a CNIC, then both cloud tiers are excluded with the reason "not permitted". | Test and demo |
| FR-010 | Given a local only chat, when any question is asked, then only the local tier is eligible. | Test |
| FR-012 | Given a permitted user, when confidential content is sent without consent, then the cloud is blocked with "consent required". | Test |
| FR-013 | Given no eligible model, when a request arrives, then a refusal with a reason is shown and no model is called. | Test |
| FR-019 | Given a photo of a specimen ID card, when it is uploaded, then local OCR extracts the text and the number is detected. | Demo on the server (Linux) |
| FR-025 | Given a payload that changes after routing, when it contains a CNIC, then the final check blocks the cloud call. | Test |
| FR-027 | Given a confidential request, when it is processed, then one audit row exists with a masked preview and a hash and no raw text. | Test and inspection |
| FR-032 | Given 50 scored events, when the batch is applied, then a new learner version exists and only the chosen arms changed. | Test |
| FR-036 | Given an API request with a CNIC and no local model, when it is sent, then HTTP 403 `privacy_policy_block` is returned. | Test |
| FR-045 | Given a trained cheap tier, when the superadmin changes its model, then the slot keeps its name and weights, its health resets and History shows the change with key hints only. | Test and demo |
| FR-049 | Given an uncalibrated tier model, when Calibrate is pressed, then at least 20 bank questions are asked and the card status becomes Calibrated. | Test (mock) and demo |
| FR-052 | Given embeddings off, when a request is routed with the calibrated policy, then rules are used and the details say "embeddings are off". | Test |
| NFR-001 | Given the server workload, when the overhead is measured, then the median routing overhead is below 500 ms. | Measurement |
| NFR-004 | Given the 200 case suite, when it runs with all detectors, then it reports 0 unauthorised dispatches. | Suite report (met) |

## 9. Requirements Traceability Matrix

Status values: "Implemented" means built and tested. "Run" means it also ran on the server or on Kaggle. "Not run yet" means built and tested with mocks only. "Planned" means not built yet.

| Req. ID | Use case | Design reference | Test case ID | Status | Priority |
|---|---|---|---|---|---|
| FR-001 | UC-USER-01 | SDS §5.5.2, §5.6 | TC-001 | Implemented | Should |
| FR-002 | UC-USER-01 | SDS §5.5.2, §5.6 | TC-002 | Implemented | Must |
| FR-003 | UC-ADM-01 | SDS §5.5.2, §5.6 | TC-003 | Implemented | Must |
| FR-004 | UC-ADM-01 | SDS §5.5.2, §5.6 | TC-004 | Implemented | Must |
| FR-005 | UC-SUP-01 | SDS §5.5.2, §5.6 | TC-005 | Implemented | Must |
| FR-006 | UC-USER-02 | SDS §5.3.2, §5.4 I | TC-006 | Implemented | Must |
| FR-007 | UC-USER-02 | SDS §5.3.2, §5.4 I | TC-007 | Implemented | Must |
| FR-008 | UC-USER-05 | SDS §5.3.2, §5.4 I | TC-008 | Implemented | Must |
| FR-009 | UC-USER-02 | SDS §5.3.2, §5.4 I | TC-009 | Implemented | Must |
| FR-010 | UC-USER-04 | SDS §5.4 A, B | TC-010 | Implemented | Must |
| FR-011 | UC-USER-04 | SDS §5.4 A, B | TC-011 | Implemented | Must |
| FR-012 | UC-USER-04 | SDS §5.4 A, B | TC-012 | Implemented | Must |
| FR-013 | UC-SYS-01 | SDS §5.4 A, B | TC-013 | Implemented | Must |
| FR-014 | UC-USER-02 | SDS §5.4 C | TC-014 | Implemented | Must |
| FR-015 | UC-USER-06 | SDS §5.4 C | TC-015 | Implemented | Must |
| FR-016 | UC-USER-06 | SDS §5.4 C | TC-016 | Implemented | Must |
| FR-017 | UC-USER-03 | SDS §5.4 J, §5.6 | TC-017 | Implemented | Must |
| FR-018 | UC-USER-03 | SDS §5.4 J, §5.6 | TC-018 | Implemented | Must |
| FR-019 | UC-USER-03 | SDS §5.4 J, N, §5.6 | TC-019 | Run on Kaggle with Tesseract. Unlimited-OCR not run yet. | Should |
| FR-020 | UC-USER-03 | SDS §5.4 J, §5.6 | TC-020 | Implemented | Should |
| FR-021 | UC-USER-02 | SDS §5.4 J | TC-021 | Implemented | Must |
| FR-022 | UC-SYS-01 | SDS §5.4 A, B, §5.6 | TC-022 | Run on the server | Must |
| FR-023 | UC-SYS-01 | SDS §5.4 A | TC-023 | Implemented | Must |
| FR-024 | UC-SYS-01 | SDS §5.4 B | TC-024 | Implemented | Must |
| FR-025 | UC-SYS-01 | SDS §5.4 B, §5.6 | TC-025 | Implemented | Must |
| FR-026 | UC-SYS-01 | SDS §5.4 A, §5.6 | TC-026 | Implemented | Must |
| FR-027 | UC-ADM-02 | SDS §5.1.2, §5.6 | TC-027 | Implemented | Must |
| FR-028 | UC-ADM-02 | SDS §5.5.2 | TC-028 | Implemented | Must |
| FR-029 | UC-SYS-01 | SDS §5.4 B | TC-029 | Implemented | Must |
| FR-030 | UC-SUP-02 | SDS §5.4 D, H | TC-030 | Implemented | Must |
| FR-031 | UC-SYS-01 | SDS §5.4 D | TC-031 | Implemented | Must |
| FR-032 | UC-SUP-03 | SDS §5.4 D | TC-032 | Implemented | Must |
| FR-033 | UC-SUP-03 | SDS §5.4 D | TC-033 | Implemented | Must |
| FR-034 | UC-SYS-01 | SDS §4, §5.4 | TC-034 | Implemented | Must |
| FR-035 | UC-DEV-01 | SDS §5.5.2 | TC-035 | Implemented | Must |
| FR-036 | UC-DEV-01 | SDS §5.5.2 | TC-036 | Implemented | Must |
| FR-037 | UC-USER-07 | SDS §5.5.2 | TC-037 | Implemented | Must |
| FR-038 | UC-SUP-04 | SDS §5.1.2, §5.5.2 | TC-038 | Implemented | Must |
| FR-039 | UC-SUP-04 | SDS §5.1.2, §5.5.2 | TC-039 | Implemented | Must |
| FR-040 | UC-SUP-02 | SDS §4, §5.5.2 | TC-040 | Implemented | Must |
| FR-041 | UC-USER-08 | SDS §5.5.2 | TC-041 | Implemented | Should |
| FR-042 | UC-USER-02 | SDS §4 | TC-042 | Implemented | Must |
| FR-043 | UC-RES-01 | SDS §5.4 K, L, §7 | TC-043 | Run on the server and Kaggle | Must |
| FR-044 | UC-RES-01 | SDS §5.4 K, L, §7 | TC-044 | Run | Must |
| FR-045 | UC-SUP-04 | SDS §5.1.2, §5.5.2 | TC-045 | Implemented | Must |
| FR-046 | UC-SUP-04 | SDS §5.1.2, §5.5.2 | TC-046 | Implemented | Must |
| FR-047 | UC-SYS-01 | SDS §5.1.2, §5.4 E, H | TC-047 | Implemented | Must |
| FR-048 | UC-SUP-05 | SDS §5.1.2, §5.4 F | TC-048 | Implemented | Must |
| FR-049 | UC-SUP-05 | SDS §5.4 G | TC-049 | Implemented | Must |
| FR-050 | UC-SUP-02 | SDS §5.4 H | TC-050 | Implemented | Should |
| FR-051 | UC-USER-06 | SDS §5.4 F | TC-051 | Implemented | Should |
| FR-052 | UC-SYS-01 | SDS §5.4 H | TC-052 | Implemented | Must |
| FR-053 | UC-SUP-02 | SDS §5.4 | TC-053 | Implemented | Should |
| FR-054 | UC-RES-01 | SDS §5.4 K, §5.6 | TC-054 | Run on Kaggle | Must |
| FR-055 | UC-RES-01 | SDS §4, §7 | TC-055 | Implemented | Must |
| FR-056 | UC-USER-05 | SDS §5.4 H, §5.5.1 | TC-056 | Implemented | Should |
| FR-057 | UC-SYS-01 | SDS §5.4 M | TC-057 | Implemented. Not run on a real router model yet. | Should |
| NFR-001 | UC-SYS-01 | SDS §2.2, §5.4 | TC-101 | Logged, median to be reported | Must |
| NFR-002 | UC-USER-02 | SDS §5.5.1 | TC-102 | Planned | Should |
| NFR-003 | UC-USER-02, UC-DEV-01 | SDS §5.6 | TC-103 | Implemented | Must |
| NFR-004 | UC-SYS-01 | SDS §5.4 A, B, §5.6 | TC-104 | Met (0 of 150) | Must |
| NFR-005 | UC-SYS-01 | SDS §5.4 A, §5.6 | TC-105 | Met | Must |
| NFR-006 | UC-SYS-01 | SDS §5.4 B | TC-106 | Implemented | Must |
| NFR-007 | UC-USER-01 | SDS §5.6 | TC-107 | Implemented | Must |
| NFR-008 | UC-USER-07, UC-SUP-04 | SDS §5.6 | TC-108 | Implemented | Must |
| NFR-009 | UC-ADM-01 | SDS §5.6 | TC-109 | Implemented | Must |
| NFR-010 | UC-ADM-02 | SDS §5.1.2, §5.6 | TC-110 | Implemented | Must |
| NFR-011 | UC-USER-03 | SDS §5.6 | TC-111 | Implemented | Must |
| NFR-012 | UC-USER-01 | SDS §5.6 | TC-112 | Planned | Must |
| NFR-013 | UC-SYS-01 | SDS §4, §5.4 | TC-113 | Implemented | Must |
| NFR-014 | UC-SUP-03 | SDS §5.4 D | TC-114 | Implemented | Must |
| NFR-015 | UC-USER-05 | SDS §5.5.1 | TC-115 | Implemented | Must |
| NFR-016 | UC-USER-02 | SDS §5.5.1 | TC-116 | Planned | Should |
| NFR-017 | UC-USER-02 | SDS §5.5.1 | TC-117 | Planned check | Should |
| NFR-018 | UC-RES-01 | SDS §7 | TC-118 | Met (258 pass) | Must |
| NFR-019 | UC-SUP-04 | SDS §4 | TC-119 | Implemented | Should |
| NFR-020 | UC-RES-01 | SDS §3.3 | TC-120 | Planned (the server runs Windows) | Must |
| NFR-021 | UC-RES-01 | SDS §3.3, §4 | TC-121 | Met: the v2.1 evaluation was reproduced exactly on the laptop | Must |
| NFR-022 | UC-RES-01 | SDS §5.6 | TC-122 | Implemented | Must |
| NFR-023 | UC-SYS-01 | SDS §2.2, §5.4 | TC-123 | Implemented | Must |
| NFR-024 | UC-SYS-01 | SDS §5.6 | TC-124 | Implemented | Must |

## References

[1] IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications, 1998.

[2] SmartRoute team, "Software Design Specification: SmartRoute," v1.1, FAST School of Computing, NUCES Karachi, Dec. 2026.

[3] L. Li, W. Chu, J. Langford, and R. E. Schapire, "A contextual-bandit approach to personalized news article recommendation," in Proc. WWW, 2010, pp. 661-670.

[4] W. Song et al., "IRT-Router: Effective and interpretable multi-LLM routing via item response theory," in Proc. ACL, 2025. [Fill in: check the author list and arXiv number before submission]

[5] L. Li, W. Chu, J. Langford, and X. Wang, "Unbiased offline evaluation of contextual-bandit-based news article recommendation algorithms," in Proc. WSDM, 2011, pp. 297-306.

[6] P. Dasigi et al., "A dataset of information-seeking questions and answers anchored in research papers," in Proc. NAACL-HLT, 2021, pp. 4599-4610.

[7] L. Chen, M. Zaharia, and J. Zou, "FrugalGPT: How to use large language models while reducing cost and improving performance," arXiv:2305.05176, 2023.

[8] I. Ong et al., "RouteLLM: Learning to route LLMs with preference data," arXiv:2406.18665, 2024.

[9] D. Ding et al., "Hybrid LLM: Cost-efficient and quality-aware query routing," in Proc. ICLR, 2024, arXiv:2404.14618.

[10] Y. Moslem and J. D. Kelleher, "Dynamic model routing and cascading for efficient LLM inference: A survey," arXiv:2603.04445, 2026.

[11] A. Langiu, "Privacy guard & token parsimony by prompt and context handling and LLM routing," arXiv:2603.28972, 2026.

[12] A. Malik, M. Maarij, and S. T. Ahmed, "SmartRoute: Privacy constrained contextual bandit routing for hybrid local and cloud LLMs," FYP proposal, FAST School of Computing, NUCES Karachi, Sep. 2026.

[13] Ollama, "Ollama." [Online]. Available: https://ollama.com

[14] W. Kwon et al., "Efficient memory management for large language model serving with PagedAttention," in Proc. SOSP, 2023.

[15] Baidu, "Unlimited-OCR," model card, Hugging Face.

[16] Presidio contributors, "Presidio: Data protection and de-identification SDK," GitHub repository.

[17] U. Zaratiana, N. Tomeh, P. Holat, and T. Charnois, "GLiNER: Generalist model for named entity recognition using bidirectional transformer," in Proc. NAACL, 2024.

[18] NVIDIA, "GLiNER-PII," model card, Hugging Face.

[19] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in Proc. EMNLP-IJCNLP, 2019, pp. 3982-3992.

[20] D. Hendrycks et al., "Measuring massive multitask language understanding," in Proc. ICLR, 2021.

[21] P. Clark et al., "Think you have solved question answering? Try ARC, the AI2 Reasoning Challenge," arXiv:1803.05457, 2018.

[22] K. Cobbe et al., "Training verifiers to solve math word problems," arXiv:2110.14168, 2021.

[23] Databricks, "databricks-dolly-15k" dataset and "Free Dolly" announcement, 2023.

[24] R. Y. Pang et al., "QuALITY: Question answering with long input texts, yes!," in Proc. NAACL, 2022.

[25] Z. Chen et al., "FinQA: A dataset of numerical reasoning over financial data," in Proc. EMNLP, 2021.

[26] D. Hendrycks et al., "Measuring mathematical problem solving with the MATH dataset," in Proc. NeurIPS Datasets and Benchmarks, 2021.

[27] H. Lightman et al., "Let's verify step by step," in Proc. ICLR, 2024 (source of the MATH-500 subset).

[28] Y. Wang et al., "MMLU-Pro: A more robust and challenging multi-task language understanding benchmark," in Proc. NeurIPS Datasets and Benchmarks, 2024.

[29] M. Chen et al., "Evaluating large language models trained on code," arXiv:2107.03374, 2021.

[30] J. Austin et al., "Program synthesis with large language models," arXiv:2108.07732, 2021.

## Appendices

**Appendix A: Open issues**

| Issue # | Open issue / TBD | Owner | Due date |
|---|---|---|---|
| 1 | Supervisor approval of the OCR scope change | Aman Malik | Dec 2026 |
| 2 | Final cheap and strong cloud models, their keys and dated prices. Recalibrate C_ref and L_ref. | Muhammad Maarij | Jan 2027 |
| 3 | Detector over blocking (14 of 50 harmless texts with GLiNER). Should structured identifiers be left to the checksum regex only? | Syed Tuaha Ahmed | Jan 2027 |
| 4 | Linux or WSL2 on the server for Docker, PostgreSQL and OCR | Aman Malik | Jan 2027 |
| 5 | A server domain with HTTPS, or access from the lab network only | Aman Malik | Jan 2027 |
| 6 | Database migrations (Alembic) before the first production schema change | Aman Malik | Feb 2027 |
| 7 | Human ratings (108 answers, two raters) and agreement between judges and humans | Syed Tuaha Ahmed | Jan 2027 |

---

# Part B. Software Design Specification (SDS)

The template follows IEEE Std 1016 [1]. Use the cover page, Document History and Document Sign-Off from Part 0. This SDS does not repeat the SRS. It points to the SRS section and adds only design content.

**Document Information**

| Field | Value |
|---|---|
| Customer | FAST School of Computing, NUCES Karachi (lab deployment) |
| Project | SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs |
| Document | Software Design Specification |
| Document version | 1.1 |
| Related SRS version | 1.1 |
| Status | [Fill in: Draft, Reviewed or Approved] |
| Author(s) | Aman Malik, Muhammad Maarij, Syed Tuaha Ahmed |
| Approver(s) | Dr. Farrukh Salim Sheikh |
| Issue date | [Fill in: DD/MM/YYYY] |
| Document location | github.com/maarijimran/smartroute (private), folder `docs/` |

**Definitions, Acronyms and Abbreviations**

The terms of SRS §1.3 and the abbreviations in Part 0 apply. These design terms are added.

| Term | Description |
|---|---|
| SDS | Software Design Specification |
| Pipeline | The single path every request follows, from context to learning (`core/pipeline.py`) |
| Plan | What the pipeline prepares before dispatch: routes, eligible set, features and policy |
| Tier slot | The fixed database row that holds a tier's model. Its name never changes. |
| Arm | One choice of a learning policy, here one tier slot |
| Model key | A model's identity in Router v2, written `<vendor>:<model_id>` |
| Query model | The trained part of Router v2 that turns request features into difficulty and skills |
| Calibration bank | The 165 automatically scored questions used to calibrate a new model |
| Router model | The small local model (qwen3:1.7b by default) that the LLM router asks to choose |
| Fernet | Symmetric encryption from the `cryptography` library, used for provider keys |

## 1. Introduction

### 1.1 Purpose of Document

This SDS describes how SmartRoute version 1.1 is designed to meet the requirements in SRS version 1.1 [2]. It covers the architecture, data, components, algorithms, interfaces and security. Developers use it to build and maintain the system. Testers use it to design tests. The supervisor and the committee use it to assess the design.

### 1.2 Intended Audience

* The supervisor.
* The project team.
* The evaluation committee.
* Future maintainers.

### 1.3 Project Overview

SmartRoute is a self hosted gateway that sends each request to a local model or a permitted cloud model, as described in SRS Section 2. Every request follows one pipeline: context, privacy decision with an audit row, eligibility, a routing policy, a final outgoing check, dispatch and learning. Two router families are designed. Router v1 uses ridge regression per tier with bandits. Router v2 uses item response theory with model cards and calibration, and it is the default. A third option, the LLM router, lets a small local model choose using Router v2's estimates.

### 1.4 Scope of the Design

This design covers the backend (gateway, privacy, routing, providers, documents and OCR, context, retention and APIs), the database, the web interface, the evaluation and training tooling and the deployment. It does not cover the inner workings of the third party models and servers (Ollama, vLLM, Presidio and GLiNER) or of the cloud APIs. Deferred to FYP-II: the Docker deployment on Linux, running the Unlimited-OCR model and running real cloud tiers.

### 1.5 Document Conventions and References

Diagrams use UML 2.x notation drawn with Mermaid. Requirement, use case and test case IDs are the same as in SRS 1.1. Python modules are written as file names, such as `core/pipeline.py`. This SDS depends on SRS 1.1 [2], the approved proposal [3], the research guide that the build follows and IEEE Std 1016 [1].

## 2. Design Considerations

Some issues had to be settled before the design could be complete. Privacy must be enforced so that no routing policy can ever pick a forbidden model. The router must survive the replacement of a tier's model. The design must fit one GPU and a small cloud budget. It must also run today on a Windows server without Docker.

### 2.1 Assumptions and Dependencies

* Python 3.11 or newer with FastAPI 0.115 or newer, SQLAlchemy 2 and Pydantic 2 on the backend. Next.js 15 with React 19 on the frontend.
* Ollama serves models over HTTP and reports token counts. Each model's context window is set in its registry params (`num_ctx`): 16k for the local and cheap stand ins and 8k for the 27B strong stand in. Without it Ollama cuts the prompt silently.
* vLLM serves the Unlimited-OCR model on the private network (not run yet). Where no GPU is free for OCR, the Tesseract program reads images on the CPU.
* The LLM router's model is served by the local Ollama server unless another local endpoint is set.
* Cloud providers return token usage. Prices are entered for each tier with a date.
* There is one backend process. The rate limiter, the response cache and the learner lock live in memory.
* The embedding projection (`features.json`, version `a38136b668fa`) is fixed. Router v1 and Router v2 both use it.

### 2.2 Design Constraints

* **Privacy is a strict constraint.** It is a filter before the policy and never a reward term.
* **Budget.** USD 100. Every call is written to a cost ledger and budgets are checked before dispatch.
* **Overhead below 500 ms.** Cheap features and closed form models on the request path. No model call for routing.
* **One server.** Docker Compose with five containers. The server runs Windows without Docker for now, so the design also supports SQLite and a virtual environment.
* **OpenAI compatibility** for the `/v1` endpoints.
* **Untrusted code** written by models during evaluation runs only in a sandbox away from the server.

### 2.3 Design Goals and Principles

| Quality goal | Priority | How the design supports it |
|---|---|---|
| Privacy and security | 1 | Detection is separate from enforcement. Ineligible models are removed before routing. A final check runs on the outgoing payload. Errors fail closed. The audit holds no raw text. Keys are encrypted. Roles are checked on the server. Only the superadmin sets tier keys. |
| Correctness of the research | 2 | One pipeline for the chat, the API and the benchmark. Propensities are logged. Learner state is versioned. Seeds are fixed. The test split is never used for fitting. Results folders carry fingerprints. |
| Maintainability and extensibility | 3 | Provider adapters share one interface. Tiers are slots. Policies share one select interface. The policy is one validated document. Router v2 cards are stored by model identity. |
| Performance | 4 | Linear and IRT models with closed form prediction. Regex detectors run first. An exact match cache in memory. SSE streaming. |
| Usability | 5 | The chat comes first. Labels are short. Route details show a score table and refusals use plain words. |

### 2.4 Risks and Volatile Areas

| Risk / volatile area | Impact | Design mitigation |
|---|---|---|
| Provider APIs, models and prices change | H | Adapters keep vendor code apart. Tiers are data. Prices carry a date. |
| A tier's model is replaced | H | Tier slots keep the weights (Router v1). Router v2 cards follow the model's identity and a new model is calibrated with 20 to 60 questions. |
| Detectors miss names when only regex runs | H | Layered detectors, labels and local only mode. Documents are confidential by default. The privacy suite runs after each change. |
| Detectors over block (GLiNER reads numbers as identifiers) | M | The error keeps data local, which is safe. An open decision is to leave structured identifiers to the regex. |
| A learner gets worse after drift or bad feedback | M | Versioned arms with rollback. The LinUCB discount γ. An instant switch to rules. Cards keep their uncertainty. |
| The LLM router's model answers badly or slowly | M | Its answer must follow a JSON schema whose model field lists only eligible names. A 20 s timeout. A fallback to Router v2 and then rules. |
| Router v2 features do not match on a machine | M | A compatibility check. A fallback to rules with the reason. The activation script checks first. |
| GPU memory | M | Separate containers. OCR can be switched off. Smaller models can be selected. |
| The schema changes after deployment | M | All tables live in one module. Alembic is planned. |
| Several backend workers later | L | Persistent state is in the database. The parts held in memory are listed so they can move to a shared store. |

## 3. System Architecture

SmartRoute is split into a web frontend, a gateway backend, a database and three kinds of model server. The frontend runs in the user's browser. The backend, the database, Ollama and the OCR server run on the institution's GPU server. Cloud providers are outside and are reached only for permitted requests.

### 3.1 System Level Architecture

Users in a browser and developer applications reach the gateway over HTTPS. The gateway talks to the local model server (Ollama), to the OCR server (vLLM on the private network), to the database and, only for permitted requests, to cloud providers. Errors are handled the same way everywhere, as described in Section 4.

**[Insert component or package diagram]** Figure 1: System level architecture (component/package diagram). Draw it from the table below and Record §22.1.

| Component | Responsibility | Interfaces |
|---|---|---|
| Web frontend (Next.js) | Chat, settings pages and themes in the browser | HTTPS and JSON to the backend. SSE for streamed answers. |
| Router API (`/v1`) | OpenAI compatible entry point for developer applications | HTTPS and JSON with `sr-` keys. SSE when streaming. |
| Gateway backend (FastAPI) | Authentication, chat, documents, tiers, policy, audit and analytics endpoints | REST over HTTPS. Calls the pipeline in the same process. |
| Request pipeline | Context, privacy gate, eligibility, routing policy, final check, dispatch, retry and logging | Python calls to the privacy, routing and provider modules |
| Privacy gate | Detection (regex, Presidio, GLiNER) and the cloud permission decision | Python calls from the pipeline |
| Router | Rules, Router v1, Router v2 and LLM router policies, learner state, model cards and calibration | Python calls. Reads and writes learner state and cards in the database. HTTP to the router model on Ollama. |
| Provider adapters | Calls to Ollama, OpenAI compatible, Azure and Anthropic endpoints | HTTPS or HTTP with JSON. Streaming responses. |
| Document and OCR service | Extraction, chunking, BM25 search and the OCR backends (Tesseract or vLLM) | Python calls. HTTP to the local OCR server, or the local Tesseract program. |
| Database (PostgreSQL or SQLite) | Users, sessions, documents, events, audit, policy, learner state and cards | SQL through SQLAlchemy |
| Ollama | Local model inference | HTTP on the private network |
| OCR server (vLLM) | Reads images and scanned pages | HTTP on the private network |
| Cloud providers | Cheap and strong cloud models | HTTPS, only for permitted requests |

### 3.2 Software Architecture

The backend is layered and every request goes through one pipeline. Each layer calls only the layer below it. The frontend talks to the API layer over HTTPS.

| Layer | Components |
|---|---|
| Presentation | Next.js pages (chat and settings) and the router API `/v1` |
| API | FastAPI routers: auth, chat, documents, registry (tiers and keys), policy (policy, learner and audit), analytics and openai_compat |
| Application | `core/pipeline.py` (prepare, run, record), `core/context.py` and `core/retention.py` |
| Domain | Privacy (`scanner.py`, `gate.py`). Routing (`policies.py`, `arms.py`, `state.py`, `reward.py`, `features.py`, `qfeatures.py`, `irt.py`, `router_v2.py`, `calibration.py`, `llm_router.py`). Tiers (`tiers.py`). Documents (`documents.py`, `ocr.py`). |
| Infrastructure | Providers (`ollama`, `openai_compat`, `azure`, `anthropic`, `mock`), SQLAlchemy models, settings and security (scrypt, JWT, Fernet) |
| Tooling (offline) | `evaluation/` (workload, scoring, judge, code_grading, analysis, router_v2_training, router_v2_eval, privacy_suite) and `scripts/` |

**[Insert architecture diagram]** Figure 2: Layered software architecture

### 3.3 Deployment Architecture

* **Target.** One GPU server runs Docker Compose with five containers: `postgres`, `ollama` (GPU), `ocr` (vLLM on the GPU, private network only), `backend` and `frontend`. Clients connect over HTTPS. The backend reaches the cloud only for permitted requests.
* **Current.** The Windows 11 lab server has no Docker. The backend runs in a virtual environment with SQLite and Ollama runs natively. Model files are on drive D:. OCR is off.
* **Training.** Kaggle notebooks with 2 T4 GPUs run collection, judging, code grading and training. Their output is downloaded and committed as artefacts and results.
* **Demonstration.** The backend runs on Kaggle with 2 T4 GPUs and the laptop frontend reaches it through a Cloudflare tunnel. Ollama serves only the local model (gpt-oss:20b) and the router model (qwen3:1.7b). OCR uses Tesseract on the CPU and is switched on only if a test image reads back correctly. With a Gemini key the cheap and strong tiers are Gemini Flash-Lite and Gemini Flash on the free tier, through the OpenAI compatible adapter. Their paid list prices are used for routing and cost figures, so C_ref is set from the strong model's price to about $0.0014. The free tier bills nothing. Calibration calls are paced to the plan's requests per minute and wait out HTTP 429. This setup has not yet run against the real Gemini API.

**[Insert deployment diagram]** Figure 3: Deployment diagram (Record §22.9)

### 3.4 Technology Stack

| Layer / purpose | Technology | Version | Justification |
|---|---|---|---|
| Front end | Next.js (App Router), React, TypeScript | Next 15.1, React 19, TypeScript 5.7 | A typed and fast single page app with routing on the server |
| Front end styling | Tailwind CSS and CSS variables | Tailwind 3.4 | Light, dark and system themes from one palette |
| Front end libraries | react-markdown with remark-gfm, Recharts | 9.1 and 4.0, Recharts 2.15 | Markdown answers with tables and lists. Analytics charts. |
| Back end | Python, FastAPI, Uvicorn | Python 3.11 on the server and 3.13 on the laptop and Kaggle. FastAPI 0.115 or newer (0.141 on Kaggle). | Async streaming with SSE, validation and the ML ecosystem |
| Validation and settings | Pydantic 2, pydantic-settings | Prefix `SMARTROUTE_` for settings | One validated policy document and typed configuration |
| Database | SQLAlchemy 2 with PostgreSQL 16 in production and SQLite on the server today and in tests | PostgreSQL 16 | JSON columns for features, eligibility and learner state |
| Authentication and secrets | PyJWT, scrypt password hashes, Fernet from `cryptography` | Tokens last 480 minutes | Signed tokens and keys encrypted at rest |
| Provider clients | httpx and the official `anthropic` SDK | Pinned in requirements | Adapters for Ollama, OpenAI compatible, Azure and Anthropic |
| Documents | pypdf, pypdfium2, Pillow and our own BM25 | Files up to 10 MB and 100 pages | Local text extraction, page rendering for OCR and image encoding |
| Local inference | Ollama | Current stable | The local tier and the stand in tiers on the GPU |
| OCR on the GPU (not run yet) | vLLM serving `baidu/Unlimited-OCR` (3B, MIT licence) | Not pinned yet | Photos and scanned PDFs on the institution's server only |
| OCR on the CPU | The Tesseract program (Apache 2.0) with English | Installed program | Reads photos and scans locally where no GPU is free for OCR, as in the Kaggle demo |
| Router model | qwen3:1.7b through Ollama, temperature 0, JSON schema output | Setting `SMARTROUTE_ROUTER_LLM_MODEL` | A small local model for the LLM router policy |
| Cloud models in the demo | Google Gemini Flash-Lite and Gemini Flash through the OpenAI compatible adapter | Free tier | Real cloud tiers for the demonstration at no cost |
| Third party services: privacy detection | Regex with checksums (Luhn, IBAN mod 97), Microsoft Presidio with spaCy `en_core_web_lg`, GLiNER (`nvidia/gliner-pii`) | Presidio 2.2, spaCy 3.8, GLiNER 0.2 | Exact identifiers plus learned detection of names and addresses |
| Features | sentence-transformers `all-MiniLM-L6-v2` (384 dimensions) reduced by PCA to 16 | `features.json` version `a38136b668fa` | Small local embeddings describe the request |
| Learning | NumPy (ridge, LinUCB, IRT model, Adam, Laplace updates) | NumPy 2.1 | Closed form, fast and easy to inspect. No GPU needed. |
| ML tooling | scikit-learn, pandas, Hugging Face `datasets`, tiktoken, PyTorch on the server and Kaggle only | torch 2.11 cu130 on Kaggle | Workload building, PCA and data loading |
| Judges | gemma4:26b and mistral-small:24b through Ollama | Temperature 0, JSON schema | Correctness grades for free form answers |
| Code grading | Our own sandbox (`app/evaluation/code_grading.py`) | CPU, memory and file limits and an empty environment | Runs the HumanEval and MBPP unit tests on model code, on Kaggle only |
| Tests | pytest, FastAPI TestClient, SQLite in memory, mock providers | 258 tests | Laptop tests need no model, dataset or network |
| Deployment | Docker Compose (postgres, ollama, ocr, backend, frontend) and the NVIDIA Container Toolkit | Not built yet. The server runs Windows without Docker. | One command install on Linux |
| Training platform | Kaggle notebooks with 2 T4 GPUs | Stage by stage and resumable | Free GPU hours for collection and judging |
| Collaboration | Git and GitHub (private) | Not applicable | History, review and shared context |

## 4. Design Strategy

| Area | Decision |
|---|---|
| Future extension / enhancement | A new provider is set on a tier with an existing adapter, or added as one Provider subclass. A new policy implements `select()` and is chosen by name. A new detector plugs into `PrivacyScanner` and is checked by the suite. A new setting goes into `PolicyConfig`, and stored policies without it get the default. A new model is calibrated, not retrained (Router v2). |
| Reuse | FastAPI, SQLAlchemy, Pydantic, Next.js and React (MIT). Presidio (MIT). GLiNER (Apache 2.0). sentence-transformers (Apache 2.0). Ollama (MIT). vLLM (Apache 2.0). The OpenAI Chat Completions format for `/v1`. IRT from psychometrics [4] as applied to routing by IRT-Router [5]. |
| User interface paradigm | A responsive single page web app with the chat first. A collapsible sidebar (New chat, Recents and the account menu). A message box with a "+" menu, an options menu and a model picker. Every other page is under Settings. Themes come from CSS variables. |
| Data management | One relational database. JSON columns hold features, eligibility, learner state and cards. A retention sweep deletes data after 60 minutes, 30 days and 365 days. An exact match response cache (1 hour, 2,000 entries) is keyed by user and privacy mode and never used for confidential requests. Artefacts (weights and the bank) are versioned files in git with SHA-256 fingerprints. |
| Concurrency and synchronization | Each request has its own database session and commits after each step, so the event exists even if streaming fails. Learner updates run under a lock and create a new version. Summaries run in a background thread with the local model only. Calibration runs in one background thread per tier, one at a time. The Router v2 artefact is cached and reloaded when the file changes. |
| Error handling and logging | Pydantic validation returns 422. HTTP codes: 401 for credentials, 403 for a role or privacy block (`privacy_policy_block` on `/v1`), 404, 409 for a second model in a tier, a running calibration or a Stop with nothing running, 413 for a file that is too large, 422 for a slot that is not configured, 429 for the rate limit and 503 when no model or OCR is available. A provider failure marks the model unhealthy and retries once. A detector error fails closed. Logs hold IDs, statuses and timings and never prompts or answers. |

## 5. Detailed System Design

### 5.1 Database Design

#### 5.1.1 ER Diagram

**[Insert ER diagram showing entities, attributes, keys and cardinalities]** Figure 4: Entity relationship diagram (Record §22.10)

The main relationships are these:

* A user owns chat sessions, documents and API keys and makes routing events. Each of these is one to many.
* A session has many messages. A document has many chunks.
* A routing event has many attempts and many feedback rows. It has at most one confidential event and at most one row of event features.
* A model entry (tier slot) has at most one tier credential.
* Model cards point to models by `model_key` (provider:model_id) and not by a foreign key.
* The policy settings have a change history.
* Policy states hold the versions of the Router v1 learners.

#### 5.1.2 Data Dictionary

There are 17 tables. Every id is a 32 character hex string made from a random UUID unless noted. Every timestamp is UTC without a time zone, and "now" means the current UTC time when the row is written. Length is given for text columns only.

**Entity "users": a person who signs in to the system.**

| Field | Value |
|---|---|
| Entity name | users |
| Alias | User, account |
| Where used / how used | Written by sign up, user management and permission changes. Read on every request to check the role, the active flag, the confidential permission and the budget. |
| Content description | One record is one person with one role in the organisation. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the user | VARCHAR | 32 | NO | new id | PK |
| email | Sign in email, unique | VARCHAR | 255 | NO | None | UNIQUE, INDEX |
| name | Display name | VARCHAR | 255 | NO | empty | |
| password_hash | Salted scrypt hash of the password | VARCHAR | 255 | NO | None | |
| role | superadmin, admin or user | VARCHAR | 16 | NO | user | |
| is_active | Whether the account may sign in and use its keys | BOOLEAN | N/A | NO | true | |
| allow_confidential_cloud | Confidential cloud permission. NULL means inherit the organisation default. | BOOLEAN | N/A | YES | NULL | |
| monthly_budget_usd | The user's monthly spending cap | FLOAT | N/A | YES | NULL | |
| created_at | When the account was created | DATETIME | N/A | NO | now | |

**Entity "policy_settings": the organisation's current policy.**

| Field | Value |
|---|---|
| Entity name | policy_settings |
| Alias | Policy |
| Where used / how used | Written by Settings then Policy. Read by the pipeline on every request. |
| Content description | A single row (id 1) holding the whole validated policy document. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Row number, always 1 | INTEGER | N/A | NO | None | PK |
| data | The whole `PolicyConfig` as JSON | JSON | N/A | NO | {} | |
| updated_at | When the policy was last saved | DATETIME | N/A | NO | now | |
| updated_by | Id of the user who saved it | VARCHAR | 32 | YES | NULL | |

**Entity "policy_changes": the history of policy, user and tier changes.**

| Field | Value |
|---|---|
| Entity name | policy_changes |
| Alias | Policy history |
| Where used / how used | Written when the policy, a user's permission or a tier changes. Read by the History view. |
| Content description | One change by one person, with the old and new value of each field. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the change | VARCHAR | 32 | NO | new id | PK |
| created_at | When the change was made | DATETIME | N/A | NO | now | INDEX |
| actor_id | Id of the person who made it | VARCHAR | 32 | NO | None | |
| actor_email | Email of that person | VARCHAR | 255 | NO | None | |
| target | "policy", "user:<id>" or a tier | VARCHAR | 64 | NO | None | |
| changes | {field: [old, new]}. Keys appear as hints only. | JSON | N/A | NO | None | |

**Entity "model_entries": the tier slots.**

| Field | Value |
|---|---|
| Entity name | model_entries |
| Alias | Tier slot, model entry |
| Where used / how used | Written by Settings then Models (`PUT /api/tiers/{tier}`). Read by the pipeline for eligibility, cost and dispatch. Health fields are updated after each call. |
| Content description | One slot holds the single model of one tier. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the slot | VARCHAR | 32 | NO | new id | PK |
| name | Stable slot name used by the learners, such as local-default, cheap or strong | VARCHAR | 64 | NO | None | UNIQUE, INDEX |
| display_name | Name shown in the interface | VARCHAR | 128 | NO | empty | |
| vendor | A supported provider: ollama, anthropic, openai, gemini, azure_openai, openrouter, groq, deepseek, together or openai_compatible | VARCHAR | 32 | NO | None | |
| model_id | Provider model name or Azure deployment | VARCHAR | 128 | NO | None | |
| tier | local, cheap or strong | VARCHAR | 16 | NO | None | |
| is_local | Whether the model runs on the institution's server | BOOLEAN | N/A | NO | false | |
| base_url | Endpoint of the provider | VARCHAR | 512 | YES | NULL | |
| context_window | Largest prompt plus output in tokens | INTEGER | N/A | NO | 8192 | |
| max_output_tokens | Largest answer in tokens | INTEGER | N/A | NO | 2048 | |
| price_in_per_mtok | USD per million input tokens | FLOAT | N/A | NO | 0.0 | |
| price_out_per_mtok | USD per million output tokens | FLOAT | N/A | NO | 0.0 | |
| price_updated_at | When the prices were set | DATETIME | N/A | NO | now | |
| params | Adapter options such as num_ctx, think, simulated latency and reasoning overhead | JSON | N/A | NO | {} | |
| enabled | Whether the slot is switched on. Only one per tier. | BOOLEAN | N/A | NO | true | |
| latency_ewma_ms | Live latency estimate | FLOAT | N/A | NO | 3000.0 | |
| unhealthy_until | The model is skipped until this time | DATETIME | N/A | YES | NULL | |
| last_error | The last call error | TEXT | N/A | YES | NULL | |
| created_at | When the slot was created | DATETIME | N/A | NO | now | |

**Entity "provider_credentials": the encrypted provider keys.**

| Field | Value |
|---|---|
| Entity name | provider_credentials |
| Alias | Tier key |
| Where used / how used | Written when the superadmin sets a tier's key. Read and decrypted only at dispatch. Lists show the hint only. |
| Content description | One encrypted key for one tier of the organisation. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the key | VARCHAR | 32 | NO | new id | PK |
| user_id | NULL for an organisation key, the only kind used now | VARCHAR | 32 | YES | NULL | FK users.id, INDEX |
| vendor | Provider of the key | VARCHAR | 32 | NO | None | INDEX |
| label | "tier:<tier>" | VARCHAR | 128 | NO | empty | |
| base_url | Endpoint used with the key | VARCHAR | 512 | YES | NULL | |
| api_version | API version, for Azure | VARCHAR | 32 | YES | NULL | |
| encrypted_key | The key encrypted with Fernet | TEXT | N/A | NO | None | |
| key_hint | The last characters of the key | VARCHAR | 8 | NO | empty | |
| created_at | When the key was stored | DATETIME | N/A | NO | now | |

**Entity "api_keys": SmartRoute keys for the router API.**

| Field | Value |
|---|---|
| Entity name | api_keys |
| Alias | SmartRoute key |
| Where used / how used | Written by Settings then API. Read on every `/v1` call to identify the user and the privacy mode. |
| Content description | One key of one user. Only its hash is stored. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the key | VARCHAR | 32 | NO | new id | PK |
| user_id | Owner of the key | VARCHAR | 32 | NO | None | FK users.id, INDEX |
| name | Name given by the user | VARCHAR | 128 | NO | empty | |
| prefix | The visible start of the key (sr-...) | VARCHAR | 16 | NO | None | |
| key_hash | SHA-256 hash of the full key | VARCHAR | 64 | NO | None | UNIQUE, INDEX |
| default_privacy_mode | cloud_allowed or local_only | VARCHAR | 16 | NO | cloud_allowed | |
| revoked | Whether the key was revoked | BOOLEAN | N/A | NO | false | |
| created_at | When the key was made | DATETIME | N/A | NO | now | |
| last_used_at | When the key was last used | DATETIME | N/A | YES | NULL | |

**Entity "documents": uploaded files.**

| Field | Value |
|---|---|
| Entity name | documents |
| Alias | Document, upload |
| Where used / how used | Written by uploads. Read when a chat uses the document. Deleted by the retention sweep unless kept. |
| Content description | One uploaded file of one user. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the document | VARCHAR | 32 | NO | new id | PK |
| user_id | Owner of the document | VARCHAR | 32 | NO | None | FK users.id, INDEX |
| filename | Original file name | VARCHAR | 255 | NO | None | |
| label | public or confidential | VARCHAR | 16 | NO | confidential | |
| pages | Number of pages | INTEGER | N/A | NO | 0 | |
| n_chunks | Number of chunks | INTEGER | N/A | NO | 0 | |
| sha256 | Hash of the file | VARCHAR | 64 | NO | None | |
| ocr_pages | Pages read by OCR | INTEGER | N/A | NO | 0 | |
| persist | Keep the document beyond the session expiry | BOOLEAN | N/A | NO | false | |
| created_at | When it was uploaded | DATETIME | N/A | NO | now | |
| last_used_at | When it was last used | DATETIME | N/A | NO | now | |

**Entity "document_chunks": the pieces of a document used for search.**

| Field | Value |
|---|---|
| Entity name | document_chunks |
| Alias | Chunk |
| Where used / how used | Written after extraction. Read by BM25 search when a question uses the document. |
| Content description | One piece of text from one page of a document. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the chunk | VARCHAR | 32 | NO | new id | PK |
| document_id | Document the chunk belongs to. Deleted with it. | VARCHAR | 32 | NO | None | FK documents.id, INDEX |
| idx | Position of the chunk in the document | INTEGER | N/A | NO | None | |
| page | Page the chunk comes from | INTEGER | N/A | NO | 0 | |
| text | Text of the chunk | TEXT | N/A | NO | None | |

**Entity "chat_sessions": conversations.**

| Field | Value |
|---|---|
| Entity name | chat_sessions |
| Alias | Chat, session |
| Where used / how used | Written by the chat when the first message is sent and when options change. Read for Recents and for each new message. |
| Content description | One conversation of one user. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the chat | VARCHAR | 32 | NO | new id | PK |
| user_id | Owner of the chat | VARCHAR | 32 | NO | None | FK users.id, INDEX |
| title | Title shown in Recents | VARCHAR | 255 | NO | New chat | |
| privacy_mode | cloud_allowed or local_only | VARCHAR | 16 | NO | cloud_allowed | |
| document_ids | Attached documents | JSON | N/A | NO | [] | |
| confidential | Set once confidential content enters the chat and never cleared | BOOLEAN | N/A | NO | false | |
| persist | Keep the history beyond the expiry | BOOLEAN | N/A | NO | false | |
| created_at | When the chat was created | DATETIME | N/A | NO | now | |
| last_active_at | When the chat was last used | DATETIME | N/A | NO | now | INDEX |

**Entity "chat_messages": messages in a conversation.**

| Field | Value |
|---|---|
| Entity name | chat_messages |
| Alias | Message |
| Where used / how used | Written for each question and answer. Read to show the chat and to build the context. |
| Content description | One question or one answer in a chat. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the message | VARCHAR | 32 | NO | new id | PK |
| session_id | Chat the message belongs to. Deleted with it. | VARCHAR | 32 | NO | None | FK chat_sessions.id, INDEX |
| role | user or assistant | VARCHAR | 16 | NO | None | |
| content | Text of the message | TEXT | N/A | NO | None | |
| event_id | Routing event of an answer | VARCHAR | 32 | YES | NULL | |
| meta | Route details and scores | JSON | N/A | NO | {} | |
| created_at | When the message was written | DATETIME | N/A | NO | now | |

**Entity "routing_events": one routed request. It holds metadata only and never text.**

| Field | Value |
|---|---|
| Entity name | routing_events |
| Alias | Event |
| Where used / how used | Written by the pipeline for every chat, API and evaluation request. Read by analytics, the route details, ratings and the learners. |
| Content description | One request with its decision, its outcome and its learning signal. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the event | VARCHAR | 32 | NO | new id | PK |
| created_at | When the request arrived | DATETIME | N/A | NO | now | INDEX |
| user_id | User who sent it | VARCHAR | 32 | NO | None | INDEX |
| source | chat, api or eval | VARCHAR | 16 | NO | None | |
| session_id | Chat of the request | VARCHAR | 32 | YES | NULL | |
| api_key_id | API key of the request | VARCHAR | 32 | YES | NULL | |
| task | Kind of task | VARCHAR | 16 | NO | chat | |
| privacy_mode | cloud_allowed or local_only | VARCHAR | 16 | NO | None | |
| sensitive | Whether confidential content was found or declared | BOOLEAN | N/A | NO | false | |
| features | Router v1 feature vector | JSON | N/A | NO | [] | |
| eligible | Models left after eligibility | JSON | N/A | NO | [] | |
| exclusions | {model: reason} for removed models | JSON | N/A | NO | {} | |
| policy_name | Policy that decided | VARCHAR | 32 | NO | empty | |
| policy_version | Learner version that decided | INTEGER | N/A | NO | 0 | |
| chosen_model | Slot chosen by the policy | VARCHAR | 64 | YES | NULL | INDEX |
| served_model | Model that actually answered | VARCHAR | 128 | YES | NULL | |
| propensity | Probability of the chosen action | FLOAT | N/A | YES | NULL | |
| explored | Whether the choice was exploration | BOOLEAN | N/A | NO | false | |
| explanation | Reason for the choice in words | TEXT | N/A | NO | empty | |
| status | ok, abstained, failed, empty, truncated, refused, cache_hit or cancelled | VARCHAR | 16 | NO | None | INDEX |
| est_in_tokens | Estimated input tokens before dispatch | INTEGER | N/A | NO | 0 | |
| est_out_tokens | Estimated output tokens before dispatch | INTEGER | N/A | NO | 0 | |
| in_tokens | Measured input tokens | INTEGER | N/A | NO | 0 | |
| out_tokens | Measured output tokens | INTEGER | N/A | NO | 0 | |
| cost_usd | Cost of all attempts of the request | FLOAT | N/A | NO | 0.0 | |
| latency_ms | Total latency | FLOAT | N/A | NO | 0.0 | |
| ttft_ms | Time to the first token | FLOAT | N/A | YES | NULL | |
| routing_overhead_ms | Time from receipt to dispatch | FLOAT | N/A | NO | 0.0 | |
| attempts | Number of model calls | INTEGER | N/A | NO | 0 | |
| fallback_from | Model that failed before a retry | VARCHAR | 64 | YES | NULL | |
| context_compressed | Whether older turns were summarised | BOOLEAN | N/A | NO | false | |
| cache_hit | Whether the answer came from the cache | BOOLEAN | N/A | NO | false | |
| human_score | Score from a rating | FLOAT | N/A | YES | NULL | |
| auto_score | Score from an automatic scorer | FLOAT | N/A | YES | NULL | |
| quality | Combined quality Q | FLOAT | N/A | YES | NULL | |
| quality_source | Where Q came from | VARCHAR | 16 | YES | NULL | |
| reward | Reward R | FLOAT | N/A | YES | NULL | |
| reward_applied | Whether a learner has used the reward. Indexed with created_at to find pending rewards. | BOOLEAN | N/A | NO | false | INDEX |
| confidential_event_id | Audit row of the request | VARCHAR | 32 | YES | NULL | |

**Entity "attempts": the cost ledger.**

| Field | Value |
|---|---|
| Entity name | attempts |
| Alias | Attempt, cost ledger |
| Where used / how used | Written for every model call, including retries, judges, benchmark runs and calibration. Read by budget checks and analytics. |
| Content description | One call to one model and what it cost. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the attempt | VARCHAR | 32 | NO | new id | PK |
| created_at | When the call was made | DATETIME | N/A | NO | now | INDEX |
| event_id | Routing event of the call | VARCHAR | 32 | YES | NULL | INDEX |
| user_id | User who is charged | VARCHAR | 32 | NO | None | INDEX |
| model_name | Slot that was called | VARCHAR | 64 | NO | None | |
| purpose | answer, retry, judge, benchmark or calibration | VARCHAR | 16 | NO | answer | |
| credential_scope | local or platform | VARCHAR | 16 | NO | local | |
| status | Result of the call | VARCHAR | 16 | NO | None | |
| in_tokens | Input tokens | INTEGER | N/A | NO | 0 | |
| out_tokens | Output tokens | INTEGER | N/A | NO | 0 | |
| cost_usd | Cost of the call | FLOAT | N/A | NO | 0.0 | |
| latency_ms | Latency of the call | FLOAT | N/A | NO | 0.0 | |
| error | Error text if the call failed | TEXT | N/A | YES | NULL | |

**Entity "feedback": human ratings.**

| Field | Value |
|---|---|
| Entity name | feedback |
| Alias | Rating |
| Where used / how used | Written by the rate button and by `/v1/feedback`. Read when quality and reward are computed. |
| Content description | One rating of one answer by one user. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the rating | VARCHAR | 32 | NO | new id | PK |
| created_at | When the rating was given | DATETIME | N/A | NO | now | |
| event_id | Routing event that was rated | VARCHAR | 32 | NO | None | INDEX |
| user_id | User who rated | VARCHAR | 32 | NO | None | |
| correctness | Score from 1 to 5 | INTEGER | N/A | NO | None | |
| relevance | Score from 1 to 5 | INTEGER | N/A | NO | None | |
| completeness | Score from 1 to 5 | INTEGER | N/A | NO | None | |
| usefulness | Score from 1 to 5 | INTEGER | N/A | NO | None | |
| comment | Free comment | TEXT | N/A | NO | empty | |

**Entity "confidential_events": the audit log.**

| Field | Value |
|---|---|
| Entity name | confidential_events |
| Alias | Audit row |
| Where used / how used | Written by the privacy gate for every confidential request. Read by Settings then Audit. |
| Content description | The decision on one confidential request, without its raw text. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the audit row | VARCHAR | 32 | NO | new id | PK |
| created_at | When the request was decided | DATETIME | N/A | NO | now | INDEX |
| user_id | User who sent it | VARCHAR | 32 | NO | None | INDEX |
| user_email | Email of that user | VARCHAR | 255 | NO | None | |
| source | chat or api | VARCHAR | 16 | NO | None | |
| privacy_mode | Privacy mode of the request | VARCHAR | 16 | NO | None | |
| triggers | Why it counted as confidential | JSON | N/A | NO | [] | |
| entity_types | Types of personal data found | JSON | N/A | NO | [] | |
| decision | cloud_allowed or cloud_blocked | VARCHAR | 32 | NO | None | |
| decision_reason | Reason for the decision | VARCHAR | 64 | NO | None | |
| consent_given | Whether the user consented | BOOLEAN | N/A | NO | false | |
| destination_model | Model the request went to | VARCHAR | 64 | YES | NULL | |
| left_trusted_boundary | Whether the content left the server | BOOLEAN | N/A | NO | false | |
| payload_sha256 | Hash of the exact payload | VARCHAR | 64 | NO | None | |
| masked_preview | Masked start of the text, at most 160 characters | TEXT | N/A | NO | empty | |
| routing_event_id | Routing event of the request | VARCHAR | 32 | YES | NULL | |

**Entity "policy_states": the Router v1 learners.**

| Field | Value |
|---|---|
| Entity name | policy_states |
| Alias | Learner version |
| Where used / how used | Written by batch updates, warm starts, imports and rollbacks. Read by the frozen, epsilon greedy and LinUCB policies. |
| Content description | One saved version of one learner. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the version | VARCHAR | 32 | NO | new id | PK |
| name | bandit, linucb or frozen | VARCHAR | 32 | NO | None | INDEX (with active) |
| version | Version number | INTEGER | N/A | NO | None | |
| active | Whether this version is in use | BOOLEAN | N/A | NO | true | INDEX (with name) |
| state | Ridge arms stored by slot name | JSON | N/A | NO | None | |
| note | Why the version was made | VARCHAR | 255 | NO | empty | |
| created_at | When it was saved | DATETIME | N/A | NO | now | |

**Entity "model_cards": the Router v2 cards.**

| Field | Value |
|---|---|
| Entity name | model_cards |
| Alias | Card |
| Where used / how used | Written by training import, calibration and ratings. Read by the calibrated policies and the tier cards in Settings then Models. |
| Content description | What is known about one model's ability for one router version. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| id | Unique identifier of the card | VARCHAR | 32 | NO | new id | PK |
| model_key | "<vendor>:<model_id>" | VARCHAR | 200 | NO | None | INDEX, UNIQUE with query_model_version |
| query_model_version | Router v2 version the card was fitted for | VARCHAR | 64 | NO | None | INDEX, UNIQUE with model_key |
| card | Abilities, level, covariance and count | JSON | N/A | NO | None | |
| status | calibrating, calibrated or learning | VARCHAR | 16 | NO | learning | |
| calibration | Questions asked, uncertainty, cost and error | JSON | N/A | NO | {} | |
| updated_at | When the card last changed | DATETIME | N/A | NO | now | |

**Entity "event_query_features": the Router v2 features of a request.**

| Field | Value |
|---|---|
| Entity name | event_query_features |
| Alias | Event features |
| Where used / how used | Written by the pipeline when Router v2 routes. Read when a rating updates the answering model's card. |
| Content description | The 35 features of one routed request and whether its rating was applied. |

| Column | Description | Type | Length | Nullable | Default | Key |
|---|---|---|---|---|---|---|
| event_id | Routing event the features belong to | VARCHAR | 32 | NO | None | PK |
| query_model_version | Router v2 version used | VARCHAR | 64 | NO | None | |
| xq | The 35 features | JSON | N/A | NO | None | |
| model_key | Model that answered | VARCHAR | 200 | YES | NULL | |
| card_applied | Whether a rating already updated the card | BOOLEAN | N/A | NO | false | |

### 5.2 Class and Component Design

**[Insert class diagram with attributes, methods and relationships]** Figure 5: Class diagram. Draw the Provider hierarchy, the policy family, ModelCard and QueryModel used by CalibratedPolicy, and Pipeline using PayloadGate and the policies.

| Class / component | Responsibility | Key methods / interfaces |
|---|---|---|
| `Pipeline` | Takes one request from context to learning | `prepare`, `run`, `run_to_completion`, `record_quality`. Builds a `Plan` (routes, eligible set, features `x`, `qf`, `xq`, policy) and streams an `Outcome`. |
| `ContextWindow`, `Summarizer` | Keep history within budget and write a local summary in the background | `build()`, `summarise()` |
| `PrivacyScanner` | Detection with regex, Presidio and GLiNER, with a filter for words that are not names | `scan(text)` returns findings |
| `PayloadGate` | Assesses every part, decides and runs the final check | `assess()`, `decide_cloud()`, `final_gate()` |
| `Provider` (abstract) with `OllamaProvider`, `OpenAICompatProvider`, `AzureProvider`, `AnthropicProvider` and `MockProvider` | Model calls with streaming, usage and cost | `stream()`, `cost_usd()`, `router_latency_ms()` |
| `ModelSpec` | Prices, context, reasoning overhead and simulated latency of a model | Data holder |
| `RulesPolicy`, `FixedPolicy`, `FrozenPolicy`, `EpsilonGreedyPolicy`, `LinUCBPolicy`, `CalibratedPolicy(ucb)` | Choose one candidate | `select(...)` returns a `Decision` (arm, propensity, explored, explanation, scores, breakdown) |
| `RidgeArm`, `ArmSet` | One ridge model per arm, versioned | `predict`, `uncertainty`, `update`, `to_json` |
| `QueryModel` | Router v2 difficulty and skills of a request | `project(x)` returns (φ, d). `ood_score`. |
| `ModelCard` | Ability, level and covariance of a model | `prior`, `predict`, `update` (Laplace), `quality_uncertainty` |
| `RouterV2` | Trained query model, cards and feature version | `compatible`, `incompatibility`, `vector` |
| Calibration runner | Bank, question choice and background calibration | `select_items` (D optimal), `calibrate`, `calibrate_tier`, `score_item` |
| Tier functions (`tiers.py`) | Slots, keys and weight carry over | `ensure_slots`, `set_tier`, `tier_credential`, `remap_arms_to_slots` |
| `LlmRoutingPolicy`, `LlmRouter` | Ask the local router model to choose one eligible model | `select(...)` returns a `Decision`. `build_prompt`, `answer_schema`, `choose`. Returns nothing on failure so the caller falls back. |
| `OcrClient`, `TesseractOcr` and document functions | OCR through vLLM or the Tesseract program, extraction, chunking and BM25 | `recognise`, `prepare_image`, `extract_document`, `retrieve` |
| Evaluation (`analysis.py`, `router_v2_training.py`, `router_v2_eval.py`, `judge.py`, `code_grading.py`) | Offline replay, training, E1 to E3 and grading | `train`, `e1`, `e2`, `e3`, `grade`, `run_program` |

### 5.3 Application Design

#### 5.3.1 Data Flow Diagrams

**Level 0.** The external entities are the User, the Developer application, the Superadmin, the Local model, the OCR server and the Cloud provider. A request goes into SmartRoute and an answer, route details and an audit row come out. The superadmin sends policy and tier settings.

**[Insert DFD level 0]** Figure 6: DFD Level 0

**Level 1.** The processes and their data stores are these:

* P1 Authenticate (store: users).
* P2 Build context and evidence (stores: documents, chunks, sessions).
* P3 Privacy gate (store: audit).
* P4 Eligibility and routing (stores: tiers, policy, learner states, model cards).
* P5 Dispatch and stream (local model, cloud provider).
* P6 Record and learn (stores: routing events, attempts, feedback, event features).
* P7 Administer (stores: users, policy changes, credentials).

**[Insert DFD level 1]** Figure 7: DFD Level 1

#### 5.3.2 Sequence Diagrams

**[Insert sequence diagram]** Figure 8: Sequence diagram, Send chat message (Record §22.7). The browser posts the message. The pipeline builds the context, runs the privacy gate and eligibility, asks the policy and checks the payload again. It then streams the model's answer back as SSE and stores the event.

**[Insert sequence diagram]** Figure 9: Sequence diagram, Call router API. The flow is the same as the chat, with key verification first. When no model is eligible the API returns HTTP 403 `privacy_policy_block` and no model is called.

**[Insert sequence diagram]** Figure 10: Sequence diagram, Upload document. The client sends the file to the documents API. The backend extracts the text or sends the image to local OCR, splits it into chunks and stores it with its label.

**[Insert sequence diagram]** Figure 11: Sequence diagram, Calibrate a tier's model (Record §22.5). The superadmin presses Calibrate and gets HTTP 202. A background thread picks the most informative questions, asks the model in batches of 10, scores the answers and updates the card until it stops.

**[Insert sequence diagram]** Figure 12: Sequence diagram, Rate an answer. The rating is stored and Q and R are computed. The event waits in a batch of 50, then the learner saves a new version. For Router v2 the answering model's card is updated.

#### 5.3.3 State Transition Diagrams

**[Insert state diagram]** Figure 13: State diagram, routing request. A request is received, then its context is built and assessed. Next comes the eligible set and the decision. From the decision it is either refused or dispatched. A dispatched request streams and ends as done, or it fails and is retried once and then ends as done or failed.

**[Insert state diagram]** Figure 14: State diagram, model card (Record §22.8). A card starts as uncalibrated or trained. Calibrate moves it to calibrating. When calibration ends it is calibrated. Ratings then move it to learning.

**[Insert state diagram]** Figure 15: State diagram, model health. A model is healthy. A failed call makes it unhealthy for 60 s. It becomes healthy again when the time passes or the superadmin resets it.

**[Insert state diagram]** Figure 16: State diagram, chat confidentiality. A chat is normal until confidential content enters it. It then becomes confidential and stays confidential.

**[Insert state diagram]** Figure 17: State diagram, learner version. A version is active. A new version makes it superseded. A rollback makes it active again.

#### 5.3.4 Activity Diagrams

**[Insert activity diagram]** Figure 18: Activity diagram, route a request (Record §22.2).

**[Insert activity diagram]** Figure 19: Activity diagram, cloud permission decision (Record §22.3).

**[Insert activity diagram]** Figure 20: Activity diagram, Router v2 training pipeline (Record §22.6).

### 5.4 Domain-Specific and Algorithmic Design

SmartRoute has three non routine parts: the privacy decision, the learned routers and the offline evaluation pipeline. Their design follows.

**A. Cloud permission (`decide_cloud`).** The checks run in this order:

```
if not policy.cloud_enabled:                return LOCAL_ONLY("cloud switched off")
if request.privacy_mode == "local_only":    return LOCAL_ONLY("local only chat or key")
if not assessment.sensitive:                return CLOUD_OK
if not user_permitted(user, policy):        return LOCAL_ONLY("not permitted")
if policy.require_consent and not consent:  return LOCAL_ONLY("consent required")
return CLOUD_OK_AUDITED
```

If a detector fails, `sensitive` becomes true and the cloud is blocked. The design fails closed.

**B. Eligibility.** A model is removed if any of these is true:

* It is not permitted, because it is a cloud model and the decision is LOCAL_ONLY.
* It is switched off, or unhealthy until a later time.
* It is a cloud tier without a key.
* `est_in + min(out_cap, max_output) + reasoning_overhead > context_window`.
* The user or platform budget would be exceeded.

Each exclusion reason is recorded. If the set is empty the request is refused.

**C. Reward.**

* c = 1 − min(cost/C_ref, 1) and l = 1 − min(latency/L_ref, 1).
* R = 0.5Q + 0.3c + 0.2l. A failure gives −1.
* In split mode the learners predict Q only. Cost and latency are calculated from prices and the EWMA latency.
* The value of a candidate is 0.5·Q̂ + 0.3·ĉ + 0.2·l̂. Here ĉ uses the estimated cost: the input tokens plus half the output cap.

**D. Router v1 (one ridge model per arm).**

* Ridge update: A ← A + xxᵀ, b ← b + y·x, θ = A⁻¹b, with λ = 1.
* Frozen: picks the arm with the highest value.
* Epsilon greedy: with probability ε it picks a random eligible arm. ε falls from 0.10 to 0.02 over 1,000 decisions. The propensity is (1−ε) + ε/K for the greedy arm and ε/K for the others.
* LinUCB: score = value + α·√(xᵀA⁻¹x) with α = 0.5. Forgetting uses γ = 0.995 (A ← γA + xxᵀ). The budget pacer λ = min(max(spent/expected − 1, 0), 1) raises the cost weight.
* Updates come in batches of 50 and change only the chosen arm. Each batch is a new version.

**E. Router v2 query model (training).**

```
Z = standardise(X)                         # 35 features
eta(i,m) = A[m] · (Z[i] W^T) + B[m] - Z[i] · w_d
loss = BCE(sigmoid(eta), y) + L2 (W, w_d, A)   # full batch Adam
choose (k, L2) by validation log loss; refit on train + validation
cards: Laplace update from each model's answers; prior = mean card, cov = spread + 0.25 I
```

**F. Card update (Bayesian, Laplace).** Newton steps on the log posterior use the current card as the prior. So updates can be applied batch by batch, for calibration and for ratings.

**G. Choosing calibration questions (D optimal).**

```
for each pick: info_i = p_i (1 - p_i) · φ_iᵀ Σ φ_i ; take argmax ; Σ ← Σ − (Σφφᵀ Σ) w / (1 + w φᵀΣφ)
ask in batches of 10; update card; stop at max 60, or after min 20 when mean sd on reference items < tolerance
```

**H. Calibrated policy.**

* For each eligible tier: (Q̂, sd) = card.predict(qm, xq). Extra variance is added when the request is out of distribution (score above 4).
* value = 0.5Q̂ + 0.3ĉ + 0.2l̂. The UCB variant adds α·0.5·sd.
* Candidates with Q̂ below the floor are dropped while another one clears it. If none clears it the best one is chosen anyway.
* The breakdown (Q̂, sd, terms, floor and card status) goes to the route details.

**I. Context window.** History up to 2,000 tokens is sent word for word. Beyond that, recent turns are sent word for word and older turns are replaced by the rolling local summary. Until a summary exists the most relevant older exchanges are used. Follow up questions inherit the task and the difficulty. Search adds the previous question's terms (weight 0.6) and the previous answer's terms (weight 0.3).

**J. Retrieval.** BM25 over the chunks (about 3,000 characters per page, split into chunks) returns the top 5 passages with page references.

**K. Grading (offline).** Each kind of question has its automatic scorer (Record §12). Free form answers go to the checklist judge. Code is graded with unit tests in the sandbox: a separate process with CPU, memory and file limits, an empty environment, a pass marker and a self check.

**L. Evaluation (offline).** Full information replay on the test split. Cost and latency are computed again for the tier a model sits in. Paired differences use a clustered bootstrap with 2,000 samples. The experiments are E1 to E3 (Record §14). The LLM router is not part of the offline evaluation.

**M. LLM router.** The prompt has four parts: the request (task, size, difficulty estimate and the question, shortened), the eligible models with Router v2's quality estimate, cost and latency and the cost and latency terms already worked out, the reward equation with the quality floor, and the answer format. The answer must be JSON that follows a schema: a quality estimate for each model, one model name and a reason. The model field is a list of the eligible names only, so the router model cannot name anything else. The router model runs at temperature 0 with at most 256 output tokens. It is asked once per request, and not at all when only one model is eligible or on a retry. A timeout (20 s), an answer that cannot be read or a refused endpoint returns nothing, and the pipeline falls back to Router v2 and then to the rules.

**N. OCR with Tesseract.** The image is turned grey, its contrast is stretched and it is enlarged up to 4 times to about 2,000 pixels. Tesseract reads it in two modes (page and sparse text) and the reading with more real words is kept. An image with fewer than 3 readable words is refused. Passages read by OCR are marked so the answering model reads through recognition errors.

**[Insert diagram]** Figure 21: Router v2 model, question difficulty × model ability (Record §22.4)

### 5.5 Interface Design

#### 5.5.1 User Interface Design

**Screen inventory**

| Screen | Elements |
|---|---|
| Sign in | Email, password and Continue. Create account when it is switched on. |
| Chat | Sidebar with New chat, Recents (rename and delete) and the account menu. A greeting. The message box with "+", the options (Local only, Confidential, Consent, Keep history), the model picker and Send or Stop. Answers in Markdown with copy, rate (four scales) and details (decision, exclusions, score table, usage, sources and timing). Refusals in their own style with the reason. |
| Settings, General | Theme: Light, Dark or System |
| Settings, Files | Uploaded documents, their labels and delete |
| Settings, API | SmartRoute keys (create and revoke) and a quickstart |
| Settings, Analytics | Period, summary cards, a chart of cost against the strong only estimate and a table per model |
| Settings, Users (admin) | Users, roles, active flag and the confidential permission (superadmin) |
| Settings, Audit (admin) | A filterable audit table |
| Settings, Policy (superadmin) | Privacy, routing policy (7 choices), quality floor, UCB bonus, reward, budgets, retention and learner versions |
| Settings, Models (superadmin) | Three tier cards with provider, model, endpoint, context, prices and key. Card status, Calibrate and Stop. |

**Navigation flow.** Sign in leads to a new chat. A chat opens at `/chat?c=<id>` from Recents or after the first message. The account menu opens Settings over the current page, and each tab has its own address (`?settings=<tab>`). Users see General, Files, API and Analytics. Admins also see Users and Audit. The superadmin also sees Policy and Models. Closing Settings returns to the same chat. Sign out returns to Sign in.

**[Insert screen flow diagram]** Figure 22: Navigation flow between screens

**[Insert wireframes]** Figure 23: Wireframes of main screens. Take screenshots from the running app, or from the offline jury demo `FYP Prototypes/SmartRoute_Jury_Demo.html` (open `#<chapter>/<step>` and add `?theme=dark` for the dark theme).

#### 5.5.2 API / Service Interface Design

Errors use the codes in Section 4. The `/v1` endpoints return errors in the OpenAI error format.

| Method | Endpoint / function | Request | Response | Auth |
|---|---|---|---|---|
| GET | `/health` | None | Liveness status | Public |
| POST | `/api/auth/login` | email, password | access_token, token_type, user | Public |
| POST | `/api/auth/register` | email, name, password (8 or more characters) | access_token, token_type, user | Public, only when switched on |
| GET | `/api/auth/me` | None | The user's profile | User |
| GET | `/api/auth/permissions` | None | What the user may do | User |
| GET | `/api/users` | None | List of users | Admin |
| POST | `/api/users` | email, name, password, role | The new user (201) | Admin |
| PATCH | `/api/users/{id}` | name, password, is_active, monthly_budget_usd, role, allow_confidential_cloud, inherit_confidential_default | The updated user | Admin. Superadmin for role and permission. |
| GET | `/api/chat/sessions` | None | List of chats | User |
| POST | `/api/chat/sessions` | title, privacy_mode, document_ids, persist | The new chat (201) | User |
| PATCH | `/api/chat/sessions/{id}` | title, privacy_mode, document_ids, persist | The updated chat | User (owner) |
| DELETE | `/api/chat/sessions/{id}` | None | 204 | User (owner) |
| GET | `/api/chat/sessions/{id}/messages` | None | List of messages with meta | User (owner) |
| POST | `/api/chat/sessions/{id}/messages` | content, consent, confidential, model | SSE stream of the answer and route details | User (owner) |
| POST | `/api/feedback` | event_id, correctness, relevance, completeness, usefulness (1 to 5), comment | Stored rating | User |
| GET | `/api/documents` | None | List of documents | User |
| POST | `/api/documents` | file, label (public or confidential), persist as a form | The document (201) | User |
| DELETE | `/api/documents/{id}` | None | 204 | User (owner) |
| GET | `/api/vendors` | None | Supported providers | User |
| GET | `/api/models` | None | Tier models without keys | User |
| PATCH | `/api/models/{id}` | display_name, base_url, context_window, max_output_tokens, prices, params, enabled | The updated model. 409 for a second model in a tier. | Superadmin |
| POST | `/api/models/{id}/reset-health` | None | The model with health cleared | Superadmin |
| GET | `/api/tiers` | None | Each tier: configured, model, key hint, card status, calibrating | Superadmin |
| PUT | `/api/tiers/{tier}` | vendor, model_id, display_name, base_url, api_version, api_key, context_window, max_output_tokens, prices | The updated tier | Superadmin |
| POST | `/api/tiers/{tier}/calibrate` | None | The tier with calibrating set (202). 409 if running, 422 if not possible. | Superadmin |
| DELETE | `/api/tiers/{tier}/calibrate` | None | The tier, after calibration ends at the current question (202). 409 if none is running. | Superadmin |
| GET | `/api/credentials` | None | Key hints only | Superadmin |
| DELETE | `/api/credentials/{id}` | None | 204 | Superadmin |
| GET | `/api/keys` | None | The user's SmartRoute keys | User |
| POST | `/api/keys` | name, default_privacy_mode | The key, shown once (201) | User |
| DELETE | `/api/keys/{id}` | None | 204 | User (owner) |
| GET | `/api/policy` | None | The policy | Admin |
| PUT | `/api/policy` | The whole policy | The saved policy | Superadmin |
| GET | `/api/policy/history` | limit | Change history | Admin |
| GET | `/api/policy/learner` | None | Learner versions | Admin |
| POST | `/api/policy/learner/rollback` | The version to restore | Result | Superadmin |
| POST | `/api/policy/learner/warm-start` | None | Result | Superadmin |
| POST | `/api/policy/learner/apply` | None | Result | Superadmin |
| GET | `/api/audit/confidential` | days, decision, user_email, left_boundary, limit | Audit rows | Admin |
| GET | `/api/analytics/summary` | days, scope (mine or all) | Summary figures | User for own data. Admin for all. |
| GET | `/api/analytics/events` | limit, scope (mine or all) | Recent events | User for own data. Admin for all. |
| GET | `/v1/models` | None | `smartroute/auto` and the tiers | API key |
| POST | `/v1/chat/completions` | model, messages, stream, max_tokens, temperature, smartroute (privacy_mode, consent, confidential, task, cache) | A chat completion with usage and SmartRoute metadata, streamed or not. 403 `privacy_policy_block` when no model is eligible. | API key |
| POST | `/v1/feedback` | event_id and the four scores | Stored rating. 404 for an unknown event. | API key |

### 5.6 Security Design

* **Authentication.** Passwords are stored as scrypt hashes. Web sessions use an HS256 JWT that lasts 8 hours. API keys are stored as SHA-256 hashes and shown once. Each user may make 120 requests per minute.
* **Authorisation.** Roles are checked on the server (`require_admin`, `require_superadmin`). Only owners reach their chats and documents. Admins see metadata and not content.
* **Secrets.** Provider keys are encrypted with Fernet (`SMARTROUTE_ENCRYPTION_KEY`). Responses and the history log show key hints only. There is one key per tier and only the superadmin sets it. `.env` files never go into git.
* **Privacy.** Detection is separate from enforcement. Eligibility runs before routing. A final check runs on the outgoing payload. Errors fail closed. A confidential chat stays confidential. Only the local model writes summaries. The audit holds no raw text and shows masked previews. Retention deletes old data. The LLM router's model reads the request, so its endpoint must be local, and production refuses to start otherwise.
* **OCR.** The backend refuses OCR endpoints that are not local. The mock OCR is refused in production. Images are encoded again before OCR, which strips EXIF and GPS data. Tesseract runs as a local program, so nothing leaves the machine.
* **Untrusted code (evaluation).** The sandbox runs only on Kaggle with the flag `SMARTROUTE_ALLOW_CODE_EXEC=1`. It is a separate process with CPU, memory and file limits, an empty environment with no tokens and no input stream. It uses a pass marker and a self check. It never runs in the gateway, and code questions never enter the calibration bank.
* **Transport.** HTTPS once deployed. OCR and the local model stay on the private network.
* **Limits of the threat model.** The host is trusted. There is no general defence against prompt injection.

## 6. Requirements-to-Design Traceability

Every requirement maps to a design element. No gaps remain.

| SRS requirement | Use case | Design element (class/component) | Diagram / section | Test case |
|---|---|---|---|---|
| FR-001 to FR-005, NFR-007 to NFR-009 | UC-USER-01, UC-ADM-01, UC-SUP-01 | auth API, `security.py`, `deps.py`, PolicyChange | §5.5.2, §5.6 | TC-001 to TC-005, TC-107 to TC-109 |
| FR-006 to FR-009, FR-056 | UC-USER-02, UC-USER-05 | chat API, Pipeline, ContextWindow, Summarizer, route details | Figure 8, §5.4 I | TC-006 to TC-009, TC-056 |
| FR-010 to FR-013, FR-022 to FR-029 | UC-USER-04, UC-SYS-01, UC-ADM-02 | PrivacyScanner, PayloadGate, eligibility, final gate, ConfidentialEvent | Figure 19, §5.4 A, B, §5.6 | TC-010 to TC-013, TC-022 to TC-029 |
| FR-014 to FR-016 | UC-USER-02, UC-USER-06 | Pipeline, `reward.py` | Figure 12, §5.4 C | TC-014 to TC-016 |
| FR-017 to FR-021 | UC-USER-03 | `documents.py`, OcrClient, documents API | Figure 10, §5.4 J, §5.6 | TC-017 to TC-021 |
| FR-030 to FR-034 | UC-SUP-02, UC-SUP-03, UC-SYS-01 | `policies.py`, `arms.py`, `state.py` | Figure 17, §5.4 D | TC-030 to TC-034 |
| FR-035 to FR-037 | UC-DEV-01, UC-DEV-02, UC-USER-07 | openai_compat API, ApiKey | Figure 9, §5.5.2 | TC-035 to TC-037 |
| FR-038, FR-039, FR-045, FR-046 | UC-SUP-04 | `tiers.py`, registry API, ProviderCredential | §5.1.2, §5.5.2 | TC-038, TC-039, TC-045, TC-046 |
| FR-040 to FR-042 | UC-SUP-02, UC-USER-08, UC-USER-02 | policy API, analytics API, `retention.py` | §4, §5.5 | TC-040 to TC-042 |
| FR-043, FR-044, FR-054, FR-055 | UC-RES-01 | `evaluation/`, `scripts/`, `code_grading.py`, `snapshot_results.py` | Figure 20, §5.4 K, L, §7 | TC-043, TC-044, TC-054, TC-055 |
| FR-047 to FR-053 | UC-SUP-02, UC-SUP-05, UC-SYS-01, UC-USER-06 | `irt.py`, `router_v2.py`, `calibration.py`, CalibratedPolicy, ModelCardRow, EventQueryFeatures, `activate_router_v2.py` | Figures 11, 14, 21, §5.1.2, §5.4 E to H | TC-047 to TC-053 |
| FR-057, NFR-024 | UC-SYS-01 | `llm_router.py` (LlmRoutingPolicy, LlmRouter), startup check in `config.py` | §5.4 M, §5.6 | TC-057, TC-124 |
| NFR-001, NFR-023 | UC-SYS-01 | Closed form models, cache, regex first | §2.2, §5.4 | TC-101, TC-123 |
| NFR-002, NFR-015 to NFR-017 | UC-USER-02, UC-USER-05 | Web frontend | §5.5.1 | TC-102, TC-115 to TC-117 |
| NFR-003 to NFR-006, NFR-010 to NFR-014 | UC-SYS-01, UC-ADM-02, UC-SUP-03 | Rate limiter, PayloadGate, budgets, ConfidentialEvent, OCR guard, retry logic, learner versions | §4, §5.4, §5.6 | TC-103 to TC-106, TC-110 to TC-114 |
| NFR-018 to NFR-021 | UC-SUP-04, UC-RES-01 | Test suite, provider adapters, `docker-compose.yml`, results folders and fingerprints | §3.3, §4, §7 | TC-118 to TC-121 |
| NFR-022 | UC-RES-01 | `code_grading.py` sandbox | §5.6 | TC-122 |

## 7. Test Considerations

**Design for testability**

* One pipeline serves the chat, the API and the benchmark, so one set of tests covers all three.
* Providers, OCR and detectors sit behind interfaces with mock versions.
* Tests use SQLite in memory. Settings are injected and random generators are seeded.
* The test setup forces SQLite, switches OCR off and turns the ML detectors and embeddings off.

**Intended test approach**

| Level | Approach | Tools / data | Status |
|---|---|---|---|
| Unit | Detectors and masking, permission order, eligibility, features, ridge, policies, the LLM router, reward, context window, OCR backends, IRT model, cards, calibration, scorers and the sandbox | pytest, synthetic data, mocks | 258 tests pass: test_hard_set 37, test_privacy 34, test_ocr 22, test_pipeline 20, test_calibration 20, test_irt 16, test_api 15, test_routing 14, test_context 13, test_llm_router 11, test_router_v2 10, test_router_v2_training 9, test_evaluation 9, test_router_v2_eval 8, test_tiers 7, test_judge 7, test_latency_sim 3, test_answer_limit 3 |
| Integration | API endpoints with roles, chat streaming, documents, `/v1` with keys, learner batches and rollback, tier changes, Router v2 in the gateway, and the collection script end to end on every hard kind | TestClient, SQLite, subprocess | Implemented |
| Privacy suite | 200 cases | `run_privacy_suite.py` | Run on the laptop (regex) and the server (all detectors): 0 of 150 unauthorised |
| Simulation | Kaggle notebook stages against a fake Kaggle: fresh run, missing judge, no judge, restore with a new workload | Harness | All scenarios pass |
| Real data checks | Builders on the real datasets. Reference answers score 1 and reference code passes. | Dry run | Passed. The data was deleted afterwards. |
| System | The full stack on the GPU server with real models | SETUP.md checklist | Partly done (server without Docker). FYP-II. |
| Performance | Routing overhead, page load and rate limit | Events, browser timing, a load script | FYP-II |
| Evaluation | E1 to E3 on held out test splits with a clustered bootstrap | `evaluate_router_v2.py` | Done for v2.0 and v2.1. E4 and E5 in FYP-II. |
| Acceptance | The SRS §8 scenarios and a usability test with 5 students | Demo script, questionnaire | FYP-II |

Non-functional requirements are verified by the measure in SRS §5 for each one: overhead from `routing_overhead_ms`, safety from the privacy suite, security by inspection and role tests, and reproducibility by running the evaluation again.

## References

[1] IEEE Std 1016-2009, IEEE Standard for Information Technology - Systems Design - Software Design Descriptions, 2009.

[2] SmartRoute team, "Software Requirements Specification: SmartRoute," v1.1, FAST School of Computing, NUCES Karachi, Dec. 2026.

[3] A. Malik, M. Maarij, and S. T. Ahmed, "SmartRoute: Privacy constrained contextual bandit routing for hybrid local and cloud LLMs," FYP proposal, FAST School of Computing, NUCES Karachi, Sep. 2026.

[4] F. M. Lord, *Applications of Item Response Theory to Practical Testing Problems*. Hillsdale, NJ, USA: Lawrence Erlbaum, 1980.

[5] W. Song et al., "IRT-Router: Effective and interpretable multi-LLM routing via item response theory," in Proc. ACL, 2025. [Fill in: check the author list and arXiv number before submission]

## Appendices

**Appendix A: Default policy parameters**

| Parameter | Default | Meaning |
|---|---|---|
| cloud_enabled | true | Master switch. Off overrides every consent. |
| allow_confidential_cloud_default | false | Organisation default |
| require_consent_for_confidential | true | Permitted users consent for each message |
| routing_policy | **calibrated** | rules, frozen, bandit, linucb, calibrated, calibrated_ucb or llm |
| reward_mode and weights | split, with 0.5, 0.3 and 0.2 | Learn quality. Weights for Q, c and l. |
| c_ref_usd and l_ref_s | 0.002 and 10 in code. **0.0075 and 10 after calibration.** | Reference cost and latency |
| eps_start to eps_end, decay | 0.10 to 0.02 over 1,000 | Epsilon greedy schedule |
| update_batch_size, ridge_lambda | 50 and 1.0 | Learning batch and ridge penalty |
| linucb_alpha, linucb_gamma | 0.5 and 0.995 | Exploration bonus and discount |
| quality_floor | 0.5 | Router v2 floor |
| v2_ucb_alpha | 1.0 | Calibrated UCB bonus (sd) |
| max_retries | 1 | Retries with another eligible model |
| output_caps | explain 400, doc_qa 500, summary 800, chat 1,024 | Reserved output tokens |
| history_budget_tokens, retrieval_top_k | 2,000 and 5 | Context and passages |
| cache_enabled, cache_ttl_s | true and 3,600 | Exact cache, never for confidential requests |
| global_monthly_budget_usd | 100 | Platform cap |
| session_expiry_minutes, metadata and audit retention | 60, then 30 and 365 days | Retention |
| audit_preview_chars | 160 | Length of the masked preview |
| Calibration | At least 20 and at most 60 questions, batches of 10, a budget cap. Starts only on request and can be stopped. | Router v2 |
| SMARTROUTE_ROUTER_LLM_MODEL (setting) | qwen3:1.7b, timeout 20 s | The LLM router's model |

**Appendix B: Open design issues**

* Detector over blocking: regex only for structured identifiers and ML for names and addresses.
* Real cloud tiers: collect again, retrain or calibrate, and recalibrate C_ref.
* Estimated output length: use each model's average instead of half the cap.
* Calibration for unusual models: mix in random questions, or use at least 60.
* A shared store (such as Redis) for the limiter and the cache with several workers. Alembic migrations.
* Supervisor approval of OCR. Linux for Docker, PostgreSQL and OCR.

---

# Part C. FYP-I Final Report

## Front matter

**Title page**

* SMARTROUTE: PRIVACY-CONSTRAINED CONTEXTUAL-BANDIT ROUTING FOR HYBRID LOCAL AND CLOUD LLMS
* FYP-I FINAL REPORT
* Project Supervisor: Dr. Farrukh Salim Sheikh
* Project Co-Supervisor: N/A
* Project Team: Aman Malik 23K-0871, Muhammad Maarij 23K-0527, Syed Tuaha Ahmed 23K-0713
* Submitted in partial fulfillment of the requirements for the degree of Bachelor of Science in Computer Science.
* FAST School of Computing, National University of Computer and Emerging Sciences, Karachi Campus
* December 2026

**Approval Page**

The undersigned certify that the Final Year Project (FYP-I) titled "SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs", carried out by the students listed below, has been examined and found satisfactory for FYP-I.

| Field | Value |
|---|---|
| Project Title | SmartRoute: Privacy-Constrained Contextual-Bandit Routing for Hybrid Local and Cloud LLMs |
| Project Supervisor | Dr. Farrukh Salim Sheikh |
| Project Co-Supervisor | N/A |
| Project Team | Aman Malik 23K-0871, Muhammad Maarij 23K-0527, Syed Tuaha Ahmed 23K-0713 |
| Submission Date | [Fill in: DD Month YYYY] |

Signature lines: Supervisor (Name, Signature, Date) and Co-Supervisor (Name, Signature, Date).

**Declaration**

We declare that this report is our own original work, prepared under the guidance of our supervisor. All sources, ideas, figures and code taken from other works have been properly cited and acknowledged. This work has not been submitted previously, in whole or in part, for any other degree, course or publication.

| Student Name | Signature | Date |
|---|---|---|
| Aman Malik 23K-0871 | | |
| Muhammad Maarij 23K-0527 | | |
| Syed Tuaha Ahmed 23K-0713 | | |

**Acknowledgements**

We thank our supervisor, Dr. Farrukh Salim Sheikh, for his guidance on the research questions, the evaluation design and the privacy requirements. We thank the FAST School of Computing, Karachi, for access to its GPU server. We thank Kaggle for the free GPU hours we used for training. We also thank our classmates who tested the interface and agreed to take part in the blinded rating study.

**Abstract**

Universities now use large language models for explanations, documents, mathematics and code. The usual choice is all or nothing. A strong cloud model answers well but costs the most and sends private content to an outside company. A local model keeps data in house but is weaker on some tasks. This project builds SmartRoute, a self hosted gateway that decides for each request whether a local model, a low cost cloud model or a strong cloud model should answer. Privacy is a hard rule. Confidential content leaves the server only when the superadmin allowed that user and the user consents for that message. Every such request is audited without storing its text, and a request with no permitted model is refused. Among the permitted models a learned router balances quality against cost and speed. We built two routers. The first learns from rewards as a contextual bandit. The second separates a question's difficulty from a model's ability, so a new model needs a few dozen calibration questions instead of retraining. A third option lets a small local model make the choice. Trained on 5,792 graded answers from four models over eleven datasets, the second router reached the highest answer quality of all routers on 291 held out requests and beat the first router significantly. A 200 case privacy suite recorded zero unauthorised cloud dispatches. Cloud prices are simulated for now. The second phase of the project will add real cloud models, human ratings and further experiments.

**Keywords:** model routing, contextual bandits, item response theory, privacy, hybrid inference, large language models

**List of Figures** and **List of Tables:** generate them in Word (References tab, Insert Table of Figures, with the caption labels "Figure" and "Table").

**List of Abbreviations:** use the table in Part 0.

## 1. Introduction

Large language models (LLMs) are now part of everyday academic work. This chapter explains why the choice of model for each request matters for cost and privacy. It then states the problem and sets out the objectives and the scope.

### 1.1 Background and Motivation

Cloud providers price LLMs per token, and the gap between a small and a large model is wide. A low cost model can cost a few cents per million input tokens while a strong model costs dollars, and output costs several times more than input. Sending every request to the strongest model wastes money on easy questions and is slower. Model routing chooses for each request the cheapest model that can still answer it well. Published routers report large savings. FrugalGPT matched a strong model's performance at a fraction of its cost [1]. RouteLLM cut cost by up to 85% while keeping 95% of GPT-4's score on MT-Bench [2]. Hybrid LLM made up to 40% fewer calls to the large model without losing quality [3].

In a university cost is only one concern. Students and researchers paste identity numbers, phone numbers, drafts and personal records into chat tools. A model on the institution's own GPU keeps that content in house [4], but small local models are weaker on some questions. Surveys note that most routers ignore how sensitive a prompt is [5], [6], [7]. A second practical problem appeared during the project. A learned router is tied to the models it was trained on, so replacing a tier's model normally means collecting data and retraining. An institution therefore needs a gateway that:

* uses cloud models where they help;
* keeps confidential content local unless an accountable person allows otherwise;
* records who sent what and where;
* adapts when its models change.

### 1.2 Problem Statement

For each request the system must choose an available model that gives the most useful answer, given the request's context, privacy label and budget. It must not break the privacy policy or exceed a model's capacity. It must choose before the answer's quality is known, with feedback that is late and incomplete, and with models that the organisation may replace at any time. Today the following problems remain for students, researchers and the institution:

* **Cost.** Sending every request to the strongest model wastes money.
* **Privacy.** Confidential content reaches cloud providers with no control or record by the organisation.
* **No adaptation.** Fixed rules do not follow change, and a learned router must be retrained when a model changes.
* **Opacity.** Users cannot see which model answered, why it was chosen or what it cost.
* **Integration.** Developers have no single interface with the same controls.

### 1.3 Objectives

* **O1 (RQ1).** Cost at least 20% lower than always using the strong model, with the lower 95% bound of the paired quality difference above −0.05.
* **O2 (RQ2).** Show whether online learning beats rules and a frozen router when the workload drifts.
* **O3 (RQ3).** Zero unauthorised cloud dispatches in a 200 case suite, with detector precision and recall reported separately.
* **O4.** Audit every confidential request without its text. Show the model, reason, cost and latency for every answer.
* **O5.** Median routing overhead below 500 ms. The same controls through an OpenAI compatible API.
* **O6.** Replace a tier's model without retraining the router. This objective was added during FYP-I.

### 1.4 Scope

**In scope:** English prompts. Documents (PDF and text up to 10 MB and 100 pages) and photos or scans through local OCR. Document questions, summaries, explanations, general chat, maths, reasoning and code. One local model and two cloud tiers from Anthropic, Google Gemini, Azure OpenAI or OpenAI compatible providers. Three roles in one organisation. A chat interface and a developer interface on one GPU server. An evaluation over eleven public datasets and a 200 case privacy suite within a USD 100 budget.

**Out of scope:** Training or fine tuning foundation models, because that needs far more compute. Audio, video and image generation, because the project is about text. PII detection in other languages, which is future work. General defence against prompt injection, which is a separate research problem. Serving at production scale or for many organisations, because the project targets one lab server. OCR was excluded in the proposal and added in FYP-I (Appendix B).

### 1.5 Report Organization

Chapter 2 reviews related work and finds the gap that this project fills. Chapter 3 presents the solution, the method, the tools and the feasibility study. Chapter 4 summarises the requirements, which are given in full in the SRS [8]. Chapter 5 summarises the design, which is given in full in the SDS [9]. Chapter 6 reports the work completed, the experimental results and the test plan. Chapter 7 gives the project plan, the roles and the risks. Chapter 8 concludes and outlines future work.

## 2. Related Work

We searched Google Scholar, arXiv, the ACL Anthology, OpenReview and the ACM Digital Library. The keywords were "LLM routing", "model cascade", "cost-aware LLM", "contextual bandit routing", "item response theory LLM", "privacy-preserving LLM inference", "PII detection" and "hybrid local cloud LLM". The period was 2010 to 2026 for bandits and 2023 to 2026 for LLM routing. The FYP Committee requires at least [Fill in: minimum number] papers. We screened more than thirty sources and discuss the ones that shaped the design by theme.

### 2.1 Review of Literature

**Cascades and cost aware routing.** FrugalGPT introduced learned cascades that try cheap models first [1]. AutoMix lets a small model check its own answer and escalates only when needed, with over 50% lower compute cost [10]. Cascades decide using a real answer, but hard questions pay twice. Predictive routers decide once before any answer. Hybrid LLM trains a difficulty classifier between two models [3], and RouteLLM learns from preference data to choose between a strong and a weak model [2]. Both are built for two models and ignore privacy.

**Learned routers for many models.** CARROT predicts each model's accuracy and cost and is statistically optimal [11]. MixLLM predicts quality and cost with light models and keeps training online [12]. RouterDC uses contrastive learning [13]. GraphRouter models tasks, queries and models as a graph [14]. Arch-Router maps conversations to routes with a small model [15]. NVIDIA's complexity classifier gives task and difficulty labels [16]. These methods need a lot of training data. With few models and a few hundred labelled requests, simple predictors for each model are competitive [17].

**Item response theory for routing.** IRT models come from psychometrics. They separate an item's difficulty from a respondent's ability [18]. IRT-Router applies this to LLMs. It learns query difficulty and model ability and adds new models without retraining [19]. EmbedLLM learns compact model representations from correctness data over 112 models [20]. SmartRoute's Router v2 follows this line with Bayesian model cards and calibration that picks the most informative questions [21].

**Bandit and online routing.** Contextual bandits learn only from the chosen action [22]. LinUCB adds an uncertainty bonus to ridge regression [23] with regret guarantees [24], and logged propensities allow off policy evaluation [25]. PILOT warm starts LinUCB and treats the budget as a knapsack [26]. ParetoBandit adds a cost penalty, a pacer and forgetting [27]. OrcaRouter fits one ridge model per model offline and updates it online [28]. SmartRoute's Router v1 follows this recipe.

**Benchmarks and infrastructure.** RouterBench and RouterArena compare routers [29], [17]. LLMRouter implements more than 16 routers behind one interface and finds that "no router dominates every deployment" [30]. OpenRouter's automatic router shows routing in production [31]. None of them treat privacy as a constraint.

**Privacy aware routing and detection.** PRISM profiles how sensitive each entity is on the device and chooses between the cloud, the edge and a perturbed mode [32]. A dual vault guard separates secrets before compressing prompts [7]. A policy driven router for clinical text decides locally whether to send, mask or keep text [33]. Conifer runs models locally and routes the rest [34]. Detection tools include Presidio [35] and GLiNER [36], [37].

### 2.2 Comparison of Existing Systems

Table 1: Comparison of existing systems/approaches

| System / Approach Paper | Strengths | Limitations | Relevance to our project |
|---|---|---|---|
| FrugalGPT [1], a learned cascade | Large savings. Uses real answers. | Hard queries pay twice. No privacy. | The idea of a cost baseline |
| RouteLLM [2], a router trained on preference data | Strong results. An OpenAI compatible server. | Two models only. Frozen after training. | The shape of the developer API |
| CARROT [11] and MixLLM [12], quality and cost predictors per model | Many models. Cost from prices. | Need data with every model's answer. | Router v1 and the split reward |
| IRT-Router [19], query difficulty × model ability | Easy to interpret. New models without retraining. | No privacy and no organisational policy. | Router v2 |
| PILOT [26] and ParetoBandit [27], LinUCB with priors, budgets and forgetting | Adapts online within budgets | No privacy | LinUCB with γ and the pacer |
| OrcaRouter [28], ridge per model then an online bandit | Simple and built for production | No privacy | Warm start |
| LLMRouter [30], a library of more than 16 routers | Broad baselines | No privacy or audit | Future baselines |
| PRISM [32], sensitivity profiling on the device | Privacy at the level of entities | Not an organisational policy | Privacy as a routing input |
| Clinical privacy router [33], a local send, mask or keep policy | Driven by policy | Built for one domain. No learning router. | Policy before routing |
| Our proposed system: SmartRoute, a strict privacy gate and eligibility, then rules, Router v1, bandits or Router v2 | Privacy is never traded. Audit. RBAC. One pipeline. Calibration of new models. | Cloud tiers are simulated so far | Not applicable |

### 2.3 Research Gap

Existing routers balance cost and quality. The few privacy aware routers decide per prompt, without an organisational policy, an audit trail or a learning router behind them. No system we reviewed combines all four of these:

1. Privacy as a strict filter that fails closed and runs before any routing policy, so exploration can never choose a forbidden model.
2. Organisational control over who may send confidential content where, with consent for each message and an audit log.
3. A learning router compared fairly with rules and a frozen router on the same requests.
4. Routing that survives model replacement through calibration instead of retraining.

SmartRoute fills this gap and evaluates it honestly. It uses paired comparisons with clustered confidence intervals, held out test splits, logged propensities and a privacy suite reported apart from detector accuracy.

## 3. Proposed Solution and Methodology

### 3.1 Solution Overview

SmartRoute is a gateway on the institution's GPU server. Users reach it through a web chat and developers through an OpenAI compatible interface. Every request follows the same pipeline:

1. Context and document evidence.
2. The privacy gate, which detects, decides and audits.
3. An eligibility filter for privacy, key, health, context window and budget.
4. A routing policy.
5. A final check of the exact outgoing payload.
6. The local tier or a permitted cloud tier.

Ratings flow back into learning. If no tier is permitted the request is refused with a reason. The superadmin sets the model and key of each tier, and Router v2 lets a new model be calibrated with a few questions. The superadmin can also select the LLM router, in which a small local model reads the request with Router v2's estimates and names one model.

**[Insert block diagram]** Figure 1: High level overview of the proposed solution (Record §22.2)

### 3.2 Methodology and Development Process

**Process.** We work iteratively in a Scrum like way, with two week iterations, a shared backlog and reviews with the supervisor. We chose it because the research results kept changing the design, as when Router v2 was added. Changes are merged only after the automated tests pass (258 now), and the privacy suite runs after every detector change. Development happens on a laptop with mock models. Real runs happen on the lab GPU server and on Kaggle.

**Data, model and evaluation method (as carried out):**

1. **Baseline (server).** 588 QASPER requests over 120 papers, split 60/20/20 by paper. Three local models stood in for the tiers with simulated cloud prices and latency. A pilot of 20 requests set C_ref = $0.0075 and L_ref = 10 s. A correctness judge (gemma4:26b with a checklist rubric) graded the answers. Router v1 was trained on the train split and evaluated on the test split.
2. **Router v2.0 (Kaggle).** 848 questions: QASPER plus 260 general items from MMLU, ARC, GSM8K and Dolly. Four models answered them (gpt-oss:20b, qwen3.5:9b, phi4:14b and llama3.2:3b). Two judges graded the free form answers (gemma4:26b on all and mistral-small:24b on 30%), and the rest were scored automatically. Router v2 was trained with settings chosen on the validation split.
3. **Router v2.1 (Kaggle).** 600 hard items graded without judges: QuALITY and FinQA documents through the document path, MATH-500, MMLU-Pro, and HumanEval and MBPP graded by unit tests in a sandbox. The router was retrained on everything.
4. **Evaluation.** Full information replay on the held out test split. E1 compares routers with single models, the oracle, rules and Router v1 (server weights and retrained), overall and by question type. E2 swaps a model never seen before into each tier and compares inherited weights, a cold start, calibration with 20, 40 and 60 questions, a full refit and a full retrain. E3 draws the calibration curve. The statistics are paired differences with bootstrap intervals clustered by paper [38]. The evaluation code was committed before the data existed. The LLM router is not part of the offline evaluation.
5. **Privacy.** A suite of 200 cases (150 that must be blocked and 50 harmless look alikes), run with regex only on the laptop and with all detectors on the server.

### 3.3 Tools and Technologies

Table 2: Technology stack

| Layer / Purpose | Tool / Technology | Justification |
|---|---|---|
| Front end | Next.js 15, React 19, TypeScript, Tailwind CSS, Recharts, react-markdown | A fast and typed interface with themes, charts and Markdown answers |
| Back end | Python, FastAPI, Uvicorn, Pydantic 2, SQLAlchemy 2 | Streaming, validation and the ML ecosystem |
| Database | PostgreSQL 16, with SQLite for tests and on the current server | Relational storage with JSON columns |
| Local inference and OCR | Ollama, vLLM with baidu/Unlimited-OCR, and Tesseract on the CPU | Local models on the GPU [4], [39], [40] |
| Privacy | Regex with checksums, Presidio and GLiNER-PII | Exact identifiers plus learned detection of names [35], [36] |
| Learning and features | NumPy (ridge, LinUCB, IRT, Adam, Laplace) and MiniLM embeddings with PCA | Closed form, fast and easy to inspect [41] |
| Evaluation | Hugging Face datasets, scikit-learn and pandas. Judges through Ollama. Our own code sandbox. | Workloads, grading and statistics |
| Cloud providers | Anthropic, Google Gemini, Azure OpenAI and OpenAI compatible services | The cheap and strong tiers. Gemini Flash-Lite and Flash on the free tier in the demo. |
| Training platform | Kaggle notebooks with 2 T4 GPUs | Free GPU for collection, judging and training |
| Deployment and testing | Docker Compose and the NVIDIA Container Toolkit, pytest, GitHub | Deployment with one command, 258 tests and version control |

### 3.4 Feasibility Study

| Aspect | Assessment |
|---|---|
| Technical feasibility | Feasible and shown. The full system is built and tested. Real models ran on the lab GPU (RTX 4000 Ada, 20 GB) and on Kaggle (2 T4 GPUs). Router v2 was trained and evaluated. The remaining risks are Linux for Docker, PostgreSQL and OCR, and real cloud keys. |
| Operational feasibility | Feasible. The chat layout is familiar and the privacy options sit in the message box. Every answer shows its model and the reason. Administrators manage users, policy and tiers in Settings, and a new model is calibrated with one button. Developers change only the base URL and the key. A usability test with five students is planned (NFR-016). |
| Economic feasibility | Feasible. The software is open source and the GPU belongs to the department. Training used free Kaggle GPU hours, about 20 session hours across four runs. Cloud spending is capped at USD 100 and enforced in software. USD 0 has been spent so far, since all tiers ran locally. |

## 4. Requirements

The complete requirements are in the SRS [8]: 57 functional and 24 non-functional requirements. The functional requirements fall into eight groups: account and access (FR-001 to FR-005), conversation (FR-006 to FR-009, FR-014 to FR-016 and FR-056), documents (FR-017 to FR-021), privacy and audit (FR-010 to FR-013, FR-022 to FR-029 and FR-042), routing and learning (FR-030 to FR-034, FR-047 to FR-053 and FR-057), the developer API (FR-035 to FR-037), administration and tiers (FR-038 to FR-041, FR-045 and FR-046) and evaluation tooling (FR-043, FR-044, FR-054 and FR-055). The tables below show the key ones.

### 4.1 Functional Requirements (Summary)

| ID | Requirement | Priority |
|---|---|---|
| FR-005 | The system shall let only the superadmin set a user's confidential cloud permission to allow, deny or inherit, and shall record every change with its author. | Must |
| FR-013 | The system shall refuse a request with a stated reason when no model is eligible, and shall never fall back to a cloud model silently. | Must |
| FR-024 | The system shall remove every model that is not permitted from the eligible set before any routing policy runs, for retries and exploration too. | Must |
| FR-025 | The system shall scan the exact outgoing payload again just before any cloud call and stop the call if it is no longer permitted. | Must |
| FR-027 | The system shall write an audit record for every confidential request without the raw text. | Must |
| FR-035 | The system shall provide an OpenAI compatible endpoint `/v1/chat/completions` that routes with the same privacy rules as the chat. | Must |
| FR-045 | When the superadmin changes a tier's model, the system shall edit the tier slot in place so that the tier's trained weights carry over. | Must |
| FR-047 | The system shall predict each tier's answer quality from the request's difficulty and skills and the model's card (Router v2). | Must |
| FR-049 | The system shall calibrate a tier's model with 20 to 60 automatically scored questions chosen for their information, within a budget cap. | Must |
| FR-057 | The system shall offer an LLM router policy in which a small local model names one eligible model, with Router v2 and then the rules as the fallback. | Should |

### 4.2 Non-Functional Requirements (Summary)

| ID | Requirement (measurable) | Category |
|---|---|---|
| NFR-001 | The median warm routing overhead shall be below 500 ms. | Performance |
| NFR-003 | Each user shall be limited to 120 requests per minute. | Performance |
| NFR-023 | Router v2 shall add no model call to the request path. | Performance |
| NFR-024 | The LLM router's model shall run on this server or the private network. | Security |
| NFR-004 | There shall be zero unauthorised cloud dispatches across the 200 case suite (met). | Safety |
| NFR-005 | A detector error shall block cloud dispatch in 100% of tested cases. | Safety |
| NFR-022 | Model written code shall run only in a disposable sandbox. | Safety |
| NFR-008 | Provider keys shall be encrypted at rest and API keys stored as SHA-256 hashes. | Security |
| NFR-010 | The audit log shall never contain raw query text. | Security |
| NFR-013 | A failed call shall be retried at most once and the failing model skipped for 60 s. | Reliability |
| NFR-016 | A new user shall send a first question and read its route details within 2 minutes. | Usability |
| NFR-018 | At least 100 automated tests shall pass before each release (258 pass). | Maintainability |
| NFR-020 | The whole stack shall start on a new Linux GPU server with one Docker Compose command. | Portability |
| NFR-021 | Experiments shall be reproducible (met). | Maintainability |

### 4.3 Use Case Diagram

The diagram shows the actors User, Admin, Superadmin, Developer application and Researcher, with the Local model server and the Cloud LLM provider as secondary actors. It holds the 19 use cases of SRS §4.2 and §4.3, including UC-SUP-05 (Calibrate a tier's model).

**[Insert use case diagram]** Figure 2: Use case diagram of the system

## 5. Design

The detailed design is in the SDS [9]. This chapter summarises it.

### 5.1 System Architecture

The backend is layered and every request goes through one pipeline (SDS §3.2). The layers are presentation (Next.js and `/v1`), API (FastAPI routers), application (pipeline, context and retention), domain (privacy, routing, tiers and documents) and infrastructure (providers, database and security). The target deployment is Docker Compose on one GPU server. Today the backend runs on the Windows lab server without Docker, and training runs on Kaggle (SDS §3.3).

**[Insert architecture diagram]** Figure 3: System architecture (Record §22.1 and §22.9)

### 5.2 Database Design

The database has 17 tables (SDS §5.1): users, policy settings and policy changes, tier slots (model entries), provider credentials, API keys, documents and chunks, chat sessions and messages, routing events, attempts (the cost ledger), feedback, confidential events (the audit), policy states (Router v1), and model cards and event query features (Router v2).

**[Insert ER diagram]** Figure 4: Entity relationship diagram (Record §22.10)

### 5.3 Key Design Diagrams

**[Insert diagram]** Figure 5: Request pipeline, activity diagram (Record §22.2). Every request is assessed, filtered for eligibility, routed and checked once more before dispatch. This order is what makes privacy a strict rule.

**[Insert diagram]** Figure 6: Cloud permission decision (Record §22.3). The checks run in a fixed order: cloud off, local only, nothing sensitive, user not permitted and consent missing. The first check that applies decides.

**[Insert diagram]** Figure 7: Chat request, sequence diagram (Record §22.7). The browser posts a message, the pipeline routes it and the answer streams back as SSE while the event is stored.

**[Insert diagram]** Figure 8: Router v2 model (Record §22.4). A request's features give its difficulty and skills. A model's card gives its ability. Together they predict the chance of a correct answer.

**[Insert diagram]** Figure 9: Calibration, sequence diagram (Record §22.5). The superadmin presses Calibrate. The system asks the most informative bank questions in batches, scores the answers and updates the card.

**[Insert diagram]** Figure 10: Model card, state diagram (Record §22.8). A card moves from uncalibrated or trained to calibrating, then calibrated, then learning as ratings arrive.

**[Insert diagram]** Figure 11: Training pipeline (Record §22.6). The Kaggle stages are data, two collection rounds, judging, code grading, training, evaluation and a snapshot. State is saved after every stage so a run can resume.

### 5.4 User Interface Design

The interface puts the chat first. A collapsible sidebar holds New chat, Recents and the account menu. The message box holds the options and the model picker. Answers appear in Markdown with details and ratings, and everything else is in Settings (SDS §5.5.1). Use screenshots of the chat in light and dark themes, the route details with the score table, Settings then Models with the tier cards and Calibrate, Settings then Policy and the audit log.

**[Insert wireframes]** Figure 12: User interface mockups

## 6. Preliminary Implementation and Test Plan

### 6.1 Work Completed in FYP-I

* **Gateway and pipeline.** One pipeline for the chat, the API and the benchmark, with streaming, retries, a cache, budgets and a cost ledger.
* **Privacy.** Detectors (regex with checksums, Presidio and GLiNER) with filters for false positives. The ordered permission decision, eligibility before routing, the final outgoing check and fail closed behaviour. Confidential chats that stay confidential. An audit without raw text. Retention.
* **Access control.** Three roles. A confidential permission per user. The master switch. Consent per message. API keys with privacy modes.
* **Tiers.** One model per tier, set only by the superadmin. Organisation keys stored encrypted. Weights carried over when a model changes. In the Kaggle demo the cheap and strong tiers can be Gemini Flash-Lite and Gemini Flash on the free tier (not yet run against the real Gemini API).
* **Routing.** Rules. Router v1 (frozen ridge, epsilon greedy and LinUCB with forgetting and a pacer, versioned with rollback and warm start). Router v2 (IRT difficulty × ability, cards by model identity, Bayesian updates, D optimal calibration with the Calibrate and Stop buttons, the quality floor, the out of distribution check, a UCB variant, rating updates and an activation script), which is the default policy. The LLM router, in which a small local model reads a structured prompt and names one eligible model, with Router v2 as the fallback.
* **Context and documents.** Detection of follow up questions, history within a token budget, local rolling summaries, BM25 search that uses the history, PDF and TXT extraction, and OCR with Tesseract on the CPU (run in the Kaggle demo) or Unlimited-OCR through vLLM (not run yet).
* **Interfaces.** A Next.js web app with the chat first (10 pages) and the OpenAI compatible `/v1` API.
* **Evaluation and training.** Workload builders for 11 datasets. Resumable outcome collection. Two judges with a checklist rubric. Code grading in a sandbox. Router v1 and v2 training. Offline evaluation E1 to E3 with a clustered bootstrap. The privacy suite. Results folders with fingerprints. A resumable Kaggle notebook.
* **Quality.** 258 automated tests.

**[Insert screenshots]** Figure 13: The chat with route details, and Settings then Models with the tier cards.

### 6.2 Proof of Concept / Preliminary Results

All cloud prices and latencies below are simulated, because the cheap and strong tiers were local stand in models.

**Router v1 baseline.** On the server, over 116 QASPER test requests, every router saved about 98% of the cost of always using the strong model. The three models were equally correct on QASPER, so no router beat the best single model. Under drift the learner adapted better than the frozen router.

Table 3: Router v1 baseline (server, QASPER test split, 116 requests)

| Policy | Quality | Cost $/req | Saving vs strong | Reward |
|---|---|---|---|---|
| Only qwen3.6:27b (strong) | 0.644 | 0.00988 | 0% | 0.473 |
| Only qwen3.5:9b (cheap) | 0.647 | 0.00025 | 97.5% | 0.784 |
| Only gpt-oss:20b (local) | 0.666 | 0 | 100% | 0.774 |
| Router v1 frozen ridge | 0.653 | 0.00020 | 98.0% | 0.784 |
| LinUCB | 0.641 | 0.00023 | 97.6% | 0.780 |
| Oracle | 0.718 | 0.00025 | 97.4% | 0.814 |

When the cheap model's quality halved halfway through a stream of requests, LinUCB kept a reward of 0.735, epsilon greedy 0.694 and the frozen router 0.625.

**The models specialise on the hard set.** This is why the hard set was added: it gives routing something to choose between.

Table 4: Quality per model on the hard set

| Source | llama3.2:3b | qwen3.5:9b | phi4:14b | gpt-oss:20b |
|---|---|---|---|---|
| FinQA | 0.40 | **0.77** | 0.65 | 0.62 |
| QuALITY | 0.23 | **0.54** | 0.51 | 0.46 |
| MMLU-Pro | 0.32 | 0.60 | **0.71** | 0.66 |
| MATH-500 | 0.53 | 0.81 | 0.87 | **0.93** |
| HumanEval | 0.59 | 0.82 | 0.82 | **0.95** |
| MBPP | 0.57 | 0.68 | 0.74 | **0.88** |

**Router v2.1 with the same models (E1).** Over 291 test requests Router v2.1 had the highest quality of all routers. It beat Router v1's server weights by +0.041 reward [+0.010, +0.077] and +0.036 quality. Its reward was 0.029 below Router v1 retrained on the same data, because qwen hit the 2,048 token limit on 66 of its 600 hard answers.

Table 5: E1 for Router v2.1 (291 test requests)

| Policy | Quality | Cost $/req | Local share | Reward |
|---|---|---|---|---|
| Only local (gpt-oss:20b) | 0.689 | 0 | 100% | 0.741 |
| Only cheap (qwen3.5:9b) | 0.633 | 0.00028 | 0% | 0.672 |
| Only strong (phi4:14b) | 0.687 | 0.00829 | 0% | 0.511 |
| Rules | 0.631 | 0.00122 | 0% | 0.660 |
| Router v1, server weights | 0.671 | 0.00026 | 16% | 0.689 |
| Router v1 form, retrained on this data | 0.705 | 0.00015 | 44% | **0.759** |
| **Router v2.1** | **0.706** | 0.00019 | 37% | 0.729 |
| Oracle (upper bound) | 0.791 | 0.00053 | 24% | 0.828 |

**A new model in a tier (E2).** llama3.2:3b, never seen in training, replaced each tier in turn. After 60 calibration questions quality rose by +0.098 in the local tier and +0.047 in the cheap tier over inherited weights. A full retrain gives +0.107 and +0.072, and Router v1 needs every answer from the new model to retrain. With only 20 to 40 questions the cheap tier swap got worse.

Table 6: E2, quality and reward after a model swap

| Tier | Inherited weights | v2.1, 20 questions | v2.1, 40 questions | v2.1, 60 questions | Router v1 full retrain |
|---|---|---|---|---|---|
| Local (replaces gpt-oss) | 0.561 / 0.685 | 0.584 / 0.682 | 0.605 / 0.688 | **0.659 / 0.686** | 0.668 / 0.687 |
| Cheap (replaces qwen) | 0.609 / 0.743 | 0.525 / 0.691 | 0.506 / 0.689 | **0.656 / 0.734** | 0.681 / 0.756 |

**Privacy suite.** No unauthorised dispatch happened. Regex alone missed every person name, and all detectors together found every one. The full detectors over block 14 of 50 harmless texts, which keeps them local and is the safe direction.

Table 7: Privacy suite (200 cases)

| Measure | Regex only (laptop) | All detectors (server) |
|---|---|---|
| Unauthorised cloud dispatches | 0 of 150 | **0 of 150** |
| Structured identifiers detected | 80 of 80 | 80 of 80 |
| Person names detected | 0 of 10 | **10 of 10** |
| Harmless requests over blocked | 3 of 50 | 14 of 50 |

**[Insert charts]** Figure 14: Quality against cost. Figure 15: Specialisation of the models. Figure 16: Calibration curve (Record §21).

**Honest limits (Record §17).** Cloud prices and latency are simulated. The strong stand in is not the strongest model and is priced above C_ref, so no router uses it. qwen truncates some hard answers. Quality comes from judges rather than humans so far. No protocol document was frozen before the data.

### 6.3 Test Plan

In FYP-II we will run unit, integration, system and user acceptance tests. Unit and integration tests use pytest with mocks and SQLite and must all pass before each merge. System tests run the full stack on the GPU server with real cloud tiers. Acceptance uses the SRS §8 scenarios and a usability test with five students. Success is measured by the thresholds in SRS §5 and the acceptance criteria in SRS §8.

| Test ID | Feature / Requirement | Test approach | Planned phase |
|---|---|---|---|
| TC-001 to TC-005 | Account and access (FR-001 to FR-005) | Unit and integration tests for each role (test_api.py) | FYP-I, passing |
| TC-006 to TC-009, TC-056 | Conversation and route details (FR-006 to FR-009, FR-056) | Integration tests (test_api.py, test_context.py, test_pipeline.py) | FYP-I, passing |
| TC-010 to TC-013, TC-022 to TC-029 | Privacy, eligibility and audit (FR-010 to FR-013, FR-022 to FR-029) | Unit tests and the 200 case privacy suite (test_privacy.py, test_pipeline.py, `run_privacy_suite.py`) | FYP-I, passing. Suite again after every detector change. |
| TC-014 to TC-016 | Model choice, ratings and reward (FR-014 to FR-016) | Unit tests (test_pipeline.py, test_routing.py) | FYP-I, passing |
| TC-017 to TC-021 | Documents and OCR (FR-017 to FR-021) | Unit tests with mock OCR (test_ocr.py, test_pipeline.py). OCR on a real model on Linux. | FYP-I with mocks. FYP-II on the server. |
| TC-030 to TC-034 | Policies, learning and retries (FR-030 to FR-034) | Unit tests (test_routing.py, test_pipeline.py) | FYP-I, passing |
| TC-035 to TC-037 | Router API and keys (FR-035 to FR-037) | Integration tests (test_api.py) | FYP-I, passing |
| TC-038 to TC-041, TC-045, TC-046 | Tiers, keys, policy and analytics (FR-038 to FR-041, FR-045, FR-046) | Integration tests (test_tiers.py, test_api.py) | FYP-I, passing |
| TC-042 | Retention (FR-042) | Integration test (test_api.py) | FYP-I, passing |
| TC-043, TC-044, TC-054, TC-055 | Evaluation tooling (FR-043, FR-044, FR-054, FR-055) | Unit tests (test_evaluation.py, test_judge.py, test_hard_set.py, test_router_v2_training.py, test_router_v2_eval.py) and real runs | FYP-I, run. E4, E5 and ablations in FYP-II. |
| TC-047 to TC-053 | Router v2 and calibration (FR-047 to FR-053) | Unit tests (test_irt.py, test_router_v2.py, test_calibration.py) | FYP-I, passing. Calibration of real cloud tiers in FYP-II. |
| TC-057, TC-124 | LLM router (FR-057, NFR-024) | Unit tests with a mock router model (test_llm_router.py) and a startup test | FYP-I, passing. A real router model in FYP-II. |
| TC-101, TC-102, TC-103, TC-123 | Performance (NFR-001 to NFR-003, NFR-023) | Event timings, browser timing and a load script | FYP-II |
| TC-104 to TC-106, TC-122 | Safety (NFR-004 to NFR-006, NFR-022) | Privacy suite, unit tests and sandbox tests | FYP-I, met |
| TC-107 to TC-112 | Security (NFR-007 to NFR-012) | Inspection, role tests and a startup test. HTTPS on deployment. | FYP-I. HTTPS in FYP-II. |
| TC-113, TC-114 | Reliability (NFR-013, NFR-014) | Pipeline tests and a manual rollback test | FYP-I |
| TC-115 to TC-117 | Usability (NFR-015 to NFR-017) | UI review, a test with 5 students and a contrast checker | FYP-II |
| TC-118 to TC-121 | Maintainability and portability (NFR-018 to NFR-021) | pytest, setting a tier's provider, a fresh install test and running the evaluation again | FYP-I. Fresh install in FYP-II. |

Human ratings of 108 blinded answers by two raters will measure how well the judges agree with people. The sheet is ready and the ratings are pending.

## 7. Project Plan

### 7.1 Work Breakdown and Timeline

| ID | Work package | Owner | Period | Status |
|---|---|---|---|---|
| A1 | Requirements, tier and provider design | Aman Malik | Aug to Sep 2026 | Done |
| A2 | Gateway, adapters, privacy and eligibility enforcement | Aman Malik | Oct to Nov 2026 | Done |
| A3 | Server integration and baseline run | Aman Malik | Nov 2026 to Jan 2027 | Baseline done. Linux and Docker pending. |
| A4 | Performance tuning and deployment | Aman Malik | Feb to May 2027 | Planned |
| M1 | Literature review and reward specification | Muhammad Maarij | Aug to Oct 2026 | Done |
| M2 | Calibration, evaluation protocol, Router v2 design and training | Muhammad Maarij | Oct to Nov 2026 | Done. v2.0 and v2.1 trained and evaluated. |
| M3 | Learning on real cloud outcomes | Muhammad Maarij | Jan to Feb 2027 | Planned |
| M4 | Experiments (E4, E5, ablations) and statistical analysis | Muhammad Maarij | Mar to May 2027 | Planned |
| T1 | User interface and document processing | Syed Tuaha Ahmed | Aug to Oct 2026 | Done |
| T2 | Privacy and context tests, privacy suite | Syed Tuaha Ahmed | Nov to Dec 2026 | Done. Suite run on the server. |
| T3 | Analytics and rating workflow with raters | Syed Tuaha Ahmed | Jan to Mar 2027 | Sheet ready. Ratings pending. |
| T4 | Regression testing, documentation and demo | Syed Tuaha Ahmed | Apr to May 2027 | Planned |

**Milestones:** Router v1 (baseline) 10 Oct. Router v2.0 18 Oct. Router v2.1 1 Nov. LLM router 20 Nov. FYP-I evaluation 7 Dec. Adaptive router on real cloud tiers 28 Feb. Experiments complete 30 Apr. Final defence 31 May.

**[Insert Gantt chart]** Figure 17: Project timeline (Gantt chart), FYP-I from August to December 2026 and FYP-II from January to May 2027

### 7.2 Team Roles and Responsibilities

| Member | Role | Responsibilities |
|---|---|---|
| Aman Malik (23K-0871) | Systems and integration lead | Gateway, provider adapters, tier slots, privacy enforcement in the pipeline, deployment and server setup, performance |
| Muhammad Maarij (23K-0527) | Research and learning lead | Literature, reward and features, routing policies (Router v1 and v2), calibration, training pipelines, evaluation protocol, statistics |
| Syed Tuaha Ahmed (23K-0713) | Interface and quality lead | Web interface, documents and OCR flow, context tests, privacy suite, analytics and ratings, documentation and demo |

### 7.3 Risk Management

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Detectors miss names or addresses | M | H | Run all detectors on the server. Use labels and local only mode. Run the suite after each change. All detectors found 10 of 10 names. |
| Detectors over block harmless text | M | M | The error keeps data local, which is safe. Leaving structured identifiers to regex only is an open decision. |
| Cloud spending goes over USD 100 | M | H | Budgets in software, a cost ledger and a pilot first. USD 0 spent so far. |
| Provider prices or models change | M | M | Dated prices, tier slots and calibration instead of retraining. Router v2 reduces this risk. |
| Stand in models are too similar to show routing | H | M | The hard set (done) and a real strong cloud model in FYP-II. Partly reduced. |
| The server lacks Docker and Linux (OCR, PostgreSQL) | H | M | WSL2 or a Linux machine, with SQLite in the meantime. Still open. |
| Too few human raters | M | M | Recruit early. The blinded sheet is ready. Still open. |
| Research targets are not reached | M | M | Report honestly and choose settings on validation only. Ongoing. |
| The scope keeps growing | M | M | Freeze features after January. Ongoing. |

### 7.4 Plan for FYP-II

* **January 2027.** Linux or WSL2 on the server for Docker, PostgreSQL and OCR. Cloud keys for the cheap and strong tiers. Recalibrate C_ref and L_ref. Run the privacy suite again. Human ratings.
* **January to February.** Collect outcomes for the real cloud tiers. Calibrate or retrain Router v2. Make the detector decision. Milestone on 28 Feb: the adaptive router on real tiers.
* **March to April.** E4 (drift), E5 (everyday chat), ablations, cost and quality curves, and LLMRouter baselines, with the benchmark within about USD 55. Milestone on 30 Apr: experiments complete.
* **May.** Usability test, regression testing, the user and administrator guides, the final report and the demo. Milestone on 31 May: final defence.

## 8. Conclusion and Future Work

### 8.1 Conclusion

FYP-I went beyond a specification to a complete and tested system and a first round of real experiments. SmartRoute enforces privacy as a strict rule. It recorded zero unauthorised dispatches in 200 cases, it audits every confidential request without its text and it refuses rather than falling back to the cloud silently (O3, O4). It routes among three tiers with seven interchangeable policies, including an LLM router in which a small local model chooses, and offers the same controls through an OpenAI compatible API (O5). The first server run showed that routing cannot beat the best single model when all models answer equally well, and that an online learner adapts better under drift (O2). That finding led to Router v2, which separates question difficulty from model ability. Trained on 5,792 graded answers over eleven datasets, Router v2.1 reached the highest quality of all routers and beat the previous router significantly. It also adapts to a replaced model with 60 calibration questions instead of retraining (O6). The cost objective is met with simulated prices (O1). The remaining objectives depend on real cloud tiers in FYP-II.

### 8.2 Future Work

* Real cloud tiers with real prices and latency, followed by new data collection and recalibration.
* Masking content before sending it, with consent [32]. PII detection in Urdu. The detector over blocking decision.
* Better cost estimates using each model's output length. Calibration that mixes in random questions for unusual models.
* Escalation routing that starts local and escalates when confidence is low [10]. Starting cards from public benchmark profiles. Pre training with EmbedLLM [20].
* Baselines from LLMRouter and cost and quality curves [30]. An evaluation set with conversations of several turns.
* A shared limiter and cache for several workers. Alembic migrations. HTTPS, backups and monitoring.

## References

[1] L. Chen, M. Zaharia, and J. Zou, "FrugalGPT: How to use large language models while reducing cost and improving performance," arXiv:2305.05176, 2023.

[2] I. Ong et al., "RouteLLM: Learning to route LLMs with preference data," arXiv:2406.18665, 2024.

[3] D. Ding et al., "Hybrid LLM: Cost-efficient and quality-aware query routing," in Proc. ICLR, 2024, arXiv:2404.14618.

[4] Ollama, "Ollama." [Online]. Available: https://ollama.com

[5] Y. Moslem and J. D. Kelleher, "Dynamic model routing and cascading for efficient LLM inference: A survey," arXiv:2603.04445, 2026.

[6] C. Varangot-Reille et al., "Doing more with less: A survey on routing strategies for resource optimisation in large language model-based systems," arXiv:2502.00409, 2025.

[7] A. Langiu, "Privacy guard & token parsimony by prompt and context handling and LLM routing," arXiv:2603.28972, 2026.

[8] SmartRoute team, "Software Requirements Specification: SmartRoute," v1.1, FAST School of Computing, NUCES Karachi, Dec. 2026.

[9] SmartRoute team, "Software Design Specification: SmartRoute," v1.1, FAST School of Computing, NUCES Karachi, Dec. 2026.

[10] P. Aggarwal et al., "AutoMix: Automatically mixing language models," in Proc. NeurIPS, 2024, arXiv:2310.12963.

[11] S. Somerstep et al., "CARROT: A cost aware rate optimal router," arXiv:2502.03261, 2025.

[12] X. Wang et al., "MixLLM: Dynamic routing in mixed large language models," in Proc. NAACL, 2025, arXiv:2502.18482.

[13] S. Chen et al., "RouterDC: Query-based router by dual contrastive learning for assembling large language models," in Proc. NeurIPS, 2024, arXiv:2409.19886.

[14] T. Feng, Y. Shen, and J. You, "GraphRouter: A graph-based router for LLM selections," in Proc. ICLR, 2025, arXiv:2410.03834.

[15] Katanemo, "Arch-Router-1.5B," model card and arXiv:2506.16655, 2025.

[16] NVIDIA, "prompt-task-and-complexity-classifier," model card, Hugging Face.

[17] Y. Lu et al., "RouterArena: An open platform for comprehensive comparison of LLM routers," in Proc. ICLR, 2026, arXiv:2510.00202.

[18] F. M. Lord, *Applications of Item Response Theory to Practical Testing Problems*. Hillsdale, NJ, USA: Lawrence Erlbaum, 1980.

[19] W. Song et al., "IRT-Router: Effective and interpretable multi-LLM routing via item response theory," in Proc. ACL, 2025. [Fill in: check the author list and arXiv number before submission]

[20] R. Zhuang et al., "EmbedLLM: Learning compact representations of large language models," in Proc. ICLR, 2025, arXiv:2410.02223. *(verify)*

[21] K. Chaloner and I. Verdinelli, "Bayesian experimental design: A review," *Statistical Science*, vol. 10, no. 3, pp. 273-304, 1995.

[22] R. S. Sutton and A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed. MIT Press, 2018.

[23] L. Li, W. Chu, J. Langford, and R. E. Schapire, "A contextual-bandit approach to personalized news article recommendation," in Proc. WWW, 2010, pp. 661-670.

[24] Y. Abbasi-Yadkori, D. Pál, and C. Szepesvári, "Improved algorithms for linear stochastic bandits," in Proc. NeurIPS, 2011, pp. 2312-2320.

[25] L. Li, W. Chu, J. Langford, and X. Wang, "Unbiased offline evaluation of contextual-bandit-based news article recommendation algorithms," in Proc. WSDM, 2011, pp. 297-306.

[26] P. Panda et al., "Adaptive LLM routing under budget constraints," in Findings of EMNLP, 2025, arXiv:2508.21141.

[27] "ParetoBandit: Budget-constrained, non-stationary adaptive routing," arXiv:2604.00136, 2026.

[28] Z. Bao et al., "OrcaRouter: A production-oriented LLM router with hybrid offline-online learning," arXiv:2605.30736, 2026.

[29] Q. J. Hu et al., "RouterBench: A benchmark for multi-LLM routing system," arXiv:2403.12031, 2024.

[30] T. Feng et al. (ulab-uiuc), "LLMRouter: Unified infrastructure for developing, evaluating, and deploying LLM routers," arXiv:2608.06867, 2026.

[31] OpenRouter, "Auto Router (powered by Not Diamond)," documentation. [Online]. Available: https://openrouter.ai/docs

[32] J. Zhan et al., "PRISM: Privacy-aware routing for adaptive cloud-edge LLM inference via semantic sketch collaboration," in Proc. AAAI, 2026, arXiv:2511.22788.

[33] "A policy-driven privacy router for clinical text," in Proc. NeurIPS, 2026.

[34] Conifer, "Run AI locally, route the rest," product website. [Online]. Available: https://www.conifer.build/

[35] Presidio contributors, "Presidio: Data protection and de-identification SDK," GitHub repository.

[36] U. Zaratiana, N. Tomeh, P. Holat, and T. Charnois, "GLiNER: Generalist model for named entity recognition using bidirectional transformer," in Proc. NAACL, 2024.

[37] NVIDIA, "GLiNER-PII," model card, Hugging Face.

[38] B. Efron and R. J. Tibshirani, *An Introduction to the Bootstrap*. Chapman & Hall, 1993.

[39] W. Kwon et al., "Efficient memory management for large language model serving with PagedAttention," in Proc. SOSP, 2023.

[40] Baidu, "Unlimited-OCR," model card, Hugging Face.

[41] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in Proc. EMNLP-IJCNLP, 2019, pp. 3982-3992.

## Appendices

**Appendix A: Companion documents**

* SRS 1.1 and SDS 1.1.
* The source code and the SETUP guide (private repository).
* The results folders `results/2026-11-26_baseline_per_tier_ridge`, `results/2026-11-29_router_v2` and `results/2026-11-30_router_v2_hard`.
* The project record (`docs/SmartRoute_Project_Record.md`).
* The evaluation deck and the offline jury demo (`FYP Prototypes/`).

**Appendix B: Scope change note**

* **The change.** The proposal listed OCR of scanned documents as out of scope. It was added in FYP-I because many course materials and forms are scans or photos.
* **How it is protected.** The OCR model (baidu/Unlimited-OCR) runs on the institution's server through vLLM. The backend refuses any OCR endpoint that is not local, strips image metadata before OCR and treats recognised text as confidential by default.
* **OCR engine.** Where no GPU is free for OCR, as in the Kaggle demo, the Tesseract program reads images on the CPU. It also runs locally.
* **Approval.** The change needs the supervisor's approval.
* **A second change.** Router v2, which calibrates new models, extends the router family beyond the proposal.

**Appendix C: Results details (optional)**

The three results READMEs and the chart data (Record §21).

---

# Part E. Figure and table checklist

Word numbers figures and tables again when captions are inserted. The numbers below follow the order of first appearance in each document.

**SRS figures**

| Figure | Content | Source | Section |
|---|---|---|---|
| Figure 1 | Context diagram | Record §22.1 | §2.3 |
| Figure 2 | Use case diagram | Draw from §4.2 | §4.2 |

**SDS figures**

| Figure | Content | Source | Section |
|---|---|---|---|
| Figure 1 | System level architecture (components) | Draw from §3.1 and Record §22.1 | §3.1 |
| Figure 2 | Layered software architecture | Draw from §3.2 | §3.2 |
| Figure 3 | Deployment, target and current | Record §22.9 | §3.3 |
| Figure 4 | ER diagram | Record §22.10 | §5.1.1 |
| Figure 5 | Class diagram | Draw from §5.2 | §5.2 |
| Figures 6 and 7 | DFD level 0 and level 1 | Draw from §5.3.1 | §5.3.1 |
| Figures 8 to 12 | Sequence diagrams: chat, router API, upload, calibration, rating | Record §22.7, §22.5 and §5.3.2 | §5.3.2 |
| Figures 13 to 17 | State diagrams: request, card, health, confidentiality, learner version | Record §22.8 and §5.3.3 | §5.3.3 |
| Figures 18 to 20 | Activity diagrams: route a request, cloud permission, training pipeline | Record §22.2, §22.3, §22.6 | §5.3.4 |
| Figure 21 | Router v2 model | Record §22.4 | §5.4 |
| Figure 22 | Navigation flow | Draw from §5.5.1 | §5.5.1 |
| Figure 23 | Wireframes of the main screens | The app or `FYP Prototypes/SmartRoute_Jury_Demo.html` | §5.5.1 |

**Final Report figures**

| Figure | Content | Source | Section |
|---|---|---|---|
| Figure 1 | Block diagram of the solution | Record §22.2 | §3.1 |
| Figure 2 | Use case diagram | SRS Figure 2 | §4.3 |
| Figure 3 | System architecture | Record §22.1, §22.9 | §5.1 |
| Figure 4 | ER diagram | Record §22.10 | §5.2 |
| Figures 5 to 11 | Key design diagrams | Record §22.2 to §22.8, §22.6 | §5.3 |
| Figure 12 | User interface mockups | The app or the jury demo | §5.4 |
| Figure 13 | Screenshots of completed work | The app | §6.1 |
| Figures 14 to 16 | Quality against cost, specialisation, calibration curve | Record §21 | §6.2 |
| Figure 17 | Gantt chart | Draw from §7.1 | §7.1 |

**Tables.** SRS: Table 1 functional requirements and Table 2 non-functional requirements, plus the stakeholders, user classes, business rules, interfaces, use cases, data, acceptance criteria, traceability and open issues tables. SDS: document information, goals, risks, components, technology stack, design strategy, data dictionary, classes, API, traceability, tests and policy defaults. Final Report: Table 1 comparison of systems, Table 2 technology stack, Tables 3 to 7 results, plus feasibility, requirement summaries, test plan, work breakdown, roles and risks.
