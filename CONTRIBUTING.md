# Contributing to `agy-multi-model-playbook`

Contributions are welcome! This repository is intentionally compact, practical, and easy to adopt piece by piece. Please keep additions aligned with these principles:

1. **Dual delivery for every playbook item**:
   - A compact drop-in rule under `rules/{en,zh-CN}/<item>.md` (~15–30 lines, safe for always-on `GEMINI.md` / `AGENTS.md`).
   - A self-contained standalone skill under `skills/{en,zh-CN}/<item>/SKILL.md` (~45–75 lines, concise frontmatter + practical guidance without sprawl).
2. **Bilingual parity**: Keep `en` and `zh-CN` versions semantically aligned and natural in each language.
3. **Zero private leakage**: Never commit private hostnames, local user paths, project-specific internal codes, or API tokens. Keep examples domain-neutral.
4. **Zero-dependency tooling**: Keep `scripts/install.py` on the Python standard library only so it runs anywhere on Linux, macOS, and Windows.

## Local Verification

```bash
python3 -m unittest discover -s tests -v
```
