# Contributing to Frontier Bench Explorer

Thank you for your interest in contributing to **Frontier Bench Explorer**. This project aims to keep pre-scaling Type II benchmark methodology sharp, statistically honest, and broadly applicable across ML/AI domains.

---

## 1. Issue-First Policy

To avoid wasted effort on misaligned structural changes, please align before writing large patches:

- **Small Documentation Fixes (Direct PR Allowed)**: Typos, formatting fixes, broken relative links, or minor clarifications under 25 changed lines may be submitted directly via a Pull Request.
- **New Features, Gate Changes, or Workflow Edits (Issue First)**: Before modifying `SKILL.md`, statistical gate thresholds in `references/gates-and-stats.md`, or `scripts/gate_checker.py`, open a GitHub Issue describing:
  1. The concrete scientific failure mode or statistical blind spot you observed;
  2. Why existing gates or references fail to catch it;
  3. The falsifiable criterion or check you propose adding.
  Wait for maintainer discussion/acceptance before opening the PR.
- **New Domain Worked Patterns**: Proposals to add a new cross-domain pattern to `references/worked-examples.md` should likewise start with an Issue outlining the target domain, structural mechanism chain, sham control, and planted trivial bypasses.

---

## 2. Fork & Local Development Workflow

1. **Fork & Clone**: Fork [`samissue-He/frontier-bench-explorer`](https://github.com/samissue-He/frontier-bench-explorer) on GitHub, clone your fork locally, and enter the directory:
   ```bash
   cd frontier-bench-explorer
   ```
2. **Create a feature branch**:
   ```bash
   git checkout -b feat/short-descriptive-name
   ```
3. **Link locally for live agent testing**:
   ```bash
   mkdir -p ~/.agents/skills
   ln -sfn "$(pwd)" ~/.agents/skills/frontier-bench-explorer
   ```
4. **Keep commits focused and atomic**: Separate workflow/documentation edits from `scripts/gate_checker.py` logic changes.

---

## 3. Repository & Engineering Standards

### Skill & Documentation Hygiene
- **`SKILL.md` Conciseness**: Keep `SKILL.md` focused and under 200 lines so it loads cleanly into agent context via progressive disclosure. Place detailed statistical derivations, schemas, and domain examples in `references/`.
- **Bilingual Parity**: Keep `README.md` (English) and `README.zh-CN.md` (Simplified Chinese) synchronized whenever architecture, installation steps, repository layout, or benchmark results change.
- **Zero Placeholders**: Do not merge files containing unfinished `TODO`, `TBD`, or broken links. Every file listed in the repository tree must exist on disk.

### Code & Script Standards
- **Zero External Dependencies**: `scripts/gate_checker.py` must remain pure Python 3.10+ standard library so researchers can run it in any minimal environment without `pip` setup.
- **Deterministic & Reproducible**: Built-in self-tests and sample validations must use fixed seeds and deterministic output formatting.

### Strict Anonymization & Sanitization Rule
- Never commit unpublished manuscript titles, internal project codenames, private workspace paths, or author identities into `SKILL.md`, `references/`, `examples/`, or `evals/`.
- Every contributed pattern must be abstracted to general scientific and statistical mechanisms (e.g., *sequential state dynamics*, *cross-institution OOD calibration*, *patch invariant verification*).

---

## 4. AI-Assisted Contributions

AI coding and research assistants may be used to draft issues, worked patterns, or validator improvements, provided you:
1. Understand every statistical assumption, edge case, and line of code in your PR;
2. Verify all claims and commands directly by running them locally rather than trusting generated summaries;
3. Disclose AI assistance briefly in your Pull Request description if substantial portions were generated.

---

## 5. Pre-PR Verification Checklist

Before submitting a Pull Request, run all local checks from the repository root and confirm every check passes:

```bash
# 1. Run built-in gate checker unit tests
python3 scripts/gate_checker.py --self-test

# 2. Validate the bundled sample pilot evidence end-to-end
python3 scripts/gate_checker.py --input examples/sample_pilot_evidence.json

# 3. Verify SKILL.md stays concise (<200 lines)
wc -l SKILL.md
```

If your PR modifies `SKILL.md`, `references/gates-and-stats.md`, or `scripts/gate_checker.py`, include in your PR description:
- Observed `with_skill` vs. `without_skill` results on at least **one unseen domain** (outside your primary subfield), using anonymous `plan.md` + `report.json` outputs and tool-agnostic scientific criteria;
- Honest disclosure of any remaining limitations or failure modes observed during testing.
