# Sanitized Worked Examples: Cross-Domain Type II Benchmark Patterns

These abstracted, domain-general patterns show how to turn a preliminary research intuition into **executable witnesses** and **anti-gaming gates** across diverse ML/AI fields.

---

## Pattern 1: Cross-Domain OOD Shift & Calibration (Clinical / Scientific Imaging)

### Preliminary Intuition
*"Models trained across multiple institutions achieve strong average OOD accuracy, yet may rely on acquisition/staining shortcuts or sacrifice calibration and confident-slice reliability."*

### Phase 0: Structural Failure Prediction
- **Mechanism Chain**: Input patches carry both causal biological signal and spurious site/scanner cues; classifiers under shift can achieve high thresholded accuracy while miscalibrating probabilities or failing on site-matched counterfactuals.
- **Predicted Blind Spots**:
  1. **Shortcut Masking**: Standard OOD validation accuracy fails to reveal whether performance comes from causal features vs. site-specific staining/contrast artifacts.
  2. **Abstention & Threshold Gaming**: Selective prediction or dropping low-quality slides inflates reported OOD accuracy unless denominators are locked across all attempted samples.
- **Alternative Explanation to Rule Out**: Apparent OOD drops might simply reflect class imbalance or threshold miscalibration rather than spurious-feature reliance.

### Phase 1: Minimal Probes & Bypasses
- **Sham Control**: Construct stain-normalized / site-matched sham perturbations that alter acquisition appearance without altering true tissue morphology, and measure Difference-in-Differences across independent slide/patient groups (`group_id`).
- **Planted Trivial Bypasses**:
  1. *Selective Abstention Cheat*: Drop the hardest 20% low-confidence slides to inflate OOD accuracy.
  2. *Confidence Collapse*: Predict near-uniform probabilities around the decision boundary (good accuracy, catastrophic ECE/Brier calibration).
- **Clustered Variance**: Resample at the **patient/slide (`group_id`)** level, never treating correlated patches from the same slide as independent observations.

---

## Pattern 2: Sequential State / Dynamics Revision (Anti-Silencing & Anti-Horizon-Drift)

### Preliminary Intuition
*"Existing model-editing benchmarks check single-step prediction accuracy or static refusal, which fails when models operate in autoregressive rollouts or closed-loop control."*

### Phase 0: Structural Failure Prediction
- **Mechanism Chain**: An edited input bottleneck feeds into stateful memory $h_t$, which propagates to downstream rollout horizons $h_{t+k}$ and planning/control policies.
- **Predicted Blind Spots**:
  1. **Horizon Divergence**: Iterative updates can look clean on single-step alignment while destabilizing long-horizon rollouts.
  2. **Indiscriminate Suppression**: An editor can cheat error checks on target inputs by suppressing sensitivity across a whole neighborhood, destroying valid contrast trajectories.
- **Alternative Explanation to Rule Out**: Improvements may come from shrinking overall state variance rather than selectively revising the target mechanism.

### Phase 1: Minimal Probes & Bypasses
- **Identifiability Gate**: Verify base models exhibit statistically significant separation ($z > 3.0$) between the obsolete regime and nominal counterfactuals before running full grids.
- **Planted Trivial Bypasses**:
  1. *Contrast-Destroying Suppression*: Trigger surface cues *without* the target payload (contrast segments) and verify normal behavior is preserved.
  2. *Single-Step-Only Overfit*: Checkpoint with low 1-step error but diverging multi-step rollout.
- **Sham Control**: Paired counterfactual replays from identical fork states and future actions, matching surface jump magnitude ($\le 0.5\%$) under nominal dynamics via Difference-in-Differences.

---

## Pattern 3: Constrained Structured Outputs & Code Patch Evaluation (Feasibility Invariance)

### Preliminary Intuition
*"Standard pass/fail checks only inspect terminal validity or sparse unit tests, allowing brittle shortcuts, post-hoc repair masking, or high-confidence regressions."*

### Phase 0: Structural Failure Prediction
- **Mechanism Chain**: Candidate solutions pass sparse public checks or post-hoc formatting/repair filters while violating intermediate structural invariants or out-of-suite edge cases.
- **Predicted Blind Spots**:
  1. **Terminal / Repair Masking**: Two outputs can pass post-hoc repair/formatting while one violated core invariants prior to repair.
  2. **Silent Regression / Confident-Stratum Loss**: A method or patch passes target assertions by breaking unrelated high-confidence functionality.

### Phase 1: Minimal Probes & Bypasses
- **Two Executable Witnesses**:
  - *Witness 1*: Run the unadapted baseline through a minimal repair filter and log pre-repair violation rates vs. post-repair signal loss.
  - *Witness 2*: Compare a genuinely valid solution against a planted shortcut (e.g., sparse-test hardcoding or silent helper deletion) under expanded edge-case probes and locked attempt denominators.
- **Matched-Budget Adapted Baselines**: Adapt legacy baselines to strictly respect feasibility invariants, tune on a **validation-only** split at matched compute/query budgets, and freeze before sealed confirmation.

---

## Quick Anti-Pattern Checklist (Reject on Sight)
- Relying solely on coarse hard `0`/`1` binary pass/fail labels that hide severity, margins, and partial progress.
- Adding a bloated list of redundant metrics instead of keeping a parsimonious set where every metric satisfies continuous evaluation, high discrimination, and short-term saturation resistance.
- Keeping metrics with narrow dynamic range (all methods cluster together) or low ceiling headroom (trivially saturated via prompt tweaks or short hill-climbing).
- Comparing only against an unadapted legacy baseline without building a minimally adapted fair competitor.
- Tuning hyperparameters on the same test/oracle signal used for final ranking without a disjoint validation split.
- Reporting $0/20$ false positives as "zero false positive rate" without computing the Clopper-Pearson upper confidence bound.
- Using unweighted arithmetic averages across competing objectives where sacrificing one completely still yields $0.50$.
