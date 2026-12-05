"""The answer limit is separate from the typical-length caps that routing estimates use."""
from types import SimpleNamespace

from sqlalchemy import select

from app.core import pipeline
from app.models import User


def _plan(db, **kw):
    root = db.execute(select(User).where(User.role == "superadmin")).scalars().first()
    req = pipeline.RouteRequest.for_user(
        root, [{"role": "user", "content": "Write merge sort for a doubly linked list in x86-64 assembly."}], **kw)
    return pipeline.prepare(db, req)


def test_chat_answers_may_be_long_but_routing_estimates_do_not_change(db):
    plan = _plan(db)
    assert plan.out_cap == 1024  # typical chat length: the cost estimate and Router v2's features
    assert plan.answer_cap == 4096  # what the model may actually write
    assert plan.est_out_tokens == 512


def test_callers_and_benchmarks_keep_their_exact_caps(db):
    assert _plan(db, max_tokens=300).answer_cap == 300
    plan = _plan(db, source="eval")
    assert plan.answer_cap == plan.out_cap == 1024


def test_answer_tokens_respect_the_model_limit_and_the_context_window():
    plan = SimpleNamespace(answer_cap=4096, out_cap=1024, est_in_tokens=1000)
    spec = SimpleNamespace(max_output_tokens=8192, context_window=16384, reasoning_overhead=768)
    assert pipeline.answer_tokens(plan, spec) == 4096
    assert pipeline.answer_tokens(plan, SimpleNamespace(**{**vars(spec), "max_output_tokens": 2048})) == 2048
    # a long prompt leaves less room: the limit shrinks, but never below the typical cap
    long_prompt = SimpleNamespace(answer_cap=4096, out_cap=1024, est_in_tokens=13000)
    assert pipeline.answer_tokens(long_prompt, spec) == 16384 - 13000 - 768
    full = SimpleNamespace(answer_cap=4096, out_cap=1024, est_in_tokens=15000)
    assert pipeline.answer_tokens(full, spec) == 1024
