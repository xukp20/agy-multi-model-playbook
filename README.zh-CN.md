<div align="center">

# `agy-multi-model-playbook`

**轻量、实战沉淀的多模型协作规则与独立 Skill 集合：围绕 Gemini（AGY Neon）主控、Codex / GPT（Sol & Astra）执行审查与 Claude（Opus）高层思辨的日常协同，解决分工失焦、审阅膨胀与 GPT 文风污染问题。**

<p>
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/version-0.1.0-3b82f6?style=flat-square" alt="Version 0.1.0" />
  <img src="https://img.shields.io/badge/agents-Gemini%20%7C%20Codex%20%7C%20Claude-0f766e?style=flat-square" alt="Gemini, Codex, Claude" />
  <img src="https://img.shields.io/badge/delivery-%E5%B8%B8%E9%A9%BB%E8%A7%84%E5%88%99%20%2B%20%E7%8B%AC%E7%AB%8B%20Skill-8b5cf6?style=flat-square" alt="常驻规则 + 独立 Skill" />
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-f59e0b?style=flat-square" alt="中英双语" />
  <img src="https://img.shields.io/badge/license-MIT-64748b?style=flat-square" alt="MIT License" />
</p>

<p>
  <a href="#为什么整理这套手册">为什么做</a> ·
  <a href="#当前模块一览">当前模块</a> ·
  <a href="#常驻规则-vs-独立-skill">两种形态</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#目录结构">目录结构</a> ·
  <a href="#配套项目">配套项目</a>
</p>

</div>

<p align="center">
  <img src="assets/diagrams/zh-CN/overview.svg" alt="AGY Multi-Model Playbook 协作全景图：多模型分工与防 GPT 风格污染防火墙" width="100%" />
</p>

---

## 为什么整理这套手册

在日常工程与研究中同时混用 **Gemini（AGY Neon）**、**Codex / GPT（Sol 与 Astra）** 和 **Claude（Opus）**，可以很好互补各自短板，但长期跑下来会反复遇到两类典型痛点：

1. **角色越界与审阅膨胀**：没有清晰边界时，Codex 审阅容易顺手推倒重设计或塞进过度严格的防御逻辑，Claude 容易被灌入长日志白白烧额度，主会话如果不做独立裁决，方案就会越审越重。
2. **跨模型风格污染（Style Contamination）**：Gemini 本身的自然表达风格其实清晰好懂；但当它连续阅读大量 Codex（Sol / Astra）产出的后台日志、代码审计和进度摘要后，极易在汇报时不自觉模仿 GPT 的难读文风——电报式极度压缩、单字黑话、平铺直叙没有重点、缺少上下文、裸抛内部代号，让没有实时盯后台的用户根本看不懂。

本仓库把这两类高频经验沉淀为精简、通用的模块。每个模块同时提供**中英双语**，以及**两种轻量形态**：可直接贴入 `GEMINI.md` / `AGENTS.md` 的常驻精简规则，以及按需加载的单文件独立 `SKILL.md`。

---

## 当前模块一览

| 模块 | 解决什么问题 | 常驻规则版 | 独立 Skill 版 |
| --- | --- | --- | --- |
| **`multi-model-division`** | 明确 Gemini（主控与裁决）、Codex Sol（执行与实验）、Codex Astra（前置事实采集与有边界硬漏洞审阅）、Claude Opus（低频高层权衡）之间的职责边界与按需触发纪律 | [中文](rules/zh-CN/multi-model-division.md) · [EN](rules/en/multi-model-division.md) | [中文](skills/zh-CN/multi-model-division/SKILL.md) · [EN](skills/en/multi-model-division/SKILL.md) |
| **`clean-voice-reporting`** | 汇报风格防火墙：防范主会话在消化 Codex / GPT 后台日志与文档时被带偏文风，保住自然、朴实、有上下文的清晰表达 | [中文](rules/zh-CN/clean-voice-reporting.md) · [EN](rules/en/clean-voice-reporting.md) | [中文](skills/zh-CN/clean-voice-reporting/SKILL.md) · [EN](skills/en/clean-voice-reporting/SKILL.md) |

### 1. `multi-model-division`（跨模型协作分工）

- **主控与裁决（Gemini / AGY Neon）**：负责需求对齐、方案主笔、面向用户的清晰汇报，以及对所有外部审阅意见的独立筛选裁决（不盲从、拒绝低收益复杂度膨胀）。
- **执行与细节查漏（Codex Sol 与 Astra）**：
  - **Sol**：主力负责大规模代码实现、测试验收与长期实验推进。
  - **Astra**：设计前统筹拆派 Sol 并行查源码/核接口/做统计；按需审阅时聚焦源码级真实硬漏洞，派单明确约束**不做冗余重设计、不引入无必要的过度严格化**。
- **高层方案思辨（Claude Opus，低频省额度）**：专注高层架构合理性与抽象洁净度；调用前必须先由主会话浓缩成聚焦 **2–4 个核心权衡点**的短简报，严禁直接灌入原始长日志。
- **按需触发纪律**：Astra 细节审阅与 Claude 高层讨论不默认自动启动，先向用户建议、获批后再拉起，收口后及时释放 worker。

### 2. `clean-voice-reporting`（清晰汇报与防风格污染）

- **不折腾主控本身的自然语感**：Gemini 原生表达本来就合理，不需要套死板公文模板，核心只是防止它模仿上游 GPT / Codex 文本的难读习惯。
- **精准拦截 GPT / Codex 常见病灶**：电报式压缩与单字黑话、平铺直叙没有轻重主次、缺少上下文裸抛 commit hash 或内部代号、故弄玄虚的高级感措辞。
- **轻量强化偏好的清晰表达**：结论先行、讲清来龙去脉（原状 → 卡点 → 改动 → 实际效果）、用具体数字和现象说话、路径与哈希退居引用。

---

## 常驻规则 vs 独立 Skill

两种形态核心内容一致且都保持短小精悍。**建议对同一模块二选一，不要在本机同时启用两份**——如果已经在全局 `GEMINI.md` 里常驻了规则，又同时装了同名 Skill，Agent 在匹配到相关任务时可能会多做一次 `read_file` 去重复加载 `SKILL.md`。

| 形态 | 适合谁 | 篇幅与特点 |
| --- | --- | --- |
| **常驻规则（`rules/`）** | 几乎每天都会用到多模型协作与防污染的重度用户（贴入 `~/.gemini/GEMINI.md` 或 `AGENTS.md`） | 约 15–20 行，极低 token 常驻生效，零额外工具调用 |
| **独立 Skill（`skills/`）** | 偶尔按需使用，或希望把全局规则压到极简的用户（装到 `~/.gemini/config/skills/`） | 单文件紧凑 `SKILL.md`（约 35–50 行），按需加载，附带速查表与前后对照示例 |

---

## 快速开始

### 方式一：导出规则片段，直接粘贴到 `GEMINI.md` / `AGENTS.md`

使用零第三方依赖的 Python 脚本直接打印可粘贴的 Markdown 规则块（Python 3.9+）：

```bash
git clone https://github.com/xukp20/agy-multi-model-playbook.git
cd agy-multi-model-playbook

# 打印全部中文规则（英文传 --lang en）
python3 scripts/install.py print-rules --lang zh-CN

# 只打印单个模块
python3 scripts/install.py print-rules --lang zh-CN --item clean-voice-reporting
```

### 方式二：一键安装独立 Skill 到 AGY（`~/.gemini/config/skills/`）

```bash
# 软链安装全部中文 Skill 到 ~/.gemini/config/skills/
python3 scripts/install.py install-skills --lang zh-CN

# 切换为英文版（覆盖已有软链加 --force）
python3 scripts/install.py install-skills --lang en --force

# 复制模式（适合无软链权限的 Windows，或自定义 --skills-dir）
python3 scripts/install.py install-skills --lang zh-CN --mode copy --skills-dir ~/.gemini/config/skills

# 预览不写入 / 卸载
python3 scripts/install.py install-skills --lang zh-CN --dry-run
python3 scripts/install.py uninstall-skills --lang zh-CN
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
├── rules/
│   ├── en/
│   │   ├── multi-model-division.md
│   │   └── clean-voice-reporting.md
│   └── zh-CN/
│       ├── multi-model-division.md
│       └── clean-voice-reporting.md
├── skills/
│   ├── en/
│   │   ├── multi-model-division/SKILL.md
│   │   └── clean-voice-reporting/SKILL.md
│   └── zh-CN/
│       ├── multi-model-division/SKILL.md
│       └── clean-voice-reporting/SKILL.md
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

- [`codex-provider-runtime`](https://github.com/xukp20/codex-provider-runtime) — 对称式本地与多机 Agent 协作总线（`mail` + `inbox` 门铃）及多 Provider 隔离的 Codex 原生任务运行时，供 Gemini / AGY 或 Claude 无侵入驱动本地 Codex。
- [`agy-lens`](https://github.com/xukp20/agy-lens) — 本地优先、严格只读的 Antigravity Desktop & CLI 遥测观察面板（实时上下文构成、Prompt Cache 诊断、双窗口额度对齐、成本与测速）。

---

## 后续扩展

仓库按模块松耦合组织，后续可随时按同一套「`rules/` + 单文件 `SKILL.md` + 中英双语」模式扩展新项（例如 CLI 终端安全 Markdown 排版规范、长会话交接清单、子代理预算与路由经验等）。

<p align="center">
  基于 <a href="LICENSE">MIT License</a> 开源发布。
</p>
