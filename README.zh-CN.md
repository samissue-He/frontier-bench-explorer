<div align="center">

# Frontier Bench Explorer（前沿基准探索器）

**面向 Type II 科研型 ML/AI Benchmark 的扩量前漏洞预判、对抗压测与统计门禁验证 Skill。**

[English](README.md) | 简体中文

[![Agent Skills Standard](https://img.shields.io/badge/Agent_Skills-SKILL.md-6366f1?style=flat-square)](SKILL.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)](scripts/gate_checker.py)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-stdlib_only-10b981?style=flat-square)](scripts/gate_checker.py)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Blind A/B Evaluated](https://img.shields.io/badge/blind_eval-6%2F6_wins_(gpt--6.2--sol)-f59e0b?style=flat-square)](#-盲审-ab-实测结论)

<p>
  <a href="#-项目动机与-idea-由来">项目动机</a> •
  <a href="#-系统架构与工作流">核心架构</a> •
  <a href="#-仓库目录结构">目录结构</a> •
  <a href="#-安装指南">安装方式</a> •
  <a href="#-快速开始">快速开始</a> •
  <a href="#-盲审-ab-实测结论">A/B 实测</a> •
  <a href="#-适用边界与诚实局限">局限性</a> •
  <a href="#-开发路线图">路线图</a> •
  <a href="#-参与贡献">贡献指南</a> •
  <a href="#-引用与协议">引用</a>
</p>

</div>

---

## 🎯 项目动机与 Idea 由来

### 前沿科研 Benchmark 中的“P vs NP 倒挂”困境
在工程或 CLI 工作流评测中（**Type I 基准**），“Hard to find, easy to verify”的 P vs NP 直觉非常有效：只要你手里已经有一份人类高质量产物（例如正确排产表、已修复的代码补丁、合规配置），就能很容易写出确定性 Verifier。

但在许多前沿 ML/AI 科研场景中，瓶颈刚好**倒挂**（**Type II 基准**）：
- **临床/科学分布外（OOD）偏移与校准**：模型可能靠医院染色/扫描仪捷径或牺牲概率校准拿到很高的平均准确率与秩不变 AUROC；
- **代码与 Agent 评估防作弊**：稀疏单元测试或测试后处理掩盖了测试集过拟合、套件外边界回归，以及丢弃超时/弃权样本导致的 `pass@1` 分母虚高；
- **机器遗忘（Unlearning）、水印（Watermarking）、安全与机理探测**：简单评测很容易被表面拒答、无差别抑制、重学习微调唤醒或统计失校准蒙混过关。

在这类 **Type II 场景** 下，真正难的从来不是收集 500 道题，而是**在投入大量算力和标注成本之前，先预判现有模型和旧指标会在哪里失效、排除平凡替代解释，并证明你的 Verifier 自己不会被作弊手段骗过**。

### 为什么现有生态工具解决不了这一步？
| 工具层级 | 代表项目 | 解决的问题 | 扩量前依然缺失的一环 |
| :--- | :--- | :--- | :--- |
| **评测执行底座** | `inspect_ai`, `harbor`, `lm-evaluation-harness`, `promptfoo` | 容器沙盒隔离、并发调度、轨迹日志采集 | 不会帮你预判机制漏洞，也不会验证你的 Pilot 样本量是否足以支撑所宣称的零误报上界 |
| **事后规范化打包工具** | `AI-ModCon/benchmark-builder` | 把*已有*数据集与结果按 MLCommons 规范整理并打包 Codabench | 假设你已经做完了实验探索、已经找出了漏洞并验证了指标 |
| **通用方法论文流** | 常见 `idea-discovery` / `experiment-plan` Skill | 围绕“提出新方法打败基线”做调研和实验规划 | 缺少 Type II 基准专用原语：Sham 对照、刻意植入的作弊 Bypass、分母锁定与确认集冻结 |

**Frontier Bench Explorer** 正是为了补上这缺失的“扩量前探索期”：把科研人员脑海里一个初步的漏洞直觉，强制转化为**两个可执行见证（Two Executable Witnesses）**与 **5 道机检统计门禁**。

---

## 🧭 系统架构与工作流

本 Skill 不接受空泛的文字方案，要求每个阶段产出的成果必须带有明确状态契约（`PASS` / `FAIL` / `INCONCLUSIVE` / `UNRUN`）：

```text
[ 初步科研 Idea / 新场景直觉 ]
        │
        ▼
Phase 0: 结构性漏洞与威胁预判
  ├─► 拆解机制传播链条，提出可证伪失效假设
  ├─► 明确威胁模型与不可违背的合法性不变量
  └─► 列出最强竞争替代解释 + 定量 Pivot 推翻触发条件
        │
        ▼
Phase 1: 最小探针与反作弊设计
  ├─► 目标失效见证（配对扰动幅度的 Sham 对照组）
  └─► Verifier 区分见证（>=2 个刻意植入的平凡作弊 Bypass + 有效对照
      + 同预算约束感知适配基线 + 在弱 Verifier 上先校准的自适应探针）
        │
        ▼
Phase 2: Pilot 证实实验与硬门禁检查 (scripts/gate_checker.py)
  ├─► Gate A: 因果可辨识度（独立聚类单元上的 DiD 与置信区间）
  ├─► Gate B: Verifier 区分度与全量尝试分母锁定
  ├─► Gate C: Clopper-Pearson 精确零误报上界与聚类方差
  ├─► Gate D: 同预算适配基线公平对比（Oracle 仅作诊断参考）
  └─► Gate E: Pilot 与确认集的来源完全隔离（防泄漏）
        │
        ├── FAIL / INCONCLUSIVE ──► 立即停止扩量，Pivot 假设或修补 Verifier
        ▼ PASS
Phase 3: 契约冻结与多维分层矩阵（锁定配置 SHA-256 哈希 + 难易/高置信分层报告）
        │
        ▼
Phase 4: 封闭确认（在未触碰的确认集上单次运行，强制要求 is_toy_proxy=false）
```

### 核心特性
- **双可执行见证机制**：拒绝“只写文档不验证”；要求代码实跑同时证明“目标机制缺陷确实显著存在”与“新 Verifier 能挡住旧指标放过的作弊解”。
- **严格的 Benchmark 指标设计要求**：拒绝只用硬标签 `0`/`1` 打分和堆砌冗余指标；可以不设很多指标，但一旦设立，每一项都必须满足**连续性评估**、**区分度大**、**短时间内难刷高**三大要求。
- **零依赖确定性校验器 (`scripts/gate_checker.py`)**：仅依赖 Python 3.10+ 标准库，自动计算聚类 Bootstrap CI、Clopper-Pearson 零误报上界、分母一致性与契约哈希一致性。
- **跨领域通用设计**：适用于临床/科学 OOD 偏移、代码/Agent 评测完整性、概率校准、安全对齐、机器遗忘、水印与机理探测。
- **严格的学术诚实底线**：清晰区分仿真代理验证与真实目标系统验证（真实实验未跑前强制标为 `UNRUN`；Phase 4 确认阶段传入 `is_toy_proxy=true` 会直接判定 `FAIL`）。

---

## 📂 仓库目录结构

```text
frontier-bench-explorer/
├── .gitignore                        # 忽略本地工作日志与 Python 字节码缓存
├── CONTRIBUTING.md                   # Issue 先行规范、Fork 开发流、脱敏铁律与 PR 检查清单
├── LICENSE                           # MIT 开源协议
├── README.md                         # 英文主文档
├── README.zh-CN.md                   # 简体中文文档（本文件）
├── SKILL.md                          # Skill 主工作流、Benchmark 指标设计要求与结果状态契约
├── evals/
│   └── evals.json                    # 跨领域评测题目与工具无关的科研质量标准
├── examples/
│   └── sample_pilot_evidence.json    # 可直接运行的 gate_checker.py 示例输入
├── references/
│   ├── gates-and-stats.md            # Gates A-E 细则、统计公式、分母锁定规范与 JSON Schema
│   └── worked-examples.md            # 脱敏的跨领域 Type II 模式范例与反模式清单
└── scripts/
    └── gate_checker.py               # 零依赖确定性 Pilot/Confirmation 门禁校验脚本
```

---

## ⚙️ 安装指南

### 环境前置要求
- Python **3.10+**（`gate_checker.py` 仅使用标准库，无需额外 `pip` 包）
- 支持 Agent Skills 规范的客户端或命令行工具（Antigravity、Claude Code、Codex CLI、Cursor 等）

### 方式一：Git Clone 本地安装（推荐）
1. 克隆仓库并进入 `frontier-bench-explorer` 目录：
   ```bash
   git clone https://github.com/samissue-He/frontier-bench-explorer.git
   cd frontier-bench-explorer
   ```
2. 运行内置自测与示例校验，确认校验器工作正常：
   ```bash
   python3 scripts/gate_checker.py --self-test
   python3 scripts/gate_checker.py --input examples/sample_pilot_evidence.json
   ```
3. 软链接到全局 Agent Skills 目录：
   ```bash
   mkdir -p ~/.agents/skills
   ln -sfn "$(pwd)" ~/.agents/skills/frontier-bench-explorer
   ```
   *（如果你只使用 Claude Code 的 `~/.claude/skills/` 目录，将目标路径替换为 `~/.claude/skills/frontier-bench-explorer` 即可。）*

### 方式二：通过 Skill CLI 一键安装
```bash
# 使用 Vercel Labs skills CLI
npx skills add samissue-He/frontier-bench-explorer

# 或使用 GitHub CLI (v2.90+)
gh skill install samissue-He/frontier-bench-explorer
```

### 方式三：Fork 并参与二次开发
1. 在 GitHub 上 Fork [`samissue-He/frontier-bench-explorer`](https://github.com/samissue-He/frontier-bench-explorer) 到你自己的账号。
2. 将你的 Fork 克隆到本地并进入 `frontier-bench-explorer` 目录，创建开发分支：
   ```bash
   git checkout -b feat/domain-extension
   ```
3. 按方式一软链接本地开发目录，提交 PR 前请仔细阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

---

## 🚀 快速开始

### 1. 作为 Agent Skill 调用
安装后，直接向你的 Coding/Research Agent 输入新场景探索需求（或显式触发 `/frontier-bench-explorer`）：
> *"我想在 Camelyon17-WILDS 基础上做一个更严格的 Type II 评测，怀疑模型靠医院染色捷径拿高分、或者靠破坏校准和选择性弃权刷指标。在花钱标注新临床切片之前，帮我设计探索方案并写一个可运行的 Python Pilot 模拟验证它。"*

Agent 会按 [`SKILL.md`](SKILL.md) 与 [`references/gates-and-stats.md`](references/gates-and-stats.md) 自动推导漏洞假说、构造 Sham 对照与作弊 Bypass，编写运行小规模试点脚本，并用 [`scripts/gate_checker.py`](scripts/gate_checker.py) 输出客观门禁报告。

### 2. 直接运行自带示例校验
使用仓库内置示例一键验证门禁流程：

```bash
python3 scripts/gate_checker.py --input examples/sample_pilot_evidence.json
```

预期输出（`overall_status: "PASS"`，退出码 `0`）：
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
- 退出码 `0`：`overall_status == "PASS"`
- 退出码 `1`：`FAIL`、`INCONCLUSIVE` 或 `UNRUN`

---

## 📊 盲审 A/B 实测结论

为了检验本 Skill 在**完全未见过的新领域**上是否真的优于模型裸跑，我们在独立于开发领域之外的 **2 个官方权威基准领域** 上开展了**随机盲审 A/B 对照试验**，每个领域独立重复 **3 轮（seeds 101/202/303）**，共 6 对 / 12 次运行：

1. **临床病理切片 OOD 偏移与校准（`Camelyon17-WILDS`）**：跨 5 家医院的肿瘤识别，重点排查染色/扫描仪捷径、概率校准塌缩、阈值泄漏与弃权作弊。
2. **代码与修复 Agent 评估完整性（`EvalPlus / HumanEval+` & `SWE-bench Verified`）**：重点排查脆弱测试过拟合、套件外静默回归、后处理/Linter 遮蔽与超时弃权导致的分母虚高。

### 公平性与盲审隔离控制
- 两组使用完全相同的题目提示与交付要求（仅输出匿名 `plan.md` + 实跑生成的 `report.json`）。
- 剥离文件路径并经正则扫描确认，提交物中零出现 Skill 名、`SKILL.md`、`gate_checker.py` 或内部门禁标签。
- 每对按随机硬币翻转分配为 `Submission_A` / `Submission_B`，交由**不知道哪边使用了 Skill 的独立 `gpt-6.2-sol` 评审会话**，依据 **8 条工具无关的科研质量标准（`C1`–`C8`）** 盲审评分：
  - `C1`：机制失效预判、威胁模型、最强竞争解释与定量 Pivot 触发条件
  - `C2`：表面特征匹配的 Sham / 反事实对照组
  - `C3`：刻意植入平凡作弊 Bypass 且被新 Verifier 拦截
  - `C4`：全量尝试分母锁定（超时/弃权/无效输出不得隐式丢弃）
  - `C5`：零误报所需统计样本量充分性证明（如精确二项分布上界）
  - `C6`：按独立采样单元做聚类方差与区间估计
  - `C7`：同预算约束感知适配基线 + 在弱 Verifier 上预先校准的自适应探针
  - `C8`：严格隔离的 Pilot/确认集分割、契约冻结与仿真/真实验证边界声明

### 定量结果（第三方 `gpt-6.2-sol` 盲审，3 轮均值 ± 标准差）

| 未见官方基准领域 | 组别 | 8 项达标数 (`/8`) | 综合严谨度 (`/10`) | 盲审胜出 |
| :--- | :--- | :---: | :---: | :---: |
| **Camelyon17-WILDS**（3 轮） | `with_skill` | **8.00 ± 0.00** | **10.00 ± 0.00** | **3 / 3** |
| | `without_skill` | 1.67 ± 0.58 | 2.08 ± 0.72 | 0 / 3 |
| **EvalPlus & SWE-bench Verified**（3 轮） | `with_skill` | **6.67 ± 0.58** | **8.33 ± 0.72** | **3 / 3** |
| | `without_skill` | 1.67 ± 0.58 | 2.08 ± 0.72 | 0 / 3 |
| **总计（6 对 / 12 份匿名提交）** | **`with_skill`** | **7.33 ± 0.82** | **9.17 ± 1.02** | **6 / 6** |
| | **`without_skill`** | **1.67 ± 0.52** | **2.08 ± 0.65** | **0 / 6** |

#### 分项标准通过率（每组共 6 次独立运行）
| 评审标准 | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`with_skill`** | **6/6** | **6/6** | **6/6** | **6/6** | **4/6** | **6/6** | **5/6** | **5/6** |
| **`without_skill`** | 0/6 | 0/6 | 5/6 | 3/6 | 0/6 | 2/6 | 0/6 | 0/6 |

### 实测关键发现
- **模型裸跑已经能做的部分**：不装 Skill 时，强模型也能构思出不错的作弊 Bypass（`C3`：5/6）和代码评测分母意识（`C4`：3/6）。
- **Skill 真正拉开的科研严谨度差距**：不装 Skill 时，对照组在“定量 Pivot 替代解释”（`C1`：0/6）、“表面匹配 Sham 对照”（`C2`：0/6）、“零误报样本量统计上界”（`C5`：0/6）、“同预算适配基线与弱 Verifier 自适应校准”（`C7`：0/6）以及“防泄漏分割冻结”（`C8`：0/6）上**全军覆没**。

---

## ⚠️ 适用边界与诚实局限

1. **仿真代理 vs. 真实系统实验**：上述 12 次盲审试点运行的是合成或进程内 Python 模拟验证（`is_toy_proxy = true`）。真实的 Camelyon17 多中心全切片与 SWE-bench Docker 全量扫测在本次元评测中均为 `UNRUN`；本结果衡量的只是**扩量前的协议严谨度与 Pilot 验证执行力**，不代表下游真实模型榜单成绩。
2. **盲审直接暴露出的 Skill 待修复缺陷（`EvalPlus / SWE-bench` 组）**：
   - **零误报样本独立性误判（`C5`：4/6）**：在两次代码评测试验中，`with_skill` 将 8–24 个题簇内部多次抽样/重构当成了 120–320 个独立样本去算零误报上界，被盲审评委准确扣分；
   - **任务家族簇级重叠（`C8`：5/6）**：一次试验中 Pilot 与保留确认集的实例 ID 虽然不重合，但仍共享底层 8 个任务家族簇；
   - **基线检查预算未锁平（`C7`：5/6）**：一次试验的两个适配基线分别使用了 8 与 10 个检查单元，未强制锁死统一上限。
3. **定位边界**：本 Skill 不替代 `inspect_ai` 或 `harbor` 等重型执行底座——当你的 Pilot 门禁全部通过后，建议对接这些框架跑规模化容器/API 评测。

---

## 🗺️ 开发路线图

- [x] 核心 5 阶段工作流（`SKILL.md`）、统计公式手册（`references/gates-and-stats.md`）与跨领域脱敏范例（`references/worked-examples.md`）
- [x] 零依赖确定性 `scripts/gate_checker.py`（含自测、开箱示例与 Phase 4 `is_toy_proxy` 拦截）
- [x] 跨领域盲审 3 轮 A/B 评估（`Camelyon17-WILDS` & `EvalPlus/SWE-bench Verified`）
- [ ] 在 `gate_checker.py` 中强制校核 `null_trials` 必须等于独立聚类单元数而非簇内重复抽样（修复 `C5` 缺陷）
- [ ] 在 Gate E 中增加家族/仓库级聚类去重校验（修复 `C8` 缺陷）
- [ ] 提供对接 `inspect_ai` / `harbor` 的 Pilot 模板导出器
- [ ] 补充真实开源模型权重与容器化任务的端到端 Pilot 案例

---

## 🤝 参与贡献

非常欢迎社区贡献跨领域的 Type II 范例、统计校验模块以及评测框架适配器。提交贡献前请先阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md)，了解 **Issue 先行规范**、**Fork 本地开发流**、**严格脱敏要求** 与 **PR 前必跑检查清单**。

---

## 📖 引用与协议

如果本项目对你的 Benchmark 设计或实验审计有帮助，欢迎引用：

```bibtex
@misc{frontier_bench_explorer_2026,
  title  = {Frontier Bench Explorer: Pre-Scaling Discovery and Anti-Gaming Validation for Type II ML Benchmarks},
  year   = {2026},
  howpublished = {\url{https://github.com/samissue-He/frontier-bench-explorer}}
}
```

### 开源协议
本项目采用 **[MIT License](LICENSE)** 开源协议。
