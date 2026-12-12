<div align="center">

# `agy-multi-model-playbook`

**轻量、实战沉淀的四层多模型协作手册：集成 Gemini（AGY Neon）主控规则、Codex（默认 `GPT-6.3 Astra`）源头汇报规范、AGY 生命周期近因守护 Hook 与按需 Skill 模板库，彻底解决角色越界、审阅膨胀与跨模型文风污染。**

<p>
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/version-0.2.0-3b82f6?style=flat-square" alt="Version 0.2.0" />
  <img src="https://img.shields.io/badge/agents-Gemini%20%7C%20Codex%20%7C%20Claude-0f766e?style=flat-square" alt="Gemini, Codex, Claude" />
  <img src="https://img.shields.io/badge/delivery-%E8%A7%84%E5%88%99%20%2B%20Hook%20%2B%20Skill-8b5cf6?style=flat-square" alt="规则 + Hook + Skill" />
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-f59e0b?style=flat-square" alt="中英双语" />
  <img src="https://img.shields.io/badge/license-MIT-64748b?style=flat-square" alt="MIT License" />
</p>

<p>
  <a href="#为什么整理这套手册">为什么做</a> ·
  <a href="#四层防污染协同架构">四层架构</a> ·
  <a href="#当前模块一览">当前模块</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#目录结构">目录结构</a> ·
  <a href="#配套项目">配套项目</a>
</p>

</div>

<p align="center">
  <img src="assets/diagrams/zh-CN/overview.svg" alt="AGY Multi-Model Playbook v0.2 四层防污染协作全景图" width="100%" />
</p>

---

## 为什么整理这套手册

在日常工程与研究中同时混用 **Gemini（AGY Neon）**、**Codex（默认 `GPT-6.3 Astra`）** 和 **Claude（Opus）**，可以很好互补短板，但长期实测会反复遇到三类痛点：

1. **角色越界与审阅膨胀**：没有清晰边界时，Codex 审阅容易顺手推倒重设计或塞进无根据的严格限制，Claude 容易被灌入原始长日志白白烧额度，主会话如果不独立裁决，方案就会越审越重。
2. **双向风格污染与过写**：实证对照测试（`gpt-6.3-astra` vs `gpt-6.2-astra` vs `gpt-6.2-sol`）表明，旧版模型容易输出密排电报黑话（且约一半是被主控派单里的内部代号“传染”出来的）；而新版 `6.3 Astra` 虽然彻底消灭了难读字符墙，却在无人约束时容易写成 1–2 万字详稿，附带大量律师式免责声明与终端渲染错位的块级 LaTeX（`$$...$$`）。
3. **长会话里的指令近因衰减**：即使防污染规范写在 `GEMINI.md` 顶部，主会话连续读完几十步外部日志与审计文档后，注意力仍容易被最近的上游文本带偏，缺少临门一脚的轻量提醒。

`v0.2.0` 用一套**职责单一、互不重复的四层架构**系统解决上述三类问题，继续提供**中英双语**与零第三方依赖的 Python 安装器。

---

## 四层防污染协同架构

与 `v0.1.0` 不同，`v0.2.0` 的规则、Hook 与 Skill **不再互相抄写**，而是各管一层、天然互补，可以按需组合启用：

| 层级 | 仓内路径 / 目标落点 | 唯一职责 |
| --- | --- | --- |
| **1. 上游源头控噪** | `codex/{en,zh-CN}/AGENTS-reporting.md` -> `~/.codex/AGENTS.md` | 4 条温和的 Codex 默认汇报约束：结论先行、按量级控长、仅留实质风险、少用块级 LaTeX。仅导出不自动改写用户文件。 |
| **2. 主控常驻规则** | `rules/{en,zh-CN}/*.md` -> `~/.gemini/GEMINI.md` | 跨模型分工（默认 `GPT-6.3 Astra`）、派单语言卫生 + 分层汇报契约，以及 5 条精简后的主控汇报防火墙原则。 |
| **3. 近因提醒 Hook** | `hooks/clean-voice-guard/voice_guard.py` -> `~/.gemini/config/hooks.json` | 通过 `PostToolUse` + `PreInvocation` 仅在读取 Codex/GPT 日志、审计报告或 swarm 看板后触发；每轮用户对话最多注入 1 次固定 3 行温和提醒（单次调用约 35–45 ms，普通编码轮零注入 token）。 |
| **4. 按需能力 Skill** | `skills/{en,zh-CN}/*/SKILL.md` -> `~/.gemini/config/skills/` | `multi-model-division` 收纳 4 套开箱即用的标准派单模板；`clean-voice-reporting` 聚焦显式 `/clean-voice-reporting` 调用或对外周报、社区帖子、跨团队简报的彻底去黑话精修。 |

---

## 当前模块一览

| 模块 | 提供什么能力 | 常驻规则 / 配置 | 按需 Skill |
| --- | --- | --- | --- |
| **`multi-model-division`** | 明确 Gemini（主控裁决）、Codex `GPT-6.3 Astra`（执行/前置采集/有边界硬漏洞审阅；`6.2 Sol` 按需 500K 回退）、Claude Opus（2–4 个核心权衡）的边界，以及派单语言卫生与分层汇报契约 | [中文](rules/zh-CN/multi-model-division.md) · [EN](rules/en/multi-model-division.md) | [中文](skills/zh-CN/multi-model-division/SKILL.md) · [EN](skills/en/multi-model-division/SKILL.md) |
| **`clean-voice-reporting`** | 精简 5 条主控侧汇报防火墙（上游当素材、结论因果、元数据退居背景、剥离防御免责、拒贴万字详稿与 `$$...$$`）+ 对外文章/周报脱敏精修 Skill | [中文](rules/zh-CN/clean-voice-reporting.md) · [EN](rules/en/clean-voice-reporting.md) | [中文](skills/zh-CN/clean-voice-reporting/SKILL.md) · [EN](skills/en/clean-voice-reporting/SKILL.md) |
| **`codex/AGENTS-reporting`** | 面向 `~/.codex/AGENTS.md` 的 4 条温和默认回报规范（仅导出，不自动覆盖用户配置） | [中文](codex/zh-CN/AGENTS-reporting.md) · [EN](codex/en/AGENTS-reporting.md) | — |
| **`agy-clean-voice-guard`** | 零依赖 AGY 生命周期近因提醒 Hook（`PostToolUse` + `PreInvocation`），带会话级文件锁、每轮最多 1 次上限与严格 fail-open | [Hook 说明](hooks/clean-voice-guard/README.md) | — |

---

## 快速开始

零第三方依赖（Python 3.9+）：

```bash
git clone https://github.com/xukp20/agy-multi-model-playbook.git
cd agy-multi-model-playbook

# 查看所有可用规则、Codex 片段与 Hook
python3 scripts/install.py list
```

### 1. 导出 `GEMINI.md` 与 `~/.codex/AGENTS.md` 规则片段

```bash
# 打印全部中文 GEMINI.md 常驻规则（英文传 --lang en）
python3 scripts/install.py print-rules --lang zh-CN

# 只打印单个规则模块
python3 scripts/install.py print-rules --lang zh-CN --item clean-voice-reporting

# 打印面向 ~/.codex/AGENTS.md 的 Codex 默认汇报片段（仅导出，按需手动追加）
python3 scripts/install.py print-rules --target codex --lang zh-CN
```

### 2. 安装 AGY 近因提醒 Hook（`~/.gemini/config/hooks.json`）

安装器只会安全合并 `"agy-clean-voice-guard"` 这一个键，完整保留你原有的其他 Hook 与 `"enabled": false` 开关状态：

```bash
# 先预览不写盘
python3 scripts/install.py install-hooks --lang zh-CN --dry-run

# 正式安装（默认软链；无软链权限的 Windows 可加 --mode copy）
python3 scripts/install.py install-hooks --lang zh-CN

# 干净卸载（不动你自己的其他 Hook）
python3 scripts/install.py uninstall-hooks
```

### 3. 安装按需 Skill（`~/.gemini/config/skills/`）

```bash
# 软链安装两套互补 Skill（派单模板库 + 对外精修）
python3 scripts/install.py install-skills --lang zh-CN

# 切换语言（需加 --force）或卸载
python3 scripts/install.py install-skills --lang en --force
python3 scripts/install.py uninstall-skills --lang en
```

---

## 目录结构

```text
agy-multi-model-playbook/
├── README.md / README.zh-CN.md
├── CONTRIBUTING.md / CONTRIBUTING.zh-CN.md
├── CHANGELOG.md
├── LICENSE
├── assets/diagrams/{en,zh-CN}/overview.svg
├── codex/
│   ├── en/AGENTS-reporting.md
│   └── zh-CN/AGENTS-reporting.md
├── hooks/
│   └── clean-voice-guard/
│       ├── README.md
│       └── voice_guard.py
├── rules/
│   ├── en/{multi-model-division,clean-voice-reporting}.md
│   └── zh-CN/{multi-model-division,clean-voice-reporting}.md
├── skills/
│   ├── en/{multi-model-division,clean-voice-reporting}/SKILL.md
│   └── zh-CN/{multi-model-division,clean-voice-reporting}/SKILL.md
├── scripts/install.py
└── tests/test_install.py
```

### 本地校验

```bash
python3 -m unittest discover -s tests -v
```

---

## 配套项目

本手册与同系列另外两个工具天然互补：

- [`harness-mux`](https://github.com/xukp20/codex-provider-runtime)（原 `codex-provider-runtime`）— 对称式本地与多机 Agent 协作总线（`mail` + `inbox` 门铃）及多 CLI / Codex 原生会话复用器，供 Gemini / AGY 或 Claude 无侵入驱动本地与远端 worker。
- [`agy-lens`](https://github.com/xukp20/agy-lens) — 本地优先、严格只读的 Antigravity Desktop & CLI 遥测观察面板（实时上下文构成、Prompt Cache 诊断、双窗口额度对齐、成本与测速）。

<p align="center">
  基于 <a href="LICENSE">MIT License</a> 开源发布。
</p>
