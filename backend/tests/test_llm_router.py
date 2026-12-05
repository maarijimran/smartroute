"""LLM router: structured prompt, constrained answer, fallback, and the privacy boundary."""
import json

import httpx
import numpy as np
import pytest

from app.config import Settings
from app.core.policy_config import PolicyConfig
from app.core.routing import llm_router as L
from app.core.routing.policies import Candidate, RequestInfo

from .test_router_v2 import ask, make_router, set_policy

CANDS = [
    Candidate("local-default", "local", True, 0.0, 6.0, "ollama:gpt-oss:20b"),
    Candidate("cheap", "cheap", False, 0.0003, 2.0, "gemini:gemini-3.5-flash-lite"),
    Candidate("strong", "strong", False, 0.0012, 5.0, "gemini:gemini-3.8-flash"),
]
INFO = RequestInfo(task="chat", in_tokens=180, complexity=0.8, has_document=False)
CFG = PolicyConfig(c_ref_usd=0.0014, l_ref_s=10.0)


def test_prompt_has_request_models_and_reward_equation():
    prior = {"cheap": {"predicted_quality": 0.61, "quality_sd": 0.08}}
    system, user = L.build_prompt("Prove there are infinitely many primes.", INFO, CANDS[1:], CFG, prior)
    text = user["content"]
    assert system["role"] == "system" and "exactly one" in system["content"]
    for part in ("## 1. Request", "## 2. Available models", "## 3. Reward equation", "## 4. Answer"):
        assert part in text
    assert "Prove there are infinitely many primes." in text
    assert "R = 0.5 * Q + 0.3 * c + 0.2 * l" in text and "C_ref = $0.0014" in text and "L_ref = 10 s" in text
    assert "0.61 ± 0.08" in text and "gemini:gemini-3.8-flash" in text
    # only the candidates it was given: a model the privacy gate removed never appears
    assert "local-default" not in text and "gpt-oss" not in text


def test_long_requests_are_shortened():
    text = L.build_prompt("x" * 5000, INFO, CANDS, CFG)[1]["content"]
    assert "x" * L.MAX_QUESTION_CHARS + " [...]" in text and "x" * (L.MAX_QUESTION_CHARS + 1) not in text


def test_schema_allows_only_the_candidates():
    schema = L.answer_schema(["cheap", "strong"])
    assert schema["properties"]["model"]["enum"] == ["cheap", "strong"]
    assert schema["required"] == ["quality", "model", "reason"]


def test_parse_answer_validates_and_clamps():
    model, reason, q = L.parse_answer(json.dumps({"quality": {"cheap": 1.4, "strong": "0.9", "other": 1},
                                                  "model": "strong", "reason": " hard   proof "}), ["cheap", "strong"])
    assert model == "strong" and reason == "hard proof" and q == {"cheap": 1.0, "strong": 0.9}
    with pytest.raises(L.RouterModelError):
        L.parse_answer(json.dumps({"quality": {}, "model": "gpt-9", "reason": ""}), ["cheap"])
    with pytest.raises(L.RouterModelError):
        L.parse_answer("not json", ["cheap"])


def _settings(**kw):
    return Settings(ollama_base_url="http://127.0.0.1:11434", **kw)


def test_router_calls_ollama_with_the_schema_and_retries_without_think():
    seen = []

    def handler(request: httpx.Request):
        body = json.loads(request.content)
        seen.append(body)
        if "think" in body:
            return httpx.Response(400, json={"error": "model does not support thinking"})
        answer = {"quality": {"cheap": 0.5, "strong": 0.9}, "model": "strong", "reason": "needs a proof"}
        return httpx.Response(200, json={"message": {"content": json.dumps(answer)}})

    router = L.LlmRouter(_settings(), transport=httpx.MockTransport(handler))
    choice = router.choose(L.build_prompt("q", INFO, CANDS[1:], CFG), ["cheap", "strong"])
    assert choice.model == "strong" and choice.quality["strong"] == 0.9
    assert len(seen) == 2 and seen[0]["think"] is False and "think" not in seen[1]
    assert seen[0]["format"]["properties"]["model"]["enum"] == ["cheap", "strong"]
    assert seen[0]["model"] == "qwen3:1.7b" and seen[0]["options"]["temperature"] == 0


def test_router_model_outside_the_server_is_refused():
    with pytest.raises(L.RouterModelError):
        L.LlmRouter(_settings(router_llm_base_url="https://api.example.com"))
    with pytest.raises(RuntimeError, match="ROUTER_LLM_BASE_URL"):
        Settings(env="production", secret_key="s" * 40, encryption_key="k", bootstrap_admin_password="p",
                 database_url="postgresql://x/y", router_llm_base_url="https://api.example.com").validate_for_startup()


def test_policy_uses_the_models_choice_and_shows_the_reward_it_implies():
    class Fake:
        def choose(self, messages, names):
            return L.LlmChoice("strong", "hard maths", {"cheap": 0.4, "strong": 0.95}, 0.4, "fake-router")

    prior = {"cheap": {"predicted_quality": 0.6, "quality_sd": 0.1, "card": "calibrated"}}
    d = L.LlmRoutingPolicy().select("q", INFO, CANDS[1:], CFG, prior, router=Fake())
    assert d.arm == "strong" and d.explanation.startswith("LLM router (fake-router")
    s = d.breakdown["strong"]
    assert s["router_quality"] == 0.95 and s["total"] == pytest.approx(0.5 * 0.95 + s["cost"] + s["speed"])
    assert d.breakdown["cheap"]["prior_quality"] == 0.6 and d.breakdown["cheap"]["below_floor"]


def test_reward_note_respects_the_quality_floor():
    """The free local model has the highest reward but is below the floor: choosing strong is not flagged."""
    class Fake:
        def __init__(self, pick):
            self.pick = pick

        def choose(self, messages, names):
            return L.LlmChoice(self.pick, "r", {"local-default": 0.44, "cheap": 0.41, "strong": 0.83}, 0.3, "fake")

    d = L.LlmRoutingPolicy().select("q", INFO, CANDS, CFG, router=Fake("strong"))
    assert d.breakdown["local-default"]["total"] > d.breakdown["strong"]["total"]
    assert "highest reward" not in d.explanation
    d = L.LlmRoutingPolicy().select("q", INFO, CANDS, CFG, router=Fake("cheap"))
    assert d.explanation.endswith("(its own estimates give the highest reward to strong)")


# ------------------------------------------------------------------ inside the gateway


class Recorder:
    def __init__(self, pick=None, fail=False):
        self.pick, self.fail, self.calls = pick, fail, []

    def choose(self, messages, names):
        self.calls.append((messages, names))
        if self.fail:
            raise L.RouterModelError("router model unreachable (ConnectError)")
        pick = self.pick or names[-1]
        return L.LlmChoice(pick, "test choice", {n: 0.7 for n in names}, 0.1, "fake-router")


@pytest.fixture
def router_model():
    from app.core.routing.router_v2 import set_router_v2

    set_router_v2(make_router())
    rec = Recorder()
    L.set_llm_router(rec)
    yield rec
    L.set_llm_router(None)
    set_router_v2(None, clear=True)


def test_gateway_routes_with_the_llm_router(client, root, router_model):
    router_model.pick = "mock-local"
    set_policy(client, root, routing_policy="llm")
    meta = ask(client, root, "Prove that the square root of 2 is irrational.")
    assert meta["policy"] == "llm" and meta["model"] == "mock-local"
    assert meta["explanation"].startswith("LLM router (fake-router")
    messages, names = router_model.calls[0]
    assert sorted(names) == sorted(meta["eligible"])
    assert "square root of 2" in messages[1]["content"]
    # Router v2's estimates went into the prompt and stay visible in the score table
    assert all("prior_quality" in p for p in meta["scores"].values())


def test_router_model_failure_falls_back_to_router_v2(client, root, router_model):
    router_model.fail = True
    set_policy(client, root, routing_policy="llm", quality_floor=0.0)
    meta = ask(client, root)
    assert meta["status"] == "ok" and meta["model"]
    assert "router model unavailable; Router v2" in meta["explanation"]
    assert any("router model did not answer" in n for n in meta["notices"])


def test_confidential_request_never_offers_cloud_models_to_the_router(client, root, router_model):
    set_policy(client, root, routing_policy="llm")
    meta = ask(client, root, "My CNIC is 42101-1234567-1, write a cover letter.")
    assert meta["model"] == "mock-local"
    # only the local model was eligible, so the router model was not even asked
    assert router_model.calls == [] and "one eligible model" in meta["explanation"]
