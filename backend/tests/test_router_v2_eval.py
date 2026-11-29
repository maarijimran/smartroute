"""Router v2 evaluation (E1–E3) on a synthetic world with known model strengths."""

import json
import os

import numpy as np
import pytest

from app.core.policy_config import PolicyConfig
from app.core.routing import qfeatures
from app.core.routing.irt import sigmoid
from app.evaluation import router_v2_eval as E
from app.evaluation import router_v2_training as T
from app.evaluation.judge import JUDGE_VERSION

NAMES = list(qfeatures.NAMES)
P = len(NAMES)
CX = NAMES.index("complexity")
COV = NAMES.index("ret_coverage")
STEPS = 800
# Round 1 is the training lineup; round 2 adds a model never seen in that lineup.
ROUNDS = {
    "r1": {"local": ("mid-9b", 0.3, 6000), "cheap": ("small-4b", -0.5, 2000), "strong": ("big-27b", 2.0, 9000)},
    "r2": {"local": ("tiny-1b", -2.0, 800)},
}
KEY = {tag: f"ollama:{tag}" for r in ROUNDS.values() for tag, _, _ in r.values()}


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("eval")
    rng = np.random.default_rng(1)
    items = []
    for i in range(480):
        split = "train" if i < 288 else "validation" if i < 384 else "test"
        kind = ["mc", "free", "yes_no", "free"][i % 4]
        items.append({"item_id": f"it-{i}", "doc_id": f"doc-{i // 4}", "split": split,
                      "task": "chat" if kind == "mc" else "doc_qa", "kind": kind if kind == "mc" else None,
                      "golds": ["B"] if kind == "mc" else (["Yes"] if kind == "yes_no" else
                                                           ["a long free form answer that needs a judge to grade it"]),
                      "unanswerable": False})
    x_of = {}
    for it in items:
        qf = np.zeros(P)
        qf[CX] = rng.uniform(-1, 1)
        qf[COV] = rng.uniform(0, 1)
        x_of[it["item_id"]] = qf
    runs = []
    for name, tiers in ROUNDS.items():
        outcomes, judgements = [], []
        for it in items:
            qf = x_of[it["item_id"]]
            for tier, (tag, level, latency_ms) in tiers.items():
                right = rng.random() < float(sigmoid(level - 3 * qf[CX] + 2 * (qf[COV] - 0.5)))
                kind = T.item_kind(it)
                answer = {"mc": "The answer is B." if right else "The answer is C.",
                          "yes_no": "Yes." if right else "No."}.get(kind, "free text")
                slot = E.SLOT[tier]
                outcomes.append({
                    "item_id": it["item_id"], "model": slot, "tier": tier, "vendor": "ollama", "model_id": tag,
                    "status": "ok", "answer": answer, "qf": qf.tolist(),
                    "features": [1.0, float(qf[CX]), float(qf[COV])] + [0.0] * 8,
                    "in_tokens": 400, "out_tokens": 80, "measured_latency_ms": latency_ms, "latency_ms": latency_ms,
                    "cost_usd": 0.0, "info": {"in_tokens": 400, "complexity": float(qf[CX]), "has_document": True},
                })
                if kind == "free":
                    judgements.append({"item_id": it["item_id"], "model": slot, "judge_model": "judge-a",
                                       "judge_version": JUDGE_VERSION, "score": 5 if right else 1})
        o, j = tmp / f"outcomes_{name}.jsonl", tmp / f"judgements_{name}.jsonl"
        write_jsonl(o, outcomes)
        write_jsonl(j, judgements)
        runs.append((str(o), [str(j)]))
    items = {it["item_id"]: it for it in items}
    # Output caps of 160: the pre-dispatch estimate (half the cap) matches the 80-token answers.
    cfg = PolicyConfig(c_ref_usd=0.0075, l_ref_s=10.0, output_caps={"chat": 160, "doc_qa": 160})
    col = E.load_collected(runs, items, embedding_dim=0, cfg=cfg)
    return runs, col, cfg


def test_loader_keys_by_model_identity_and_infers_the_lineup(world):
    runs, col, _ = world
    assert col.models == sorted(KEY.values())
    assert col.lineups[runs[0][0]] == {"local": KEY["mid-9b"], "cheap": KEY["small-4b"], "strong": KEY["big-27b"]}
    assert col.lineups[runs[1][0]] == {"local": KEY["tiny-1b"]}
    assert len(col.item_ids) == 480 and col.dropped == 0
    # The calibration bank is validation questions that are scored automatically.
    assert set(col.splits[col.in_pool]) == {"validation"} and col.in_pool.sum() == 48
    assert np.isnan(col.calib_y[~col.in_pool & (col.splits == "validation")]).all()


def test_costs_and_latency_follow_the_tier_not_the_collection_round(world):
    _, col, _ = world
    j = col.models.index(KEY["tiny-1b"])  # collected as local
    rows = np.arange(5)
    cost_local, _, lat_local = E.tier_economics(col, j, "local", rows)
    cost_strong, est_strong, lat_strong = E.tier_economics(col, j, "strong", rows)
    assert (cost_local == 0).all() and np.allclose(lat_local, 0.8)
    assert np.allclose(cost_strong, (400 * 4.0 + 80 * 20.0) / 1e6)
    assert (est_strong > 0).all()
    assert np.allclose(lat_strong, 1.2 + 400 / 8000 + 80 / 60)


def test_e1_compares_every_policy_on_the_same_test_requests(world):
    _, col, cfg = world
    lineup = {"local": KEY["mid-9b"], "cheap": KEY["small-4b"], "strong": KEY["big-27b"]}
    qm, cards = E.held_out_query_model(col, None, NAMES, k=1, l2=1e-2, steps=STEPS)
    out = E.e1(col, lineup, qm, cards, cfg, n_boot=200)
    p = out["policies"]
    assert out["n_test"] == 96
    assert out["floor_chosen"] in E.FLOORS and set(out["floor_validation_reward"]) == {f"{f:.2f}" for f in E.FLOORS}
    best = p["oracle (upper bound)"]["reward"]
    assert all(v["reward"] <= best + 1e-9 and v["regret"] >= -1e-9 for v in p.values())
    v2 = p["router v2, quality floor 0.50"]
    assert v2["vs_baseline"]["reward_ci"][0] <= v2["vs_baseline"]["reward_diff"] <= v2["vs_baseline"]["reward_ci"][1]
    # Difficulty matters in this world: routing beats always using any single model.
    assert v2["reward"] > max(v["reward"] for k, v in p.items() if k.startswith("only"))


def test_e2_a_weak_model_in_the_strong_tier_is_noticed_by_v2_not_by_inherited_weights(world):
    _, col, cfg = world
    old = {"local": KEY["mid-9b"], "cheap": KEY["small-4b"], "strong": KEY["big-27b"]}
    out = E.e2(col, old, "strong", KEY["tiny-1b"], cfg, NAMES, k=1, l2=1e-2, steps=STEPS, ns=(20, 40), n_boot=200)
    p = out["policies"]
    inherited = p["baseline: inherited per-tier weights (old lineup)"]
    assert out["outgoing"] == KEY["big-27b"] and out["calibration_pool"] == 48
    # The inherited weights still trust the strong slot; it now holds an expensive weak model.
    assert inherited["share"]["strong"] > 0.1
    for name in ("v2: calibrated, 40 questions", "v2: full refit"):
        assert p[name]["reward"] > inherited["reward"], name
        assert p[name]["share"]["strong"] < inherited["share"]["strong"], name
    # A few calibration questions recover what a full refit on all the new model's answers gives.
    assert p["v2: calibrated, 20 questions"]["reward"] >= p["v2: full refit"]["reward"] - 0.01
    assert "v2: old model's card" in p  # the v2 equivalent of inheriting, reported for comparison


def test_e3_calibration_beats_the_prior_for_an_unusual_model(world):
    _, col, _ = world
    small = E.Collected(**{**col.__dict__})
    out = E.e3(small, NAMES, k=1, l2=1e-2, steps=STEPS, ns=(10, 40), seeds=2)
    tiny = out[KEY["tiny-1b"]]
    assert tiny["n"]["40"]["informative"] < tiny["prior"]
    assert tiny["full_refit"] <= tiny["n"]["10"]["informative"] + 0.02


def test_default_swaps_and_report(world):
    _, col, cfg = world
    lineup = {"local": KEY["mid-9b"], "cheap": KEY["small-4b"], "strong": KEY["big-27b"]}
    assert E.default_swaps(lineup, col.models) == [(t, KEY["tiny-1b"]) for t in ("local", "cheap", "strong")]
    qm, cards = E.held_out_query_model(col, None, NAMES, k=1, l2=1e-2, steps=STEPS)
    report = {"e1": E.e1(col, lineup, qm, cards, cfg, n_boot=50),
              "e2": [E.e2(col, lineup, "local", KEY["tiny-1b"], cfg, NAMES, 1, 1e-2, STEPS, ns=(20,), n_boot=50)],
              "e3": {}}
    md = E.markdown(report)
    assert "## E1" in md and "## E2: local tier gets ollama:tiny-1b" in md and "router v2" in md


def test_server_weights_are_attached_by_tier():
    path = os.path.join(os.path.dirname(__file__), "..", "artifacts", "frozen_router_v3.json")
    with open(path, encoding="utf-8") as fh:
        arms = E.remap_frozen(json.load(fh))
    assert set(arms.arms) == {"local-default", "cheap", "strong"} and arms.d == 27


def test_the_script_runs_end_to_end(world, tmp_path):
    import subprocess
    import sys

    from app.core.routing.router_v2 import RouterV2

    runs, col, _ = world
    qm, cards = E.held_out_query_model(col, None, NAMES, k=1, l2=1e-2, steps=STEPS)
    router = tmp_path / "router_v2.json"
    router.write_text(json.dumps(RouterV2(version="v2-test", qm=qm, embedding_dim=0, feature_version="t",
                                          cards=cards).to_json()), encoding="utf-8")
    items = tmp_path / "workload.jsonl"
    write_jsonl(items, [{"item_id": i, "doc_id": d, "split": s, "task": "chat" if n % 4 == 0 else "doc_qa",
                         "kind": "mc" if n % 4 == 0 else None,
                         "golds": ["B"] if n % 4 == 0 else (["Yes"] if n % 4 == 2 else
                                                            ["a long free form answer that needs a judge to grade it"]),
                         "unanswerable": False}
                        for n, (i, d, s) in enumerate(zip(col.item_ids, col.clusters, col.splits))])
    out = tmp_path / "eval.json"
    backend = os.path.join(os.path.dirname(__file__), "..")
    args = [sys.executable, "scripts/evaluate_router_v2.py", "--workload", str(items), "--router", str(router),
            "--out", str(out), "--n-boot", "50", "--steps", "300", "--skip-e3"]
    for o, js in runs:
        args += ["--run", o, *js]
    r = subprocess.run(args, cwd=backend, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["lineup"] == {"local": KEY["mid-9b"], "cheap": KEY["small-4b"], "strong": KEY["big-27b"]}
    assert len(report["e2"]) == 3 and "router v2, floor chosen on validation" in report["e1"]["policies"]
    assert (tmp_path / "eval.md").read_text(encoding="utf-8").startswith("# Router v2 evaluation")
