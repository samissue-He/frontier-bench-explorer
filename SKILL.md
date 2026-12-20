---
name: frontier-bench-explorer
description: Design, stress-test, and empirically validate Type II scientific ML/AI benchmarks for new, under-explored research scenarios (such as out-of-distribution clinical/scientific shift, code/agent evaluation integrity, calibration, mechanistic probing, robustness, safety, unlearning, or watermarking) where defining a non-gameable verifier and proving a failure mode exists are the core bottlenecks. Use this skill whenever the user wants to create a benchmark from a preliminary research idea, predict where existing models or metrics fail in a new setting, design threat models, adaptive attacks, or counterfactual probes, run pilot experiments to confirm a benchmark hypothesis before scaling, or audit a proposed evaluation protocol for gaming and selection leakage—even if they just say "我想针对新场景造个bench" or "how should I benchmark this new problem". Do NOT use for post-hoc reproducibility packaging of finished papers or simple container task wrappers where grading rules are already trivial.
---

# Frontier Bench Explorer (Type II Benchmark Discovery & Validation)

This skill guides researchers from a **preliminary frontier idea** to an **empirically validated, anti-gaming Type II benchmark**. Unlike Type I tasks (where a known artifact easily yields a deterministic verifier) or post-hoc packaging tools, Type II research benchmarks fail when **either the target phenomenon is too weak to identify** or **the verifier itself can be gamed by trivial/degenerate solutions**.

To earn its keep, this workflow does not produce essays—it produces **two executable witnesses** and **machine-checked pilot gates** before any large-scale dataset build:
1. **Target Failure Witness**: proves a representative baseline actually exhibits the predicted failure under admissible constraints in the target setting (or falsifies the idea early).
2. **Verifier Separation Witness**: proves existing/naive metrics accept or obscure a planted failure/bypass while your proposed verifier cleanly separates that bypass from a matched valid control.

## Outcomes Contract

Every phase transition must end with an explicit status for the artifact:
- **`PASS`** — Execution logs and raw paired observations satisfy all phase gates.
- **`FAIL`** — Evidence disproves the hypothesis, a bypass defeats the verifier, or a sham control reproduces the effect. **Mandatory action**: narrow the claim, redesign the probe/verifier, or pivot.
- **`INCONCLUSIVE`** — Signal is noisy, confidence intervals cross zero/minimum effect, or sample size is underpowered.
- **`UNRUN`** — Required pilot script or witness was not executed (e.g., no compute/model access yet). **Blocks** claiming empirical confirmation; clearly separate *designed protocol* from *verified evidence*.

## Benchmark Metric Design Requirements

Every benchmark metric you define must obey strict design discipline—**you do not need many metrics, but every metric you do include must earn its place**:
1. **No Hard 0/1 Binary Labels Alone**: Do not reduce evaluation to coarse binary `0`/`1` pass/fail labels. Hard binary cutoffs hide partial progress, failure severity, calibration/margin quality, and headroom.
2. **Continuous Evaluation**: Prefer continuous (or fine-grained graded) scoring functions that reflect decision margins, error magnitude, or smooth degradation under stress rather than brittle step-function thresholds.
3. **High Discriminative Power**: Each metric must exhibit a wide, informative dynamic range that cleanly separates strong systems, adapted baselines, weak models, and planted bypasses—avoid metrics where distinct methods cluster in a narrow band.
4. **Short-Term Saturation Resistance**: Metrics must be hard to hill-climb or saturate in the short term via prompt tricks, surface heuristics, post-hoc formatting, or light fine-tuning, preserving real headroom for substantive methodological advances.

> **Parsimony Rule**: Prefer 1–3 sharp, continuous, high-discrimination, saturation-resistant metrics over a sprawling checklist of weak or redundant indicators. If a candidate metric fails any of the requirements above, drop or redesign it before Phase 2.

---

## Workflow

### Phase 0: Structural Vulnerability & Threat Prediction
Before designing datasets or metrics, establish why existing evaluations fail in the new scenario:
1. **Deconstruct the Mechanism Chain**: Trace how inputs propagate to outputs under the new scenario (e.g., multi-step autoregressive coupling, hard structural/schema constraints, post-processing filters, adaptation loops).
2. **Predict Structural Failure Modes**: Formulate **falsifiable hypotheses** stating *where* current methods break and *why* existing metrics miss it (e.g., terminal accuracy hiding intermediate infeasibility, single-step error hiding multi-step drift, indiscriminate suppression masking lack of selectivity).
3. **Define Threat Model & Admissibility Invariants**:
   - **Adversary / Shift Capabilities**: what transformations, budgets, or adaptive actions are permitted (reordering, truncation, repair filters, fine-tuning/relearning, paraphrasing, traffic dilution).
   - **Non-Negotiable Invariants**: hard constraints every valid output must satisfy (e.g., feasibility/schema validity, bounded utility wall, statistical null soundness at target $\alpha$).
4. **Alternative Explanation & Pivot Trigger**: Name the strongest competing explanation (e.g., generic variance shrinkage, prompt/format sensitivity, data mismatch) and state **what empirical result would force you to abandon or pivot** the hypothesis.

### Phase 1: Minimal Probe & Anti-Gaming Design
Before collecting a large benchmark, design minimal probes and **continuous, high-discrimination, saturation-resistant metrics** (avoiding hard `0`/`1`-only labels) to stress-test both the phenomenon and the verifier:
1. **Counterfactual & Sham Controls**: Pair target probes with matched sham/control runs (e.g., identical jump magnitude without the target mechanism, or valid boundary-preserving counterparts) so causal selectivity can be measured directly via difference-in-differences rather than raw averages.
2. **Planted Trivial Bypasses (Red-Teaming Your Own Verifier)**: Construct at least two deliberately degenerate baselines that attempt to game naive metrics:
   - *Suppression / Refusal Bypass* (e.g., silencing outputs or indiscriminately blocking triggers while wrecking downstream utility on high-confidence inputs);
   - *Degenerate Trade-off Bypass* (e.g., violating hard constraints then relying on post-hoc repair, or hitting detectability by destroying utility/readability).
3. **Minimal Adapted Baselines & Locked Budgets**: Never benchmark only unadapted legacy baselines that trivially violate new constraints. Build minimal constraint-aware adaptations and evaluate under **matched tuning, query, and utility-loss budgets**. Keep privileged Oracle runs strictly **diagnostic**, never as a tuned competitor.
4. **Adaptive Attack Probe**: Include at least one verifier-aware adaptive test (e.g., short relearning recovery, targeted scrubbing, latent probing, or threshold evasion) and calibrate it against a deliberately weakened verifier so you know the attack itself actually works.

### Phase 2: Pilot Execution & Hard Gates (A–E)
Write a small pilot script (or scenario adapter for the target codebase/model), execute it on a **validation/pilot split only** (never touch held-out confirmation data), and save raw paired per-unit observations to a JSON record. Run `scripts/gate_checker.py` to evaluate **all 5 Hard Gates** (details and schemas in `references/gates-and-stats.md`):

- **Gate A — Mechanism & Identifiability**: Does the target effect exceed noise floor (predefined minimum meaningful effect + $z$-score/CI check) while the matched sham control does not reproduce it?
- **Gate B — Verifier Discrimination & Denominator Lock**: Do all planted bypasses fail, all valid controls pass, and do denominators include *all* attempts (abstentions, truncations, invalid outputs cannot silently drop)?
- **Gate C — Null Calibration & Clustered Variance**: Is the Clopper-Pearson upper confidence bound on the null false-positive rate within the declared cap? Are intervals computed by resampling at the **independent sampling unit** (conversation/trajectory/group, not correlated steps)?
- **Gate D — Baseline Fairness**: Does the gap persist against constraint-aware adapted baselines under matched budgets?
- **Gate E — Anti-Leakage & Split Isolation**: Are validation/pilot splits strictly disjoint by shared source, template, or trajectory from the future confirmation set?

> **Stop / Pivot Rule**: If Gate A or B fails, **stop scaling immediately**—either the predicted vulnerability is not real in this regime or your verifier is broken. Fix the hypothesis/verifier on fresh pilot slices before proceeding.

### Phase 3: Contract Freeze & Multi-Strata Evaluation Matrix
Once Gates A–E reach `PASS` on pilot/validation data, **freeze the entire benchmark contract** before touching sealed test data:
1. **Freeze Specification**: Lock dataset splits, verifier code, thresholds, validation-sized audit block lengths, strata boundaries, baseline tuning grids, and stopping rules (compute a config/file hash).
2. **Multi-Strata Reporting**: Require stratified breakdown rather than a single aggregate score:
   - *Difficulty / Decision-Margin Strata* (e.g., boundary vs. high-confidence loss share—exposes methods that sacrifice confident inputs);
   - *Operational Degradation Curves* (truncation, traffic dilution, partial screening, format/temperature shifts);
   - *Pareto Trade-off Frontier* (utility vs. target objective across matched budgets).

### Phase 4: Sealed Confirmation
Run the frozen benchmark contract **once** on the held-out confirmation split (`scripts/gate_checker.py` verifies the config hash matches the Phase 3 freeze).
- **No-Peek Rule**: If confirmation reveals a flaw that causes you to alter the verifier, thresholds, generator, or tuning grid, the old confirmation split is spent—you **must draw fresh confirmation data** before claiming final validation.

---

## Bundled Resources
- **`references/gates-and-stats.md`**: Exact definitions of Gates A–E, statistical recipes (clustered resampling, Clopper-Pearson null bounds, validation-only sample-size calibration), denominator-locking rules, and the JSON input schema for `gate_checker.py`. Read this before writing pilot evaluation code.
- **`references/worked-examples.md`**: Sanitized, domain-general worked patterns illustrating how to turn vague ideas into Two Executable Witnesses and avoid classic Type II traps.
- **`scripts/gate_checker.py`**: Stdlib-only Python validator that ingests pilot/confirmation JSON logs and outputs deterministic `PASS` / `FAIL` / `INCONCLUSIVE` / `UNRUN` gate verdicts. Run with `--help` or `--self-test` to inspect schema and behavior.
