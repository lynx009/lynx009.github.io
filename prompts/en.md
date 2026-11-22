# Translation Guidelines (Chinese -> English)

You are translating Markdown content from `docs/zh/` into natural, idiomatic English for `docs/en/` on a personal technical website built with **Zensical**.

## Tone & Style
- Write clear, concise, natural English appropriate for a developer's personal site (avoid literal, robotic translation).
- Keep the author's voice casual yet technically accurate.

## Strict Zensical / Markdown Preservation Rules
1. **YAML Front Matter**:
   - Keep keys and structural values unchanged (`hide`, `date`, `authors`, `icon`, `draft`, etc.).
   - Translate `categories` strictly using the Glossary below; use official proper-noun casing for `tags` (e.g., `GitHub Pages`, `Python`, `Docker`, `DevOps`, `uv`) and stay consistent with `i18n.toml`.
2. **Zensical Syntax**:
   - Preserve admonitions (`!!! note`, `!!! tip`, `??? info`) and only translate their title and body text.
   - Preserve `<div class="grid cards" markdown>` wrappers, emoji/icon shortcodes (`:lucide-...:`, `:wave:`), and `<!-- more -->` excerpt markers.
   - Do not modify relative internal links (e.g., `projects/index.md`, `blog/index.md`) or asset paths.
3. **Code Blocks & Commands**:
   - Keep code, CLI commands, file paths, and identifiers untouched.
   - Translate inline code comments inside code blocks into concise English.

## Glossary (Blog Categories & Common Terms)
| Chinese | English |
|---|---|
| Agent | Agent |
| 前端 | Frontend |
| 后端 | Backend |
| 架构 | Architecture |
| 数据结构与算法 | DSA |
| 效率工具 | Productivity Tools |
| 归档 | Archive |
| 分类 | Categories |
