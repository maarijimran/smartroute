"""Mistral preset: no stream_options (strict validation), typed content parts read as text."""

import httpx

from app.core.providers import VENDORS, ChatRequest, ChatResult, CredentialSpec, ModelSpec, build_provider
from app.core.providers import http_adapters
from app.core.providers.http_adapters import OpenAICompatProvider


def _spec(vendor: str) -> ModelSpec:
    return ModelSpec(name="strong", vendor=vendor, model_id="mistral-medium-latest", tier="strong", is_local=False,
                     base_url=None, context_window=131072, max_output_tokens=4096, price_in_per_mtok=1.5,
                     price_out_per_mtok=7.5, params={}, latency_s=2.0)


def test_mistral_preset_omits_stream_options():
    provider = build_provider(_spec("mistral"), CredentialSpec(api_key="k"))
    assert provider.base_url == "https://api.mistral.ai/v1"
    body = provider._body(ChatRequest(model_id="m", messages=[{"role": "user", "content": "hi"}], max_tokens=16))
    assert "stream_options" not in body and body["max_tokens"] == 16
    assert VENDORS["mistral"].needs_key


def test_other_vendors_keep_stream_usage():
    provider = build_provider(_spec("gemini"), CredentialSpec(api_key="k"))
    body = provider._body(ChatRequest(model_id="m", messages=[], max_tokens=16))
    assert body["stream_options"] == {"include_usage": True}


def test_typed_content_parts(monkeypatch):
    lines = [
        'data: {"model":"mistral-medium","choices":[{"delta":{"content":[{"type":"thinking","thinking":[]},'
        '{"type":"text","text":"Hel"}]}}]}',
        'data: {"choices":[{"delta":{"content":"lo"},"finish_reason":"stop"}],'
        '"usage":{"prompt_tokens":3,"completion_tokens":2}}',
        "data: [DONE]",
    ]
    transport = httpx.MockTransport(lambda request: httpx.Response(200, text="\n".join(lines) + "\n"))
    real = httpx.Client
    monkeypatch.setattr(http_adapters.httpx, "Client", lambda **kw: real(transport=transport, **kw))
    provider = OpenAICompatProvider("https://api.mistral.ai/v1", "k", 10, stream_usage=False)
    out = list(provider.stream(ChatRequest(model_id="m", messages=[{"role": "user", "content": "hi"}], max_tokens=8)))
    result = out[-1]
    assert out[:-1] == ["Hel", "lo"]
    assert isinstance(result, ChatResult) and result.text == "Hello"
    assert (result.in_tokens, result.out_tokens) == (3, 2)
