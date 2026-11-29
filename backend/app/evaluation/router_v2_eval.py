"""Router v2 evaluation (E1–E3 of docs/plan_router_v2.md), offline from collected answers.

Every model answered every request, so any routing decision can be scored afterwards on
the TEST split at no model cost. CPU only.

E1  the training lineup: single models, oracle, rules, the server baseline (frozen v3
    weights), the baseline form retrained on the same data, Router v2 with and without
    the quality floor
E2  model swaps: one tier gets a model the router has never seen (held out of the query
    model's training). Conditions: inherited weights (the baseline's per-tier ridge from
    the old lineup, and v2 with the old model's card), cold start, calibrated with n
    questions, full refit
E3  calibration curve: test Brier score of a held-out model's card after n calibration
    questions, informative versus random choice

Quality is computed as in training (router_v2_training): automatic score where possible,
otherwise the judges' mean, failures 0. Cost and latency are recomputed for the tier a
model sits in, because the cheap and strong tiers are stand-ins with simulated cloud
prices and latency (scripts/set_tiers.py); local latency is the measured one.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..core.policy_config import PolicyConfig
from ..core.routing import qfeatures
from ..core.routing.arms import ArmSet
from ..core.routing.calibration import score_item
from ..core.routing.irt import ModelCard, QueryModel, calibrate, fit_query_model
from ..core.routing.policies import CalibratedPolicy, Candidate
from . import analysis as A
from . import router_v2_training as T

SLOT = {"local": "local-default", "cheap": "cheap", "strong": "strong"}
TIER_ORDER = ("local", "cheap", "strong")
BANK_KINDS = {"yes_no", "unanswerable", "extractive", "mc", "numeric", "math", "finance"}  # as scripts/build_calibration_bank.py
# (USD per million input tokens, per million output tokens, simulated latency or None = measured);
# the same values as scripts/set_tiers.py
TIER_PRICES = {
    "local": (0.0, 0.0, None),
    "cheap": (0.10, 0.50, {"base_s": 0.5, "prefill_tps": 20000, "decode_tps": 150}),
    "strong": (4.00, 20.00, {"base_s": 1.2, "prefill_tps": 8000, "decode_tps": 60}),
}
FIT_SPLITS = ("train", "validation")  # what Router v2 is fitted on; test is never used for fitting


@dataclass
class Collected:
    """Every request with a usable row from every model, keyed by model identity
    ("<vendor>:<model_id>"); per-request arrays are (n,), per-answer arrays (n, m)."""

    item_ids: list[str]
    clusters: np.ndarray
    splits: np.ndarray
    tasks: np.ndarray
    models: list[str]
    lineups: dict[str, dict[str, str]]  # outcomes file -> {tier: model key} during that round
    X: np.ndarray  # baseline router features (the frozen v3 input)
    XQ: np.ndarray  # Router v2 features
    quality: np.ndarray
    calib_y: np.ndarray  # automatic score (what live calibration sees), NaN where none
    in_pool: np.ndarray  # (n,) would be in the calibration bank
    failed: np.ndarray
    tok_in: np.ndarray
    tok_out: np.ndarray
    measured_s: np.ndarray
    est_in: np.ndarray
    est_out: np.ndarray
    complexity: np.ndarray
    has_document: np.ndarray
    dropped: int = 0
    groups: np.ndarray | None = None  # (n,) one of GROUPS


GROUPS = ("documents", "hard documents", "general", "hard")


def group_of(item: dict) -> str:
    """documents: QASPER; hard documents: QuALITY, FinQA; general: MMLU, ARC, GSM8K, Dolly;
    hard: MATH-500, MMLU-Pro, HumanEval, MBPP."""
    category = item.get("category") or ""
    if category.startswith("hard_doc_"):
        return "hard documents"
    if category.startswith("hard_"):
        return "hard"
    return "general" if category.startswith("general_") else "documents"


def load_collected(runs, items: dict[str, dict], embedding_dim: int, judges=None,
                   cfg: PolicyConfig | None = None) -> Collected:
    """runs: [(outcomes file, [judgement files])], as for train_router_v2.py."""
    caps = (cfg or PolicyConfig()).output_caps
    per_item: dict[str, dict[str, dict]] = {}
    lineups: dict[str, dict[str, str]] = {}
    for outcomes_path, judgement_paths in runs:
        grades = T.judge_scores(judgement_paths, judges)
        lineup = lineups.setdefault(outcomes_path, {})
        for r in T.load_jsonl(outcomes_path):
            item = items.get(r["item_id"])
            qf, feats = r.get("qf"), r.get("features") or []
            if (item is None or not r.get("vendor") or not r.get("model_id") or r.get("status") == "abstained"
                    or qf is None or len(qf) != len(qfeatures.NAMES) or len(feats) < embedding_dim):
                continue
            key = f"{r['vendor']}:{r['model_id']}"
            if r.get("tier"):
                lineup[r["tier"]] = key
            kind = T.item_kind(item)
            failed = r.get("status") in T.FAILED
            auto = None
            if kind in BANK_KINDS:
                auto = 0.0 if failed else score_item(T.scoring_item(item, kind), r.get("answer", ""))
            if failed:
                y = 0.0
            elif kind in T.AUTO_KINDS:
                y = auto
            else:
                g = grades.get((r["item_id"], r["model"]))
                if not g:
                    continue
                y = float(np.mean(list(g.values())))
            task = r.get("task") or item.get("task", "chat")
            info = r.get("info") or {}
            per_item.setdefault(r["item_id"], {})[key] = {
                "y": float(y), "auto": auto, "failed": failed, "kind": kind, "task": task,
                "xq": list(qf) + (list(feats[-embedding_dim:]) if embedding_dim else []), "x": list(feats),
                "tok_in": r.get("in_tokens", 0) or 0, "tok_out": r.get("out_tokens", 0) or 0,
                "measured_s": (r.get("measured_latency_ms") or r.get("latency_ms") or 0.0) / 1000,
                "est_in": info.get("in_tokens", r.get("in_tokens", 0)) or 0,
                "est_out": max(caps.get(task, caps.get("chat", 1024)) // 2, 1),
                "complexity": info.get("complexity", 0.0), "has_document": bool(info.get("has_document")),
            }
    models = sorted({m for by in per_item.values() for m in by})
    ids = sorted(i for i, by in per_item.items() if all(m in by for m in models))
    n, m = len(ids), len(models)

    def mat(field, nan_none=False):
        vals = [[per_item[i][k][field] for k in models] for i in ids]
        if nan_none:
            vals = [[np.nan if v is None else v for v in row] for row in vals]
        return np.array(vals, dtype=float).reshape(n, m)

    first = [per_item[i][models[0]] for i in ids]
    return Collected(
        item_ids=ids,
        clusters=np.array([items[i].get("doc_id") or i for i in ids]),
        splits=np.array([items[i]["split"] for i in ids]),
        tasks=np.array([f["task"] for f in first]),
        models=models,
        lineups={k: v for k, v in lineups.items() if v},
        X=np.array([f["x"] for f in first], dtype=float),
        XQ=np.array([f["xq"] for f in first], dtype=float),
        quality=mat("y"), calib_y=mat("auto", nan_none=True),
        in_pool=np.array([items[i]["split"] == "validation" and per_item[i][models[0]]["kind"] in BANK_KINDS
                          and items[i].get("mode") != "full_text" for i in ids], dtype=bool),
        failed=mat("failed").astype(bool), tok_in=mat("tok_in"), tok_out=mat("tok_out"),
        measured_s=mat("measured_s"),
        est_in=np.array([f["est_in"] for f in first], dtype=float),
        est_out=np.array([f["est_out"] for f in first], dtype=float),
        complexity=np.array([f["complexity"] for f in first], dtype=float),
        has_document=np.array([f["has_document"] for f in first], dtype=bool),
        dropped=len(per_item) - n,
        groups=np.array([group_of(items[i]) for i in ids]),
    )


def tier_economics(col: Collected, j: int, tier: str, rows: np.ndarray):
    """Cost, estimated cost and latency (s) of model column j if it sat in `tier`."""
    p_in, p_out, sim = TIER_PRICES[tier]
    cost = (col.tok_in[rows, j] * p_in + col.tok_out[rows, j] * p_out) / 1e6
    est = (col.est_in[rows] * p_in + col.est_out[rows] * p_out) / 1e6
    if sim:
        lat = sim["base_s"] + col.tok_in[rows, j] / sim["prefill_tps"] + col.tok_out[rows, j] / sim["decode_tps"]
    else:
        lat = col.measured_s[rows, j]
    return cost, est, lat


def scenario(col: Collected, lineup: dict[str, str], splits=None) -> tuple[A.OutcomeTable, dict[str, str]]:
    """An OutcomeTable for one lineup {tier: model key}, columns named by tier slot (the
    names the learners store weights under). Returns the table and {slot: model key}."""
    order = [t for t in TIER_ORDER if t in lineup]
    idx = [col.models.index(lineup[t]) for t in order]
    if isinstance(splits, str):
        splits = (splits,)
    rows = np.flatnonzero(np.isin(col.splits, splits)) if splits else np.arange(len(col.item_ids))
    econ = [tier_economics(col, j, t, rows) for j, t in zip(idx, order)]
    table = A.OutcomeTable(
        item_ids=[col.item_ids[i] for i in rows], doc_ids=col.clusters[rows], splits=col.splits[rows],
        tasks=col.tasks[rows], models=[SLOT[t] for t in order], tiers={SLOT[t]: t for t in order},
        is_local={SLOT[t]: t == "local" for t in order}, X=col.X[rows],
        quality=col.quality[np.ix_(rows, idx)],
        cost=np.column_stack([e[0] for e in econ]), est_cost=np.column_stack([e[1] for e in econ]),
        latency=np.column_stack([e[2] for e in econ]), failed=col.failed[np.ix_(rows, idx)],
        in_tokens=col.est_in[rows].astype(int), complexity=col.complexity[rows], has_document=col.has_document[rows],
    )
    return table, {SLOT[t]: lineup[t] for t in order}


def choose_v2(t: A.OutcomeTable, xq: np.ndarray, qm: QueryModel, cards: dict[str, ModelCard],
              keys: dict[str, str], cfg: PolicyConfig, latency_s: np.ndarray) -> np.ndarray:
    """The live CalibratedPolicy on every request of the table."""
    policy = CalibratedPolicy()
    by_slot = {slot: (cards[key], "calibrated") for slot, key in keys.items()}
    out = []
    for i in range(len(t)):
        cands = [Candidate(m, t.tiers[m], t.is_local[m], float(t.est_cost[i, a]), float(latency_s[a]), keys[m])
                 for a, m in enumerate(t.models)]
        out.append(t.index(policy.select(xq[i], cands, qm, by_slot, cfg).arm))
    return np.array(out, dtype=int)


def paired(t: A.OutcomeTable, a: np.ndarray, b: np.ndarray, cfg: PolicyConfig, n_boot: int = 2000) -> dict:
    """Policy a minus policy b on the same requests: reward and quality, 95% CI clustered by paper."""
    R = A.reward_matrix(t, cfg)
    q = np.where(t.failed, 0.0, t.quality)
    dr = A.cluster_bootstrap(A._take(R, a) - A._take(R, b), t.doc_ids, n_boot)
    dq = A.cluster_bootstrap(A._take(q, a) - A._take(q, b), t.doc_ids, n_boot)
    return {"reward_diff": dr[0], "reward_ci": [dr[1], dr[2]], "quality_diff": dq[0], "quality_ci": [dq[1], dq[2]]}


def remap_frozen(export: dict) -> ArmSet:
    """A frozen router export (artifacts/frozen_router_v*.json) with its arms renamed to
    this evaluation's slot names by tier, as import_frozen_router.py does."""
    tiers = export.get("tiers") or {}
    state = dict(export["arms"])
    state["arms"] = {SLOT[tiers[name]]: arm for name, arm in state["arms"].items() if tiers.get(name) in SLOT}
    return ArmSet.from_json(state)


# ---------------------------------------------------------------------------- E1

FLOORS = (0.0, 0.3, 0.4, 0.5, 0.6)


def choose_floor(col: Collected, lineup: dict[str, str], qm: QueryModel, cards: dict[str, ModelCard],
                 cfg: PolicyConfig, lat: np.ndarray) -> tuple[float, dict[str, float]]:
    """The quality floor with the highest mean reward on the validation split (never test).
    The cards were fitted on train + validation, so this is in-sample for them; it picks
    one number, which keeps the optimism small, and the test split stays untouched."""
    val, keys = scenario(col, lineup, "validation")
    xq = col.XQ[col.splits == "validation"]
    R = A.reward_matrix(val, cfg)
    rewards = {}
    for f in FLOORS:
        ch = choose_v2(val, xq, qm, cards, keys, cfg.model_copy(update={"quality_floor": f}), lat)
        rewards[f"{f:.2f}"] = float(A._take(R, ch).mean())
    best = max(rewards, key=lambda k: (rewards[k], -abs(float(k) - cfg.quality_floor)))
    return float(best), rewards



def e1(col: Collected, lineup: dict[str, str], qm: QueryModel, cards: dict[str, ModelCard], cfg: PolicyConfig,
       server_arms: ArmSet | None = None, n_boot: int = 2000) -> dict:
    test, keys = scenario(col, lineup, "test")
    fit, _ = scenario(col, lineup, FIT_SPLITS)
    lat = A.mean_latency(fit)
    xq = col.XQ[col.splits == "test"]
    choices = {f"only {t} ({lineup[t]})": A.choose_fixed(test, SLOT[t]) for t in lineup}
    choices["oracle (upper bound)"] = A.choose_oracle(test, cfg)
    choices["rules"] = A.choose_rules(test, lat)
    server = "baseline: frozen v3 weights from the server"
    if server_arms is not None and server_arms.d == test.X.shape[1] and set(server_arms.arms) >= set(test.models):
        choices[server] = A.choose_frozen(test, server_arms, cfg, lat)
    retrained = "baseline: per-tier ridge retrained on this data"
    choices[retrained] = A.choose_frozen(test, A.fit_arms(fit, cfg), cfg, lat)
    for floor in (0.0, cfg.quality_floor):
        c = cfg.model_copy(update={"quality_floor": floor})
        choices[f"router v2, quality floor {floor:.2f}"] = choose_v2(test, xq, qm, cards, keys, c, lat)
    floor, val_rewards = choose_floor(col, lineup, qm, cards, cfg, lat)
    choices["router v2, floor chosen on validation"] = choose_v2(
        test, xq, qm, cards, keys, cfg.model_copy(update={"quality_floor": floor}), lat)
    strong = SLOT["strong"] if "strong" in lineup else test.models[-1]
    out = {"lineup": lineup, "n_test": len(test), "clusters": int(len(np.unique(test.doc_ids))),
           "floor_chosen": floor, "floor_validation_reward": val_rewards, "policies": {}}
    for name, ch in choices.items():
        row = A.summarise(test, ch, cfg)
        row["vs_strong"] = A.compare_to_baseline(test, ch, strong, n_boot)
        if name.startswith("router v2"):
            row["vs_baseline"] = {"baseline": retrained, **paired(test, ch, choices[retrained], cfg, n_boot)}
            if server in choices:
                row["vs_server_baseline"] = paired(test, ch, choices[server], cfg, n_boot)
        row["by_group"] = by_group(test, ch, col.groups[col.splits == "test"] if col.groups is not None else None)
        out["policies"][name] = row
    return out


def by_group(t: A.OutcomeTable, choices: np.ndarray, groups) -> dict:
    """Quality and tier shares per question type (GROUPS)."""
    if groups is None:
        return {}
    q = np.where(A._take(t.failed, choices), 0.0, A._take(t.quality, choices))
    out = {}
    for g in GROUPS:
        m = groups == g
        if m.any():
            out[g] = {"n": int(m.sum()), "quality": float(q[m].mean()),
                      "share": {name: float((choices[m] == i).mean()) for i, name in enumerate(t.models)}}
    return out


# ------------------------------------------------------------------------ E2, E3


def held_out_query_model(col: Collected, held_out: str | None, names: list[str], k: int, l2: float, steps: int):
    """The query model and cards fitted without one model (it plays the never-seen model)."""
    rows = np.isin(col.splits, FIT_SPLITS)
    X, ids, y = [], [], []
    for j, m in enumerate(col.models):
        if m == held_out:
            continue
        X.append(col.XQ[rows])
        ids += [m] * int(rows.sum())
        y.append(col.quality[rows, j])
    return fit_query_model(np.vstack(X), ids, np.concatenate(y), names, k=k, l2=l2, steps=steps)


def calibration_pool(col: Collected, model: str) -> tuple[np.ndarray, np.ndarray]:
    """The calibration bank's questions (validation split) with the model's automatic scores."""
    j = col.models.index(model)
    pool = col.in_pool & ~np.isnan(col.calib_y[:, j])
    return col.XQ[pool], col.calib_y[pool, j]


def calibrated_card(qm: QueryModel, X_pool, y_pool, n: int, informative: bool = True, seed: int = 0) -> ModelCard:
    n = min(n, len(y_pool))
    if informative:
        card, _ = calibrate(qm, X_pool, lambda idx: y_pool[idx], X_pool, max_items=n, min_items=n, tolerance=0.0)
        return card
    pick = np.random.default_rng(seed).choice(len(y_pool), n, replace=False)
    return ModelCard.prior(qm).update(qm, X_pool[pick], y_pool[pick])


def full_card(col: Collected, qm: QueryModel, model: str) -> ModelCard:
    j, rows = col.models.index(model), np.isin(col.splits, FIT_SPLITS)
    return ModelCard.prior(qm).update(qm, col.XQ[rows], col.quality[rows, j])


def e2(col: Collected, old: dict[str, str], tier: str, incoming: str, cfg: PolicyConfig, names: list[str],
       k: int, l2: float, steps: int, ns=(20, 40, 60), n_boot: int = 2000) -> dict:
    """The `tier` of lineup `old` gets the `incoming` model, which the router never saw."""
    new = {**old, tier: incoming}
    outgoing = old[tier]
    test, keys = scenario(col, new, "test")
    fit_new, _ = scenario(col, new, FIT_SPLITS)
    fit_old, _ = scenario(col, old, FIT_SPLITS)
    lat = A.mean_latency(fit_new)  # the live latency estimate converges within a few requests
    xq = col.XQ[col.splits == "test"]
    qm, cards = held_out_query_model(col, incoming, names, k, l2, steps)
    known = {key: cards[key] for key in new.values() if key in cards}
    inherited = "baseline: inherited per-tier weights (old lineup)"
    choices = {"oracle (upper bound)": A.choose_oracle(test, cfg)}
    choices.update({f"only {t}": A.choose_fixed(test, SLOT[t]) for t in new})
    choices[inherited] = A.choose_frozen(test, A.fit_arms(fit_old, cfg), cfg, lat)
    choices["baseline: full retrain on the new model"] = A.choose_frozen(test, A.fit_arms(fit_new, cfg), cfg, lat)
    if outgoing in cards:
        choices["v2: old model's card"] = choose_v2(test, xq, qm, {**known, incoming: cards[outgoing]}, keys, cfg, lat)
    choices["v2: cold start (prior)"] = choose_v2(test, xq, qm, {**known, incoming: ModelCard.prior(qm)}, keys, cfg, lat)
    X_pool, y_pool = calibration_pool(col, incoming)
    for n in ns:
        if n > len(y_pool):
            continue
        card = calibrated_card(qm, X_pool, y_pool, n)
        choices[f"v2: calibrated, {n} questions"] = choose_v2(test, xq, qm, {**known, incoming: card}, keys, cfg, lat)
    choices["v2: full refit"] = choose_v2(test, xq, qm, {**known, incoming: full_card(col, qm, incoming)}, keys, cfg, lat)
    out = {"lineup": new, "tier": tier, "incoming": incoming, "outgoing": outgoing,
           "calibration_pool": int(len(y_pool)), "n_test": len(test), "policies": {}}
    for name, ch in choices.items():
        row = A.summarise(test, ch, cfg)
        if name.startswith(("v2", "baseline: full")):
            row["vs_inherited"] = paired(test, ch, choices[inherited], cfg, n_boot)
        out["policies"][name] = row
    return out


def e3(col: Collected, names: list[str], k: int, l2: float, steps: int, ns=(5, 10, 20, 40, 60, 100),
       seeds: int = 5) -> dict:
    """Each model held out in turn: test Brier score of its card against n calibration questions."""
    test = col.splits == "test"
    out = {}
    for model in col.models:
        j = col.models.index(model)
        qm, _ = held_out_query_model(col, model, names, k, l2, steps)
        X_pool, y_pool = calibration_pool(col, model)
        y_test = col.quality[test, j]

        def brier(card):
            return float(np.mean((card.predict(qm, col.XQ[test])[0] - y_test) ** 2))

        curve = {"pool": int(len(y_pool)), "prior": brier(ModelCard.prior(qm)),
                 "full_refit": brier(full_card(col, qm, model)), "n": {}}
        for n in ns:
            if n > len(y_pool):
                continue
            curve["n"][str(n)] = {
                "informative": brier(calibrated_card(qm, X_pool, y_pool, n)),
                "random": float(np.mean([brier(calibrated_card(qm, X_pool, y_pool, n, informative=False, seed=s))
                                         for s in range(seeds)])),
            }
        out[model] = curve
    return out


def default_swaps(lineup: dict[str, str], models: list[str]) -> list[tuple[str, str]]:
    """Each tier in turn gets each model that is not in the lineup."""
    unseen = [m for m in models if m not in lineup.values()]
    return [(tier, m) for m in unseen for tier in TIER_ORDER if tier in lineup]


# ------------------------------------------------------------------------ report


def _ci(d: dict | None, key: str = "reward") -> str:
    if not d:
        return ""
    lo, hi = d[f"{key}_ci"]
    mark = " *" if lo > 0 or hi < 0 else ""
    return f"{d[f'{key}_diff']:+.3f} [{lo:+.3f}, {hi:+.3f}]{mark}"


def markdown(report: dict) -> str:
    e = report["e1"]
    lines = [
        "# Router v2 evaluation", "",
        f"Test split: {e['n_test']} requests ({e['clusters']} papers or items), never used for fitting. "
        "Reward = 0.5·quality + 0.3·cost term + 0.2·latency term. The cheap and strong tiers are local models "
        "with simulated cloud prices and latency. Differences are paired (same requests) with 95% intervals "
        "clustered by paper; * marks an interval that excludes 0.", "",
        "## E1: training lineup", "", "Lineup: " + ", ".join(f"{t} = {m}" for t, m in e["lineup"].items()), "",
        "| Policy | Quality | Cost $/req | Saving vs strong | Local share | Reward | Regret | Δ reward vs retrained baseline | Δ quality |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name, p in e["policies"].items():
        vb = p.get("vs_baseline")
        saving = p["vs_strong"]["cost_saving"]
        lines.append(f"| {name} | {p['quality']:.3f} | {p['cost_usd']:.5f} | "
                     f"{'' if saving != saving else f'{saving:.0%}'} | {p['local_share']:.0%} | {p['reward']:.3f} | "
                     f"{p['regret']:.3f} | {_ci(vb)} | {_ci(vb, 'quality')} |")
    groups = [g for g in GROUPS if any(g in p.get("by_group", {}) for p in e["policies"].values())]
    if groups:
        lines += ["", "### E1 by question type (quality; share sent to the strong tier)", "",
                  "| Policy | " + " | ".join(f"{g} (n={next(p['by_group'][g]['n'] for p in e['policies'].values() if g in p.get('by_group', {}))})"
                                       for g in groups) + " |",
                  "|---|" + "---|" * len(groups)]
        for name, p in e["policies"].items():
            cells = []
            for g in groups:
                b = p.get("by_group", {}).get(g)
                cells.append(f"{b['quality']:.3f} ({b['share'].get('strong', 0):.0%})" if b else "")
            lines.append(f"| {name} | " + " | ".join(cells) + " |")
    for sc in report["e2"]:
        lines += ["", f"## E2: {sc['tier']} tier gets {sc['incoming']} (replacing {sc['outgoing']})", "",
                  f"The router never saw {sc['incoming']}. Calibration bank: {sc['calibration_pool']} questions.", "",
                  "| Policy | Quality | Cost $/req | Reward | Regret | Δ reward vs inherited | Δ quality |",
                  "|---|---|---|---|---|---|---|"]
        for name, p in sc["policies"].items():
            vb = p.get("vs_inherited")
            lines.append(f"| {name} | {p['quality']:.3f} | {p['cost_usd']:.5f} | {p['reward']:.3f} | "
                         f"{p['regret']:.3f} | {_ci(vb)} | {_ci(vb, 'quality')} |")
    lines += ["", "## E3: calibration curve", "",
              "Test Brier score of a never-seen model's card (lower is better) after n calibration questions.", ""]
    for model, c in report["e3"].items():
        lines += [f"**{model}**: prior {c['prior']:.4f}, full refit {c['full_refit']:.4f} (bank {c['pool']})", "",
                  "| n | informative | random |", "|---|---|---|"]
        lines += [f"| {n} | {v['informative']:.4f} | {v['random']:.4f} |" for n, v in c["n"].items()]
        lines.append("")
    return "\n".join(lines) + "\n"
