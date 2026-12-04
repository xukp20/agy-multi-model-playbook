# 参与贡献（`agy-multi-model-playbook`）

欢迎提交 Issue 和 Pull Request！本仓库强调轻量、克制、拿来即用，新增或修改模块时请保持以下约定：

1. **双形态交付**：每个主题同时提供：
   - 可直接贴入 `GEMINI.md` / `AGENTS.md` 的常驻精简规则 `rules/{en,zh-CN}/<item>.md`（约 15–30 行，省上下文）。
   - 单文件独立技能 `skills/{en,zh-CN}/<item>/SKILL.md`（约 45–75 行，保留清晰 frontmatter 与核心实操细节，不拆碎过度膨胀）。
2. **中英双语对齐**：确保 `en` 与 `zh-CN` 两个版本语义一致、表达自然。
3. **零私有信息泄漏**：绝不提交私人本机路径、私有主机名、内部项目代号或任何凭据，示例一律保持通用脱敏。
4. **零第三方依赖**：`scripts/install.py` 仅使用 Python 标准库，保证在 Linux / macOS / Windows 上开箱即用。

## 本地验证

```bash
python3 -m unittest discover -s tests -v
```
