"""Router v2 evaluation E1–E3 on the TEST split, from the collected answers (CPU only).

    python scripts/evaluate_router_v2.py \
        --run data/outcomes_r1.jsonl data/judgements_r1.jsonl \
        --run data/outcomes_r2.jsonl data/judgements_r2.jsonl \
        --workload data/workload.jsonl data/general.jsonl

E1 uses the lineup of the first --run (the tiers during that round) unless --lineup is
given; E2 gives each tier, in turn, every model outside that lineup, which the router
must never have seen (its query model is refitted without it). Needs artifacts/router_v2.json
(train_router_v2.py) and, for the server comparison, artifacts/frozen_router_v3.json.

Writes data/router_v2_eval.json and data/router_v2_eval.md. The reward settings
(weights, C_ref, L_ref) are those stored with the baseline weights, so both routers are
scored the same way.
"""

import argparse
import json
import os
import sys
import time

import _common  # noqa: F401

from app.config import get_settings
from app.core.policy_config import PolicyConfig, RewardWeights
from app.core.routing.router_v2 import RouterV2
from app.evaluation import router_v2_eval as E
from app.evaluation import router_v2_training as T


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", nargs="+", action="append", required=True, metavar="FILE",
                        help="an outcomes file followed by its judgement files; repeat per round")
    parser.add_argument("--workload", nargs="+", required=True)
    parser.add_argument("--judges", nargs="*", default=None, help="judge models to average (default: all)")
    artifacts = get_settings().artifacts_dir
    parser.add_argument("--router", default=os.path.join(artifacts, "router_v2.json"))
    parser.add_argument("--baseline", default=os.path.join(artifacts, "frozen_router_v3.json"))
    parser.add_argument("--lineup", nargs="*", default=None, metavar="TIER=MODEL_KEY",
                        help="e.g. local=ollama:gpt-oss:20b cheap=ollama:qwen3.5:9b strong=ollama:phi4:14b")
    parser.add_argument("--n-boot", type=int, default=2000)
    parser.add_argument("--steps", type=int, default=None, help="query-model refit steps (default: as trained)")
    parser.add_argument("--skip-e3", action="store_true")
    parser.add_argument("--out", default=_common.data_path("router_v2_eval.json"))
    args = parser.parse_args()
    t0 = time.time()
    if hasattr(sys.stdout, "reconfigure"):  # the report has Δ and ·; a Windows console is cp1252
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    with open(args.router, encoding="utf-8") as fh:
        router = RouterV2.from_json(json.load(fh))
    baseline_export, server_arms = None, None
    if args.baseline and os.path.exists(args.baseline):
        with open(args.baseline, encoding="utf-8") as fh:
            baseline_export = json.load(fh)
        server_arms = E.remap_frozen(baseline_export)
    reward = (baseline_export or {}).get("reward") or {}
    cfg = PolicyConfig(
        weights=RewardWeights(**reward.get("weights", {})), c_ref_usd=reward.get("c_ref_usd", 0.0075),
        l_ref_s=reward.get("l_ref_s", 10.0), ridge_lambda=reward.get("ridge_lambda", 1.0),
        reward_mode=reward.get("mode", "split"),
    )

    items = {it["item_id"]: it for path in args.workload for it in T.load_jsonl(path)}
    runs = [(r[0], r[1:]) for r in args.run]
    col = E.load_collected(runs, items, router.embedding_dim, args.judges, cfg)
    if col.XQ.shape[1] != len(router.qm.names):
        raise SystemExit(f"Feature mismatch: the router expects {len(router.qm.names)} features, "
                         f"the outcomes give {col.XQ.shape[1]}.")
    lineup = dict(kv.split("=", 1) for kv in args.lineup) if args.lineup else col.lineups[runs[0][0]]
    missing = [m for m in lineup.values() if m not in col.models]
    if missing:
        raise SystemExit(f"{missing} have no complete answers; models with answers: {col.models}")
    unknown = [m for m in col.models if m not in router.cards]
    if unknown:
        print(f"Note: the trained router has no card for {unknown}.")
    print(f"{len(col.item_ids)} requests with an answer from all of {col.models} "
          f"({col.dropped} left out); test split {int((col.splits == 'test').sum())}")
    print(f"E1 lineup: {lineup}; reward C_ref ${cfg.c_ref_usd} L_ref {cfg.l_ref_s}s, floor {cfg.quality_floor}")

    k = int(router.qm.meta.get("k", router.qm.k))
    l2 = float(router.qm.meta.get("l2", 1e-2))
    steps = args.steps or int(router.qm.meta.get("steps", 3000))
    names = list(router.qm.names)
    report = {"router_version": router.version, "lineup": lineup, "models": col.models,
              "reward": {"weights": cfg.weights.model_dump(), "c_ref_usd": cfg.c_ref_usd, "l_ref_s": cfg.l_ref_s,
                         "quality_floor": cfg.quality_floor}}
    print("E1 ...", flush=True)
    report["e1"] = E.e1(col, lineup, router.qm, router.cards, cfg, server_arms, args.n_boot)
    report["e2"] = []
    for tier, incoming in E.default_swaps(lineup, col.models):
        print(f"E2: {tier} <- {incoming} ...", flush=True)
        report["e2"].append(E.e2(col, lineup, tier, incoming, cfg, names, k, l2, steps, n_boot=args.n_boot))
    report["e3"] = {}
    if not args.skip_e3:
        print("E3 ...", flush=True)
        report["e3"] = E.e3(col, names, k, l2, steps)

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    md = os.path.splitext(args.out)[0] + ".md"
    with open(md, "w", encoding="utf-8") as fh:
        fh.write(E.markdown(report))
    print("\n" + E.markdown(report))
    print(f"Wrote {args.out} and {md} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
