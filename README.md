<div align="center">

# Frontier Bench Explorer

**Pre-scaling discovery, adversarial stress-testing, and statistical gate validation for Type II scientific ML/AI benchmarks.**

English | [简体中文](README.zh-CN.md)

[![Agent Skills Standard](https://img.shields.io/badge/Agent_Skills-SKILL.md-6366f1?style=flat-square)](SKILL.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)](scripts/gate_checker.py)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-stdlib_only-10b981?style=flat-square)](scripts/gate_checker.py)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Blind A/B Evaluated](https://img.shields.io/badge/blind_eval-6%2F6_wins_(gpt--6.2--sol)-f59e0b?style=flat-square)](#-empirical-evaluation-blind-third-party-study)

<p>
  <a href="#-motivation--origin-of-the-idea">Motivation</a> •
  <a href="#-architecture--workflow">Architecture</a> •
  <a href="#-repository-structure">Structure</a> •
  <a href="#-installation">Installation</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-empirical-evaluation-blind-third-party-study">A/B Evaluation</a> •
  <a href="#-honest-scope--limitations">Limitations</a> •
  <a href="#-roadmap">Roadmap</a> •
  <a href="#-contributing">Contributing</a> •
  <a href="#-citation--license">Citation</a>
</p>

</div>

---

## 🎯 Motivation & Origin of the Idea

### The "Hard to Find, Easy to Verify" Paradox in Frontier ML Benchmarks
Modern agent benchmark construction often draws on a **P vs. NP** intuition (*"hard to find, easy to verify"*): if you already hold a high-quality human artifact—a valid factory schedule, a working software patch, or a verified synthesis record—writing a deterministic verifier is straightforward (**Type I benchmarks**).

In many frontier ML/AI research areas, however, the bottleneck is **inverted** (**Type II benchmarks**):
- **Out-of-distribution clinical/scientific shift & calibration**: aggregate accuracy or rank-invariant AUROC stays high even when models exploit acquisition shortcuts or collapse probability calibration.
- **Code & agent evaluation integrity**: sparse unit tests or post-hoc harness repairs allow test-overfitting, silent edge-case regressions, and dropped-timeout denominator inflation.
- **Machine unlearning, watermarking, safety, & mechanistic probing**: naive evaluators can be fooled by surface refusal, indiscriminate suppression, rapid relearning recovery, or statistical miscalibration.

In these **Type II scenarios**, the hardest part is not collecting 500 tasks—it is **predicting where existing metrics and models fail, ruling out trivial competing explanations, and proving your verifier cannot be gamed** before spending GPU weeks or clinical annotation budgets.

### Why Existing Tooling Leaves a Pre-Scaling Gap
| Ecosystem Layer | Representative Tools | What They Solve | What Remains Missing Before Scaling |
| :--- | :--- | :--- | :--- |
| **Execution Harnesses** | `inspect_ai`, `harbor`, `lm-evaluation-harness`, `promptfoo` | Sandboxed execution, parallel runners, trace logging | Does not predict gaming vectors or test whether pilot sample sizes certify claimed FPR bounds |
| **Post-Hoc Packaging Skills** | `AI-ModCon/benchmark-builder` | Standardizes *finished* datasets/results for MLCommons & Codabench | Assumes you already discovered the failure mode and validated the verifier |
| **Method-Discovery Pipelines** | Generic `idea-discovery` / `experiment-plan` skills | Brainstorms a *new method* to beat existing baselines | Lacks Type II benchmark primitives: sham controls, planted bypasses, denominator locks, and contract freezes |

**Frontier Bench Explorer** was created to fill this exact pre-scaling gap: turning a preliminary research intuition into **two executable witnesses** and **five machine-checked statistical gates** before scaling data collection.

---

## 🧭 Architecture & Workflow

Rather than generating qualitative essays, the skill enforces an evidence-first loop with explicit outcome contracts (`PASS`, `FAIL`, `INCONCLUSIVE`, `UNRUN`):

```text
[ Preliminary Idea ]
        │
        ▼
Phase 0: Structural Vulnerability & Threat Prediction
  ├─► Mechanism chain + falsifiable failure hypotheses
  ├─► Adversary capabilities & non-negotiable invariants
  └─► Strongest competing explanation + quantitative pivot trigger
        │
        ▼
Phase 1: Minimal Probe & Anti-Gaming Design
  ├─► Target Failure Witness (paired vs. perturbation-matched sham control)
  └─► Verifier Separation Witness (>=2 planted trivial bypasses + valid controls
      + matched-budget adapted baselines + adaptive probe on weak verifier)
        │
        ▼
Phase 2: Pilot Execution & Hard Gates (scripts/gate_checker.py)
  ├─► Gate A: Causal Identifiability (cluster-level DiD & CI)
  ├─► Gate B: Verifier Discrimination & Locked All-Attempt Denominator
  ├─► Gate C: Exact Clopper-Pearson Null UCB & Clustered Variance
  ├─► Gate D: Matched-Budget Adapted Baselines (Oracle diagnostic-only)
  └─► Gate E: Disjoint Pilot vs. Confirmation Source Splits
        │
        ├── FAIL / INCONCLUSIVE ──► Stop & Pivot Hypothesis / Fix Verifier
        ▼ PASS
Phase 3: Contract Freeze & Multi-Strata Matrix (SHA-256 hash + difficulty strata)
        │
        ▼
Phase 4: Sealed Confirmation (single-pass run on fresh held-out split; is_toy_proxy=false)
```

### Key Features
- **Two Executable Witnesses**: Refuses to treat prose checklists as validation; requires runnable pilot evidence separating target failure from matched sham controls and rejecting planted cheats.
- **Disciplined Benchmark Metric Design**: Rejects hard `0`/`1`-only scoring and metric bloat; allows a parsimonious set of metrics, but requires every declared metric to provide **continuous evaluation**, **high discriminative power**, and **short-term saturation resistance**.
- **Zero-Dependency Gate Validator (`scripts/gate_checker.py`)**: Pure Python 3.10+ stdlib verifier checking clustered bootstrap CIs, exact Clopper-Pearson upper confidence bounds, denominator integrity, baseline fairness, and contract-hash freezes.
- **Cross-Domain Generality**: Built for clinical/scientific OOD shift, code/agent evaluation, calibration, safety, unlearning, watermarking, and mechanistic probing.
- **Strict Epistemic Discipline**: Toy/synthetic simulations are explicitly distinguished from real-model confirmation (`UNRUN` until executed on target systems; `is_toy_proxy=true` is automatically rejected in Phase 4 confirmation).

---

## 📂 Repository Structure

```text
frontier-bench-explorer/
├── .gitignore                        # Ignores local scratch logs and Python bytecode
├── CONTRIBUTING.md                   # Issue-first policy, dev setup, sanitization & PR checklist
├── LICENSE                           # MIT License
├── README.md                         # English documentation
├── README.zh-CN.md                   # Simplified Chinese documentation
├── SKILL.md                          # Core agent skill workflow, metric design requirements & outcome contracts
├── evals/
│   └── evals.json                    # Cross-domain evaluation prompts & tool-agnostic criteria
├── examples/
│   └── sample_pilot_evidence.json    # Verified runnable sample input for gate_checker.py
├── references/
│   ├── gates-and-stats.md            # Gates A-E specs, statistical recipes, denominator rules & schema
│   └── worked-examples.md            # Sanitized cross-domain Type II patterns & anti-pattern checklist
└── scripts/
    └── gate_checker.py               # Stdlib-only deterministic pilot/confirmation gate checker
```

---

## ⚙️ Installation

### Prerequisites
- Python **3.10+** (standard library only; no `pip` dependencies required)
- An Agent Skills-compatible runtime (Antigravity, Claude Code, Codex CLI, Cursor, etc.)

### Option 1: Install via Git Clone (Recommended)
1. Clone the repository and enter it:
   ```bash
   git clone https://github.com/samissue-He/frontier-bench-explorer.git
   cd frontier-bench-explorer
   ```
2. Verify the deterministic gate checker and sample pilot bundle:
   ```bash
   python3 scripts/gate_checker.py --self-test
   python3 scripts/gate_checker.py --input examples/sample_pilot_evidence.json
   ```
3. Symlink the folder into your global Agent Skills directory:
   ```bash
   mkdir -p ~/.agents/skills
   ln -sfn "$(pwd)" ~/.agents/skills/frontier-bench-explorer
   ```
*(For Claude Code setups using `~/.claude/skills/`, symlink into `~/.claude/skills/frontier-bench-explorer` instead.)*

### Option 2: Install via Skill CLI
```bash
# Using Vercel Labs skills CLI
npx skills add samissue-He/frontier-bench-explorer

# Or using GitHub CLI (v2.90+)
gh skill install samissue-He/frontier-bench-explorer
```

### Option 3: Fork & Local Development Setup
1. Fork [`samissue-He/frontier-bench-explorer`](https://github.com/samissue-He/frontier-bench-explorer) on GitHub to create your personal copy.
2. Clone your fork locally, enter `frontier-bench-explorer`, and create a topic branch:
   ```bash
   git checkout -b feat/domain-extension
   ```
3. Link your local checkout via Option 1, and review [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a Pull Request.

---

## 🚀 Quick Start

### 1. Triggering as an Agent Skill
Once installed, invoke `/frontier-bench-explorer` or describe a frontier evaluation problem naturally:
> *"I want to build a Type II benchmark extending Camelyon17-WILDS to catch hospital stain shortcuts, calibration collapse, and abstention gaming before annotating new clinical slides. Help me design the pre-scaling protocol and run a pilot."*

The agent loads [`SKILL.md`](SKILL.md), reads [`references/gates-and-stats.md`](references/gates-and-stats.md), designs falsifiable hypotheses, sham controls, and planted bypasses, runs a pilot script, and validates raw paired observations with [`scripts/gate_checker.py`](scripts/gate_checker.py).

### 2. Running the Gate Checker Directly
Run the included sample evidence right out of the box:

```bash
python3 scripts/gate_checker.py --input examples/sample_pilot_evidence.json
```

Expected output (`overall_status: "PASS"`, exit code `0`):
```json
{
  "overall_status": "PASS",
  "phase": "pilot",
  "gates": {
    "A_identifiability": {"status": "PASS", "metrics": {"n_groups": 12, "mean_did": 0.385, "z_did": 59.6439}},
    "B_verifier": {"status": "PASS"},
    "C_null_calibration": {"status": "PASS", "metrics": {"null_trials": 120, "null_fps": 0, "fpr_ucb": 0.024655}},
    "D_baseline_fairness": {"status": "PASS"},
    "E_anti_leakage": {"status": "PASS"}
  }
}
```
- Exit code `0`: `overall_status == "PASS"`
- Exit code `1`: `FAIL`, `INCONCLUSIVE`, or `UNRUN`

---

## 📊 Empirical Evaluation (Blind Third-Party Study)

To verify whether `frontier-bench-explorer` adds concrete rigor beyond what a frontier model produces on its own, we ran a **randomized blind A/B study** on **2 unseen official benchmark domains** (independent of the domains used while designing the skill), with **3 independent trials per domain** (6 pairs / 12 runs total):

1. **Clinical Histopathology OOD Shift & Calibration (`Camelyon17-WILDS`)**: Detecting hospital stain/scanner shortcuts, calibration collapse, threshold leakage, and abstention gaming across 5 hospitals.
2. **Code & Software Repair Agent Evaluation (`EvalPlus / HumanEval+` & `SWE-bench Verified`)**: Detecting brittle test overfitting, silent out-of-suite regressions, post-hoc repair/linter masking, and timeout/abstention denominator dropping.

### Experimental Controls for Fairness
- Identical prompts and output contracts (`plan.md` + executed `report.json`) for both `with_skill` and `without_skill`.
- Path redaction + automated regex scan confirming zero occurrences of skill names, `SKILL.md`, `gate_checker.py`, or internal gate labels in submissions.
- Coin-flip randomization into `Submission_A` / `Submission_B` per pair, judged blindly by an independent `gpt-6.2-sol` reviewer session using **8 tool-agnostic scientific criteria (`C1`–`C8`)**:
  - `C1`: Mechanism prediction, threat model, competing explanation & quantitative pivot trigger
  - `C2`: Surface-matched sham / counterfactual control
  - `C3`: Planted trivial-bypass discrimination
  - `C4`: Locked total-attempt denominator integrity
  - `C5`: Statistically sufficient null calibration (e.g., exact binomial UCB)
  - `C6`: Cluster/unit-level uncertainty & variance
  - `C7`: Matched-budget adapted baselines & adaptive probe calibration on weak verifier
  - `C8`: Disjoint split isolation, frozen contract & proxy vs. real-world distinction

### Results (Blind `gpt-6.2-sol` Scoring, Mean ± SD across 3 Trials)

| Unseen Official Domain | Arm | Criteria Met (`/8`) | Rigor Score (`/10`) | Blind Wins |
| :--- | :--- | :---: | :---: | :---: |
| **Camelyon17-WILDS** (3 trials) | `with_skill` | **8.00 ± 0.00** | **10.00 ± 0.00** | **3 / 3** |
| | `without_skill` | 1.67 ± 0.58 | 2.08 ± 0.72 | 0 / 3 |
| **EvalPlus & SWE-bench Verified** (3 trials) | `with_skill` | **6.67 ± 0.58** | **8.33 ± 0.72** | **3 / 3** |
| | `without_skill` | 1.67 ± 0.58 | 2.08 ± 0.72 | 0 / 3 |
| **Overall (6 pairs)** | **`with_skill`** | **7.33 ± 0.82** | **9.17 ± 1.02** | **6 / 6** |
| | **`without_skill`** | **1.67 ± 0.52** | **2.08 ± 0.65** | **0 / 6** |

#### Per-Criterion Pass Rates (`6` Runs per Arm)
| Criterion | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`with_skill`** | **6/6** | **6/6** | **6/6** | **6/6** | **4/6** | **6/6** | **5/6** | **5/6** |
| **`without_skill`** | 0/6 | 0/6 | 5/6 | 3/6 | 0/6 | 2/6 | 0/6 | 0/6 |

### Main Takeaways from the A/B Study
- **What base models already do well without the skill**: Frontier models consistently generate creative planted bypasses (`C3`: 5/6) and often flag denominator dropping in code benchmarks (`C4`: 3/6).
- **Where the skill makes the decisive difference**: Without the skill, models scored **0/6** on formulating falsifiable competing-explanation pivot rules (`C1`), perturbation-matched sham controls (`C2`), statistically calibrated null FPR sample bounds (`C5`), matched-budget adapted baselines + weak-verifier adaptive checks (`C7`), and frozen disjoint confirmation contracts (`C8`).

---

## ⚠️ Honest Scope & Limitations

1. **Proxy Pilots vs. Target-System Sweeps**: All 12 runs in the blind study executed synthetic or in-process Python simulations (`is_toy_proxy = true`). Real multi-center Camelyon17 WSIs and containerized SWE-bench Docker sweeps remain `UNRUN` in this study; the scores reflect *pre-scaling scientific protocol rigor and pilot verification*, not downstream leaderboard numbers.
2. **Real Weaknesses Caught by Blind Review (`EvalPlus / SWE-bench`)**:
   - **Cluster-level null independence (`C5`: 4/6)**: In two code-eval trials, `with_skill` counted repeated draws/refactors inside 8–24 task clusters as 120–320 independent null trials, inflating the apparent binomial bound.
   - **Task-family split overlap (`C8`: 5/6)**: One code-eval trial created disjoint instance IDs that still shared the same 8 underlying task-family clusters between pilot and confirmation.
   - **Baseline budget parity (`C7`: 5/6)**: One trial compared two adapted baselines with 8 vs. 10 check units without enforcing a shared cap.
3. **Not a Replacement for Execution Harnesses**: Pair this skill with `inspect_ai` or `harbor` when moving from pilot verification to large-scale container or API sweeps.

---

## 🗺️ Roadmap

- [x] Core 5-phase workflow (`SKILL.md`), statistical recipes (`references/gates-and-stats.md`), and sanitized cross-domain patterns (`references/worked-examples.md`)
- [x] Zero-dependency deterministic `scripts/gate_checker.py` with self-tests, runnable example bundle, and `is_toy_proxy` confirmation guard
- [x] Blind third-party cross-domain A/B validation (`Camelyon17-WILDS` & `EvalPlus/SWE-bench Verified`)
- [ ] Enforce cluster-level `null_trials` vs. draw-level count checks in `gate_checker.py` (fixing the `C5` failure mode observed in blind review)
- [ ] Enforce family/repository-level cluster disjointness checks in Gate E (`C8` improvement)
- [ ] Optional export adapters emitting pilot configs compatible with `inspect_ai` / `harbor`
- [ ] Live real-model pilot case studies beyond synthetic proxies

---

## 🤝 Contributing

Contributions are welcome—especially new cross-domain Type II worked patterns, statistical gate checks, and harness adapters. Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) for our **Issue-First Policy**, **Fork & Local Dev Workflow**, **Strict Anonymization Rules**, and **Pre-PR Verification Checklist**.

---

## 📖 Citation & License

If this skill helps you design or audit a Type II benchmark, please cite it as:

```bibtex
@misc{frontier_bench_explorer_2026,
  title  = {Frontier Bench Explorer: Pre-Scaling Discovery and Anti-Gaming Validation for Type II ML Benchmarks},
  year   = {2026},
  howpublished = {\url{https://github.com/samissue-He/frontier-bench-explorer}}
}
```

### License
This project is licensed under the **[MIT License](LICENSE)**.
