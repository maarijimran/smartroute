"""LLM router: a small local model reads a structured prompt and names the model to use.

The prompt has four parts:
  1. the request (task, size, difficulty estimate and the question itself, shortened)
  2. the available models: only the candidates that already passed the privacy, context,
     health and budget filters, each with Router v2's quality estimate, its cost and latency,
     and the cost and latency terms of the reward already worked out
  3. the reward equation R = w_q*Q + w_c*c + w_l*l and the quality floor
  4. the answer format: JSON with a quality estimate per model, ONE model name and a reason

The answer is constrained by a JSON schema (Ollama structured output) whose "model" field
is an enum of the candidate names, so the router model cannot name anything else.

Privacy: the router model reads the user's question, so it must run on this server. An
endpoint outside the trusted boundary is refused, and production refuses to start with
one (config.validate_for_startup). Any failure (timeout, bad JSON, refused endpoint)
returns None, and the caller falls back to Router v2 or the fixed rules.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass

import httpx

from ...config import Settings, get_settings
from ..policy_config import PolicyConfig
from ..reward import cost_term, latency_term
from .policies import Candidate, Decision, RequestInfo, _rounded, utility_parts

log = logging.getLogger(__name__)

POLICY_NAME = "llm"
MAX_QUESTION_CHARS = 1500

TIER_ROLE = {
    "local": "runs on this server: free, private, moderate ability",
    "cheap": "cloud model: low price, fast, good on everyday requests",
    "strong": "cloud model: highest ability for hard reasoning, maths, code and long documents; slowest and dearest",
}

SYSTEM_PROMPT = (
    "You are the routing component of SmartRoute, a gateway that sends each request to exactly one "
    "language model. You do not answer the request. You estimate how likely each available model is to "
    "answer it correctly, apply the reward equation you are given, and name the one model with the "
    "highest reward. Reply with JSON only."
)


class RouterModelError(RuntimeError):
    pass


@dataclass
class LlmChoice:
    model: str
    reason: str
    quality: dict[str, float]
    latency_s: float
    router_model: str


def _f(v, digits=3) -> str:
    return "n/a" if v is None else f"{v:.{digits}f}"


def build_prompt(question: str, info: RequestInfo, candidates: list[Candidate], cfg: PolicyConfig,
                 prior: dict[str, dict] | None = None) -> list[dict]:
    """The structured prompt. `prior` holds Router v2's breakdown per candidate (optional)."""
    prior = prior or {}
    q = question.strip()
    if len(q) > MAX_QUESTION_CHARS:
        q = q[:MAX_QUESTION_CHARS] + " [...]"
    w = cfg.weights

    rows = []
    for c in candidates:
        p = prior.get(c.name, {})
        est = p.get("predicted_quality")
        sd = p.get("quality_sd")
        prior_text = "n/a" if est is None else (f"{est:.2f} ± {sd:.2f}" if sd is not None else f"{est:.2f}")
        rows.append(
            f"| {c.name} | {c.tier} | {c.model_key or '-'} | {TIER_ROLE.get(c.tier, '-')} | {prior_text} | "
            f"${c.est_cost_usd:.5f} | {_f(cost_term(c.est_cost_usd, cfg))} | {c.latency_s:.1f} s | "
            f"{_f(latency_term(c.latency_s, cfg))} |"
        )

    user = f"""## 1. Request
- Task type: {info.task}
- Input size: {info.in_tokens} tokens{" (includes passages from an uploaded document)" if info.has_document else ""}
- Difficulty estimate (0 = trivial, 1 = very hard): {info.complexity:.2f}
- Text:
<request>
{q}
</request>

## 2. Available models
These are the only models allowed for this request.
| name | tier | model | role | Router v2 quality estimate | est. cost | cost term c | est. latency | latency term l |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

## 3. Reward equation
R = {w.quality:g} * Q + {w.cost:g} * c + {w.latency:g} * l
- Q (0 to 1): the probability that the model answers THIS request correctly. Start from the Router v2
  estimate when there is one, then adjust it for the request: hard maths, proofs, code, multi-step
  reasoning and long documents favour the strong tier; greetings, short facts and simple rewriting are
  answered well by every model.
- c = 1 - min(cost / C_ref, 1) with C_ref = ${cfg.c_ref_usd:g}, and l = 1 - min(latency / L_ref, 1) with
  L_ref = {cfg.l_ref_s:g} s. Both are already in the table; do not change them.
- Quality floor: do not choose a model whose Q is below {cfg.quality_floor:.2f} if another model reaches it.

## 4. Answer
Return JSON with: "quality" (your Q for every model, by name), "model" (exactly one name from the
table: the model with the highest R) and "reason" (one sentence, at most 20 words)."""
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]


def answer_schema(names: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "quality": {
                "type": "object",
                "properties": {n: {"type": "number"} for n in names},
                "required": names,
            },
            "model": {"type": "string", "enum": names},
            "reason": {"type": "string"},
        },
        "required": ["quality", "model", "reason"],
    }


def parse_answer(content: str, names: list[str]) -> tuple[str, str, dict[str, float]]:
    try:
        data = json.loads(content)
    except (TypeError, ValueError) as exc:
        raise RouterModelError("the router model did not return JSON") from exc
    if not isinstance(data, dict):
        raise RouterModelError("the router model returned an unexpected answer")
    model = data.get("model")
    if model not in names:
        raise RouterModelError(f"the router model named an unavailable model ({str(model)[:40]})")
    quality = {}
    for n, v in (data.get("quality") or {}).items():
        if n in names:
            try:
                quality[n] = min(max(float(v), 0.0), 1.0)
            except (TypeError, ValueError):
                continue
    reason = " ".join(str(data.get("reason") or "").split())[:200]
    return model, reason, quality


class LlmRouter:
    """Calls the router model on the local Ollama server."""

    def __init__(self, settings: Settings | None = None, transport: httpx.BaseTransport | None = None):
        from ..ocr import is_local_endpoint

        settings = settings or get_settings()
        self.model = settings.router_llm_model
        self.base_url = (settings.router_llm_base_url or settings.ollama_base_url).rstrip("/")
        self.timeout = httpx.Timeout(settings.router_llm_timeout_s, connect=5.0)
        self.transport = transport
        if not is_local_endpoint(self.base_url):
            raise RouterModelError("the router model must run on this server (it reads the request)")

    def _post(self, body: dict) -> httpx.Response:
        with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
            return client.post(f"{self.base_url}/api/chat", json=body)

    def choose(self, messages: list[dict], names: list[str]) -> LlmChoice:
        body = {
            "model": self.model, "messages": messages, "stream": False, "format": answer_schema(names),
            "think": False, "keep_alive": -1,
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 256},
        }
        t0 = time.perf_counter()
        try:
            r = self._post(body)
            if r.status_code == 400 and "think" in r.text.lower():
                body.pop("think")  # a model without a thinking switch
                r = self._post(body)
        except httpx.HTTPError as exc:
            raise RouterModelError(f"router model unreachable ({type(exc).__name__})") from exc
        if r.status_code >= 400:
            raise RouterModelError(f"router model error {r.status_code}: {r.text[:120]}")
        try:
            content = r.json()["message"]["content"]
        except (KeyError, ValueError) as exc:
            raise RouterModelError("router model returned an unexpected response") from exc
        model, reason, quality = parse_answer(content, names)
        return LlmChoice(model, reason, quality, time.perf_counter() - t0, self.model)


_router: LlmRouter | None = None


def get_llm_router() -> LlmRouter:
    global _router
    if _router is None:
        _router = LlmRouter()
    return _router


def set_llm_router(router: LlmRouter | None) -> None:
    """Swap the router model client (tests)."""
    global _router
    _router = router


class LlmRoutingPolicy:
    """Asks the router model; the score table shows the reward its quality estimates imply."""

    name = POLICY_NAME

    def select(self, question: str, info: RequestInfo, candidates: list[Candidate], cfg: PolicyConfig,
               prior: dict[str, dict] | None = None, router: LlmRouter | None = None) -> Decision:
        prior = prior or {}
        names = [c.name for c in candidates]
        router = router or get_llm_router()
        choice = router.choose(build_prompt(question, info, candidates, cfg, prior), names)
        parts = {}
        for c in candidates:
            p0 = prior.get(c.name, {})
            q = choice.quality.get(c.name, p0.get("predicted_quality", 0.5))
            p = utility_parts(cfg, q, c)
            p.update(router_quality=q, below_floor=q < cfg.quality_floor, router="llm")
            for k in ("quality_sd", "card"):
                if k in p0:
                    p[k] = p0[k]
            if "predicted_quality" in p0:
                p["prior_quality"] = p0["predicted_quality"]
            parts[c.name] = p
        # The floor applies first, as the prompt says: a model below it counts only if no model reaches it.
        allowed = [n for n in parts if not parts[n]["below_floor"]] or list(parts)
        best_by_equation = max(allowed, key=lambda n: parts[n]["total"])
        text = f"LLM router ({choice.router_model}, {choice.latency_s:.1f} s): {choice.reason or 'no reason given'}"
        if best_by_equation != choice.model:
            text += f" (its own estimates give the highest reward to {best_by_equation})"
        return Decision(choice.model, 1.0, False, text, {n: p["total"] for n, p in parts.items()},
                        {n: _rounded(p) for n, p in parts.items()})
