"""Make Router v2 the active router of this gateway (an existing database keeps its saved policy).

    python scripts/activate_router_v2.py            # check, then switch to "calibrated"
    python scripts/activate_router_v2.py --check    # report only, change nothing
    python scripts/activate_router_v2.py --ucb      # "calibrated_ucb": also explores uncertain models
    python scripts/activate_router_v2.py --rules    # switch back to the fixed rules
    python scripts/activate_router_v2.py --llm      # "llm": the router model names the model, Router v2 as fallback

Checks first that artifacts/router_v2.json loads and matches this gateway's features
(embeddings on, the same features.json); otherwise every request would fall back to the
fixed rules, so it refuses. Then lists each tier's model card: "trained" and "calibrated"
cards are ready; an "uncalibrated" model is routed from the prior (an average model) until
the superadmin presses Calibrate in Settings → Models. The change is saved through the
normal policy path and recorded in the policy history as the superadmin.
"""

import argparse
import os
import sys

import _common  # noqa: F401
from sqlalchemy import select

from app.bootstrap import bootstrap
from app.config import get_settings
from app.core.features import get_extractor
from app.core.policy_config import PolicyConfig, load_policy, save_policy
from app.core.routing.router_v2 import (
    STATUS_CALIBRATED, STATUS_TRAINED, artifact_path, card_info, get_router_v2, model_key,
)
from app.db import SessionLocal, create_all
from app.models import ROLE_SUPERADMIN, ModelEntry, User

READY = {STATUS_TRAINED, STATUS_CALIBRATED}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="report only")
    mode.add_argument("--ucb", action="store_true", help="activate calibrated_ucb instead of calibrated")
    mode.add_argument("--rules", action="store_true", help="switch back to the fixed rules")
    mode.add_argument("--llm", action="store_true",
                      help="activate the LLM router (SMARTROUTE_ROUTER_LLM_MODEL on Ollama; Router v2 is its fallback)")
    args = parser.parse_args()

    url = get_settings().database_url
    if url.startswith("sqlite:///") and not os.path.exists(url[len("sqlite:///"):]):
        sys.exit(f"No database at {url}: run this where the gateway runs (backend/ on the server). Nothing was created.")
    create_all()
    with SessionLocal() as db:
        bootstrap(db)
        cfg = load_policy(db)
        print(f"Active router now: {cfg.routing_policy}")
        if args.rules:
            _save(db, cfg, "rules")
            return

        router = get_router_v2()
        if router is None:
            sys.exit(f"No Router v2 at {artifact_path()}. Train it (train_router_v2.py) or copy the committed file.")
        why = router.incompatibility(get_extractor())
        print(f"Router v2 {router.version}: {len(router.qm.names)} features, {len(router.cards)} trained cards")
        if why:
            sys.exit(f"Router v2 cannot run on this gateway: {why}. Nothing was changed.")
        print("  features match this gateway")

        print("\nTier cards:")
        waiting = []
        for m in db.execute(select(ModelEntry).where(ModelEntry.enabled.is_(True)).order_by(ModelEntry.tier)).scalars():
            info = card_info(db, router, model_key(m.vendor, m.model_id))
            print(f"  {m.tier:7} {m.vendor}:{m.model_id:28} {info['status']:13} level {info['level']:+.2f} "
                  f"± {info['level_sd']:.2f}")
            if info["status"] not in READY:
                waiting.append(m.tier)
        if waiting:
            print(f"  Not calibrated yet: {', '.join(waiting)}. They are routed as an average model until "
                  "Calibrate is pressed in Settings → Models (or POST /api/tiers/<tier>/calibrate).")

        print(f"\nReward: C_ref ${cfg.c_ref_usd}, L_ref {cfg.l_ref_s}s, quality floor {cfg.quality_floor}")
        if cfg.c_ref_usd == PolicyConfig.model_fields["c_ref_usd"].default:
            print("  C_ref is still the code default; set it from pilot data (scripts/set_reward_calibration.py), "
                  "or paid tiers look too expensive to choose.")
        if args.check:
            return
        _save(db, cfg, "llm" if args.llm else ("calibrated_ucb" if args.ucb else "calibrated"))


def _save(db, cfg: PolicyConfig, name: str) -> None:
    if cfg.routing_policy == name:
        print(f"\n{name} is already active.")
        return
    actor = db.execute(select(User).where(User.role == ROLE_SUPERADMIN)).scalars().first()
    save_policy(db, cfg.model_copy(update={"routing_policy": name}), actor)
    print(f"\nActive router: {cfg.routing_policy} -> {name} (recorded in the policy history).")


if __name__ == "__main__":
    main()
