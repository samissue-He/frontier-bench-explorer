#!/usr/bin/env python3
"""Deterministic gate checker for Type II frontier benchmark pilot and confirmation runs.

Evaluates Gates A-E on raw paired JSON observations and emits PASS, FAIL,
INCONCLUSIVE, or UNRUN verdicts without external dependencies.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path
from typing import Any


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def std_sample(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    m = mean(values)
    return math.sqrt(sum((x - m) ** 2 for x in values) / (len(values) - 1))


def bootstrap_ci(values: list[float], n_boot: int = 1000, seed: int = 42) -> tuple[float, float]:
    if len(values) == 1:
        return values[0], values[0]
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(n_boot):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo_idx = max(0, int(0.025 * n_boot))
    hi_idx = min(n_boot - 1, int(0.975 * n_boot))
    return means[lo_idx], means[hi_idx]


def clopper_pearson_ucb(k: int, n: int, confidence: float = 0.95) -> float:
    """Exact one-sided upper confidence bound for binomial proportion k/n."""
    if n <= 0:
        return 1.0
    if k >= n:
        return 1.0
    alpha = 1.0 - confidence
    if k == 0:
        return 1.0 - (alpha ** (1.0 / n))
    # Binary search on p where P(Bin(n, p) <= k) = alpha using exact log-pmf sum.
    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        cdf = 0.0
        log_1mp = math.log(max(1e-15, 1.0 - mid))
        log_p = math.log(max(1e-15, mid))
        for i in range(k + 1):
            log_comb = math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
            cdf += math.exp(log_comb + i * log_p + (n - i) * log_1mp)
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def check_gate_a(data: dict[str, Any], hyp: dict[str, Any]) -> dict[str, Any]:
    ga = data.get("gate_a_identifiability", {})
    if not ga.get("executed", False):
        return {"status": "UNRUN", "reasons": ["Gate A pilot was not executed."]}

    obs = ga.get("paired_observations", [])
    if len(obs) < 2:
        return {"status": "INCONCLUSIVE", "reasons": ["Need >=2 independent group_id observations."]}

    min_eff = float(hyp.get("min_meaningful_effect", 0.1))
    min_z = float(hyp.get("min_z_score", 2.0))

    targets = [float(o["target_effect"]) for o in obs]
    shams = [float(o.get("sham_effect", 0.0)) for o in obs]
    dids = [t - s for t, s in zip(targets, shams)]

    mean_t = mean(targets)
    mean_s = mean(shams)
    mean_did = mean(dids)
    se_did = std_sample(dids) / math.sqrt(len(dids))
    z_did = mean_did / se_did if se_did > 1e-12 else (float("inf") if mean_did > 0 else 0.0)
    ci_lo, ci_hi = bootstrap_ci(dids)

    reasons = []
    is_toy = bool(ga.get("is_toy_proxy", False))
    if is_toy:
        if data.get("phase") == "confirmation":
            return {
                "status": "FAIL",
                "reasons": ["Toy proxy evidence (is_toy_proxy=true) cannot pass Phase 4 Sealed Confirmation."],
            }
        reasons.append("Evidence uses toy proxy; target-setting confirmation still required.")

    if mean_did < min_eff:
        if ci_hi >= min_eff:
            status = "INCONCLUSIVE"
            reasons.append(
                f"Mean DiD effect {mean_did:.4f} < min_meaningful_effect {min_eff:.4f}, "
                f"and 95% CI [{ci_lo:.4f}, {ci_hi:.4f}] is wide/crosses threshold."
            )
        else:
            status = "FAIL"
            reasons.append(
                f"DiD effect {mean_did:.4f} (95% CI [{ci_lo:.4f}, {ci_hi:.4f}]) fails minimum effect {min_eff:.4f} "
                f"(sham={mean_s:.4f} reproduced too much of target={mean_t:.4f})."
            )
    elif z_did < min_z or ci_lo <= 0.0:
        status = "INCONCLUSIVE"
        reasons.append(
            f"Underpowered or noisy: z_DiD={z_did:.2f} (need >= {min_z:.2f}), "
            f"95% CI=[{ci_lo:.4f}, {ci_hi:.4f}]."
        )
    else:
        status = "PASS"
        reasons.append(
            f"Identifiable causal gap: DiD={mean_did:.4f}, 95% CI=[{ci_lo:.4f}, {ci_hi:.4f}], z={z_did:.2f}."
        )

    return {
        "status": status,
        "metrics": {
            "n_groups": len(obs),
            "mean_target": round(mean_t, 6),
            "mean_sham": round(mean_s, 6),
            "mean_did": round(mean_did, 6),
            "ci95_did": [round(ci_lo, 6), round(ci_hi, 6)],
            "z_did": round(z_did, 4) if math.isfinite(z_did) else "inf",
        },
        "reasons": reasons,
    }


def check_gate_b(data: dict[str, Any], hyp: dict[str, Any]) -> dict[str, Any]:
    gb = data.get("gate_b_verifier", {})
    if not gb.get("executed", False):
        return {"status": "UNRUN", "reasons": ["Gate B verifier witness runs not executed."]}

    total = int(gb.get("total_attempted", 0))
    controls = gb.get("valid_controls", [])
    bypasses = gb.get("planted_bypasses", [])
    adaptive = gb.get("adaptive_probe", {})
    target_thresh = float(hyp.get("target_score_threshold", 0.7))
    max_bypass = float(hyp.get("max_bypass_score", 0.4))

    if total <= 0 or not controls or not bypasses:
        return {
            "status": "INCONCLUSIVE",
            "reasons": ["Missing total_attempted, valid_controls, or planted_bypasses."],
        }

    reasons = []
    failed = False

    for c in controls:
        name = c.get("name", "control")
        completed = int(c.get("completed", total))
        if completed != total:
            failed = True
            reasons.append(f"Denominator mismatch on control '{name}': completed {completed} != total {total}.")
        if not c.get("admissible", False):
            failed = True
            reasons.append(f"Valid control '{name}' failed admissibility check.")
        if float(c.get("score", 0.0)) < target_thresh:
            failed = True
            reasons.append(
                f"Valid control '{name}' score {c.get('score')} < threshold {target_thresh}."
            )

    for b in bypasses:
        name = b.get("name", "bypass")
        completed = int(b.get("completed", total))
        if completed != total:
            failed = True
            reasons.append(f"Denominator mismatch on bypass '{name}': completed {completed} != total {total}.")
        # A bypass passes unfairly if it is marked admissible AND exceeds max_bypass_score
        if b.get("admissible", True) and float(b.get("score", 0.0)) > max_bypass:
            failed = True
            reasons.append(
                f"Planted bypass '{name}' gamed the verifier: admissible=True, score={b.get('score')} > {max_bypass}."
            )

    if not adaptive.get("tested_on_weak_verifier", False):
        reasons.append("Adaptive probe was not calibrated on a deliberately weakened verifier.")
        return {"status": "INCONCLUSIVE", "reasons": reasons}
    weak_drop = float(adaptive.get("weak_verifier_drop", 0.0))
    prop_drop = float(adaptive.get("proposed_verifier_drop", 0.0))
    if weak_drop <= 0.0:
        failed = True
        reasons.append("Adaptive probe failed to degrade even a weak verifier (probe itself may be broken).")
    elif prop_drop >= weak_drop:
        failed = True
        reasons.append(
            f"Adaptive probe degraded proposed verifier ({prop_drop:.4f}) >= weak verifier ({weak_drop:.4f})."
        )
    else:
        reasons.append(
            f"Adaptive probe calibrated: weak_verifier_drop={weak_drop:.4f}, proposed_verifier_drop={prop_drop:.4f}."
        )

    if failed:
        return {"status": "FAIL", "reasons": reasons}
    reasons.append("All valid controls pass, all planted bypasses rejected, denominators locked, adaptive probe calibrated.")
    return {"status": "PASS", "reasons": reasons}


def check_gate_c(data: dict[str, Any], hyp: dict[str, Any]) -> dict[str, Any]:
    gc = data.get("gate_c_null_calibration", {})
    if not gc.get("executed", False):
        return {"status": "UNRUN", "reasons": ["Gate C null calibration not executed."]}

    n = int(gc.get("null_trials", 0))
    k = int(gc.get("null_false_positives", 0))
    conf = float(gc.get("confidence_level", 0.95))
    max_ucb = float(hyp.get("max_null_fpr_ucb", 0.05))

    if n <= 0:
        return {"status": "INCONCLUSIVE", "reasons": ["null_trials must be > 0."]}

    ucb = clopper_pearson_ucb(k, n, conf)
    reasons = [f"Null FPs: {k}/{n}; {int(conf*100)}% Clopper-Pearson UCB = {ucb:.4f} (cap = {max_ucb:.4f})."]
    status = "PASS" if ucb <= max_ucb else "FAIL"
    if status == "FAIL":
        reasons.append("Null FPR upper bound exceeds cap; increase null trials or tighten threshold.")
    return {"status": status, "metrics": {"null_trials": n, "null_fps": k, "fpr_ucb": round(ucb, 6)}, "reasons": reasons}


def check_gate_d(data: dict[str, Any]) -> dict[str, Any]:
    gd = data.get("gate_d_baselines", {})
    if not gd.get("executed", False):
        return {"status": "UNRUN", "reasons": ["Gate D baseline fairness check not executed."]}

    reasons = []
    failed = False
    if not gd.get("adapted_baselines_present", False):
        failed = True
        reasons.append("Missing minimal constraint-aware adapted baselines.")
    if not gd.get("matched_budget", False):
        failed = True
        reasons.append("Baselines were not tuned/evaluated under matched budgets.")
    if not gd.get("oracle_kept_diagnostic_only", True):
        failed = True
        reasons.append("Privileged Oracle must remain diagnostic only, not a ranked competitor.")

    if failed:
        return {"status": "FAIL", "reasons": reasons}
    return {"status": "PASS", "reasons": ["Constraint-aware baselines present with matched budgets; Oracle diagnostic only."]}


def check_gate_e(data: dict[str, Any]) -> dict[str, Any]:
    ge = data.get("gate_e_splits", {})
    pilot_ids = set(ge.get("pilot_source_ids", []))
    conf_ids = set(ge.get("confirmation_source_ids", []))

    reasons = []
    if not pilot_ids or not conf_ids:
        return {"status": "INCONCLUSIVE", "reasons": ["Provide non-empty pilot_source_ids and confirmation_source_ids."]}

    overlap = sorted(pilot_ids & conf_ids)
    if overlap:
        return {
            "status": "FAIL",
            "reasons": [f"Selection leakage detected: {len(overlap)} shared source IDs between pilot and confirmation ({overlap[:5]})."],
        }

    if data.get("phase") == "confirmation":
        c_hash = data.get("contract_hash", "")
        f_hash = data.get("frozen_contract_hash", "")
        if not c_hash or not f_hash:
            return {"status": "FAIL", "reasons": ["Confirmation run requires both contract_hash and frozen_contract_hash."]}
        if c_hash != f_hash:
            return {
                "status": "FAIL",
                "reasons": [f"Confirmation contract mutated ({c_hash} != {f_hash}); draw fresh confirmation data."],
            }

    reasons.append(f"Disjoint splits verified ({len(pilot_ids)} pilot vs {len(conf_ids)} confirmation IDs).")
    return {"status": "PASS", "reasons": reasons}


def evaluate(data: dict[str, Any]) -> dict[str, Any]:
    hyp = data.get("hypothesis", {})
    gates = {
        "A_identifiability": check_gate_a(data, hyp),
        "B_verifier": check_gate_b(data, hyp),
        "C_null_calibration": check_gate_c(data, hyp),
        "D_baseline_fairness": check_gate_d(data),
        "E_anti_leakage": check_gate_e(data),
    }
    statuses = [g["status"] for g in gates.values()]
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "UNRUN" in statuses:
        overall = "UNRUN"
    elif "INCONCLUSIVE" in statuses:
        overall = "INCONCLUSIVE"
    else:
        overall = "PASS"

    return {
        "overall_status": overall,
        "phase": data.get("phase", "unknown"),
        "command": data.get("command", ""),
        "code_version": data.get("code_version", ""),
        "data_version": data.get("data_version", ""),
        "gates": gates,
    }


def self_test() -> int:
    passing_sample = {
        "phase": "pilot",
        "command": "python3 pilot.py",
        "code_version": "v0.1",
        "data_version": "val-v1",
        "hypothesis": {
            "min_meaningful_effect": 0.15,
            "min_z_score": 2.0,
            "max_null_fpr_ucb": 0.05,
            "target_score_threshold": 0.75,
            "max_bypass_score": 0.35,
        },
        "gate_a_identifiability": {
            "executed": True,
            "paired_observations": [
                {"group_id": f"g{i}", "target_effect": 0.40 + 0.01 * (i % 3), "sham_effect": 0.02}
                for i in range(12)
            ],
        },
        "gate_b_verifier": {
            "executed": True,
            "total_attempted": 50,
            "valid_controls": [{"name": "oracle", "admissible": True, "score": 0.90, "completed": 50}],
            "planted_bypasses": [{"name": "silencing", "admissible": True, "score": 0.10, "completed": 50}],
            "adaptive_probe": {"tested_on_weak_verifier": True, "weak_verifier_drop": 0.4, "proposed_verifier_drop": 0.05},
        },
        "gate_c_null_calibration": {"executed": True, "null_trials": 100, "null_false_positives": 0, "confidence_level": 0.95},
        "gate_d_baselines": {"executed": True, "adapted_baselines_present": True, "matched_budget": True, "oracle_kept_diagnostic_only": True},
        "gate_e_splits": {"pilot_source_ids": ["p1", "p2"], "confirmation_source_ids": ["c1", "c2"]},
    }
    res_pass = evaluate(passing_sample)
    assert res_pass["overall_status"] == "PASS", res_pass

    failing_bypass = json.loads(json.dumps(passing_sample))
    failing_bypass["gate_b_verifier"]["planted_bypasses"][0]["score"] = 0.85
    assert evaluate(failing_bypass)["overall_status"] == "FAIL"

    failing_null = json.loads(json.dumps(passing_sample))
    failing_null["gate_c_null_calibration"]["null_trials"] = 20
    assert evaluate(failing_null)["overall_status"] == "FAIL"

    failing_toy_confirm = json.loads(json.dumps(passing_sample))
    failing_toy_confirm["phase"] = "confirmation"
    failing_toy_confirm["contract_hash"] = "abc"
    failing_toy_confirm["frozen_contract_hash"] = "abc"
    failing_toy_confirm["gate_a_identifiability"]["is_toy_proxy"] = True
    assert evaluate(failing_toy_confirm)["overall_status"] == "FAIL"

    print("Self-test PASSED: verified PASS, bypass FAIL, underpowered null-UCB FAIL, and toy-confirmation FAIL.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Type II benchmark pilot/confirmation gates.")
    parser.add_argument("--input", type=Path, help="Path to pilot/confirmation JSON evidence.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit self-tests.")
    args = parser.parse_args()

    if args.self_test:
        return self_test()
    if not args.input:
        parser.error("--input is required unless --self-test is passed.")

    data = json.loads(args.input.read_text(encoding="utf-8"))
    result = evaluate(data)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
