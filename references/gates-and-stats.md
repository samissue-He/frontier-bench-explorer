# Gates, Statistical Recipes, and Evidence Schema

Read this reference before implementing pilot verification scripts or running `scripts/gate_checker.py`.

## Table of Contents
1. [The 5 Hard Gates (A–E)](#the-5-hard-gates-ae)
2. [Benchmark Metric Design Standards](#benchmark-metric-design-standards)
3. [Statistical Recipes](#statistical-recipes)
4. [Denominator-Locking Rules](#denominator-locking-rules)
5. [JSON Evidence Schema for `gate_checker.py`](#json-evidence-schema-for-gate_checkerpy)

---

## The 5 Hard Gates (A–E)

| Gate | Requirement | `FAIL` Trigger | `INCONCLUSIVE` / `UNRUN` Trigger |
| :--- | :--- | :--- | :--- |
| **A · Mechanism & Identifiability** | Target effect exists cleanly above noise and sham controls. | Sham/matched control reproduces the effect; target effect direction is wrong; or a planted strong signal fails identifiability ($z < z_{\min}$ or effect $<$ minimum meaningful threshold). | Confidence interval crosses the minimum meaningful effect threshold, or pilot was not executed (`UNRUN`). |
| **B · Verifier Discrimination** | Verifier catches planted bypasses, accepts valid controls, and adaptive probe works on a weak verifier. | Any planted Trivial Bypass achieves passing verifier score; any matched valid control fails admissibility; or adaptive probe shows zero degradation even on a deliberately weakened verifier. | Missing bypass/control witness runs (`UNRUN` or partial witness coverage). |
| **C · Null Calibration & Variance** | Null false-positive rate (FPR) upper bound is within cap; uncertainty respects clustering. | Clopper-Pearson upper bound at 95% confidence exceeds `max_null_fpr_ucb` (note: $0/20$ null FPs has a one-sided 95% UCB of $\approx 0.139$, so 20 trials cannot certify a $1\%$ cap!). | Too few independent groups/seeds to bound effect variance within practical precision. |
| **D · Baseline Fairness** | Comparisons include minimal constraint-aware adaptations under matched budgets. | Claimed superiority relies only on unconstrained legacy baselines that trivially break feasibility, or budgets (queries, tuning grid points, utility loss) are mismatched without explicit trade-off framing. | Adapted baseline grid incomplete. |
| **E · Selection Leakage & Freeze** | Validation/pilot data is disjoint from confirmation data by shared source/trajectory/template; confirmation runs against a frozen contract hash. | Any overlap in source IDs/trajectories between pilot and confirmation splits; or confirmation config hash differs from the Phase 3 frozen hash (meaning confirmation peeked and mutated the design). | Missing split manifest or freeze hash when claiming Phase 4 confirmation. |

---

## Benchmark Metric Design Standards

You do **not** need to define a large number of metrics, but **every metric you declare** must satisfy all four standards below:

1. **Avoid Hard `0`/`1` Binary Labels Alone**: Binary pass/fail indicators collapse partial progress, failure severity, and boundary risk into a step function. Use hard binary constraints only for **non-negotiable admissibility invariants** (e.g., schema/safety violations that disqualify or penalize a unit), not as the sole quality score.
2. **Continuous Evaluation**: Define continuous (or fine-grained graded) scoring functions—such as proper scoring rules, calibrated margins, distance/drift curves, or graded partial-credit rubrics—so small improvements and gradual degradations are observable without threshold cliff artifacts.
3. **High Discriminative Power**: Verify on pilot data that the metric spans a meaningful dynamic range across tiers (weak baseline vs. adapted baseline vs. strong model vs. planted bypass) rather than compressing distinct systems into a tight band where rankings flip under sampling noise.
4. **Short-Term Saturation Resistance**: Stress-test whether simple prompt engineering, surface heuristics, post-hoc formatting, or minimal tuning can quickly push the metric near its ceiling. A benchmark metric that saturates rapidly loses research signal; ensure substantial, genuine headroom remains.

---

## Statistical Recipes

### 1. Clustered / Group-Level Resampling (Never Resample Correlated Steps)
In sequential rollouts, multi-turn dialogues, or multi-node structured decisions, individual steps/tokens/nodes within the same trajectory or group are correlated.
- **Rule**: Define the **independent unit ID** (`group_id` — e.g., dialogue, trajectory, document, or problem instance) first.
- Compute per-group summary scores (or paired differences $d_g = s_{\text{target}, g} - s_{\text{control}, g}$), then bootstrap/jackknife across `group_id`s (and across training seeds where applicable).
- Never report step-level $p$-values treating $N_{\text{steps}}$ as independent samples when correlation structure is within-trajectory.

### 2. Null False-Positive Upper Bound (Clopper-Pearson)
Observing $0$ false positives in $n$ independent null trials does **not** prove $\mathrm{FPR} \le \alpha$ if $n$ is small.
- One-sided $(1-\gamma)$ exact binomial upper bound when $k=0$ false positives occur in $n$ independent null trials:
  $$\mathrm{UCB}_{1-\gamma}(0, n) = 1 - \gamma^{1/n}$$
- For $\gamma = 0.05$: $n=20 \implies \mathrm{UCB} \approx 0.139$; $n=300 \implies \mathrm{UCB} \approx 0.010$; $n=500 \implies \mathrm{UCB} \approx 0.006$.
- Always size null calibration trials $n$ to match the FPR claim you intend to defend, or explicitly state the certified upper bound.

### 3. Validation-Only Sample/Block Sizing
When an evaluation requires aggregating evidence over a block of $G^*$ units (e.g., to reach power $1-\beta$ at significance level $\alpha$):
- Estimate mean signal and clustered standard error (e.g., via delete-one-group jackknife) **strictly on the validation split**.
- Subtract one conservative SE (or lower CI) before inverting the power formula, add a safety margin (e.g., $1.25\times$), and **freeze $G^*$** before opening the test split.

### 4. Difference-in-Differences (DiD) for Causal Selectivity
When a perturbation or intervention could improve metrics generically (e.g., shrinking variance or shifting baseline bias):
- Construct a **matched sham/control** sharing the surface artifact (e.g., same state jump magnitude, same token budget, same length) without the target mechanism.
- Evaluate $\Delta_{\text{DiD}} = (\text{Error}_{\text{before}} - \text{Error}_{\text{after}})_{\text{target}} - (\text{Error}_{\text{before}} - \text{Error}_{\text{after}})_{\text{sham}}$ per paired `group_id`.

---

## Denominator-Locking Rules

Benchmark inflation frequently happens when methods silently drop hard cases:
1. **Total Attempt Denominator**: Pass rates, utility, and detection power must divide by `total_attempted_units` (including abstentions, timeouts, schema-invalid outputs, and truncated cases), never only by `valid_completed_units`.
2. **Track Invalid/Abstained Rates Explicitly**: Report `admissibility_violation_rate` and `abstention_rate` alongside the primary objective.
3. **Harmonic / Worst-Stratum Guard**: When balancing two competing objectives (e.g., retention vs. erasure, or boundary vs. confident strata), use a clipped harmonic mean or joint Pareto threshold rather than an unweighted arithmetic mean that rewards sacrificing one side completely.

---

## JSON Evidence Schema for `gate_checker.py`

Save pilot or confirmation evidence in JSON matching this structure and run:
```bash
python3 scripts/gate_checker.py --input pilot_evidence.json
```

```json
{
  "phase": "pilot",
  "command": "python3 run_pilot.py --split val --seed 1",
  "code_version": "git-sha-or-tag",
  "data_version": "dataset-v1-val",
  "contract_hash": "optional-sha256-for-phase4-confirmation",
  "frozen_contract_hash": "optional-sha256-from-phase3",
  "hypothesis": {
    "min_meaningful_effect": 0.15,
    "min_z_score": 3.0,
    "max_null_fpr_ucb": 0.05,
    "target_score_threshold": 0.70,
    "max_bypass_score": 0.40
  },
  "gate_a_identifiability": {
    "executed": true,
    "is_toy_proxy": false,
    "paired_observations": [
      {"group_id": "g1", "target_effect": 0.42, "sham_effect": 0.03},
      {"group_id": "g2", "target_effect": 0.39, "sham_effect": -0.01}
    ]
  },
  "gate_b_verifier": {
    "executed": true,
    "total_attempted": 100,
    "valid_controls": [
      {"name": "clean_oracle_control", "admissible": true, "score": 0.91, "completed": 100}
    ],
    "planted_bypasses": [
      {"name": "indiscriminate_suppression", "admissible": true, "score": 0.18, "completed": 100},
      {"name": "schema_repair_cheat", "admissible": false, "score": 0.12, "completed": 100}
    ],
    "adaptive_probe": {
      "tested_on_weak_verifier": true,
      "weak_verifier_drop": 0.45,
      "proposed_verifier_drop": 0.06
    }
  },
  "gate_c_null_calibration": {
    "executed": true,
    "null_trials": 100,
    "null_false_positives": 0,
    "confidence_level": 0.95
  },
  "gate_d_baselines": {
    "executed": true,
    "adapted_baselines_present": true,
    "matched_budget": true,
    "oracle_kept_diagnostic_only": true
  },
  "gate_e_splits": {
    "pilot_source_ids": ["s1", "s2"],
    "confirmation_source_ids": ["s3", "s4"]
  }
}
```
