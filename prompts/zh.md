# 翻译规范（English -> 中文）

将 `docs/en/` 中的 Markdown 内容翻译为自然流畅的简体中文，放入 `docs/zh/` 对应路径。

## 风格与排版
- 使用自然、简练的技术博客中文表达，避免生硬的翻译腔。
- 中英文、中文与数字之间保留一个半角空格（如 `使用 Python 3.13 和 Zensical`）。
- 常见专有名词保持英文原文（如 `GitHub Pages`、`Zensical`、`Docker`、`uv`、`Markdown`、`Agent`）。

## Zensical 语法保护规则
1. **Front Matter**：保持键名及 `date`、`authors`、`hide`、`icon` 不变；严格按术语表翻译 `categories`；英文 `tags` 统一使用官方标准大小写（如 `GitHub Pages`、`Python`、`Docker`、`DevOps`、`uv`），并与 `i18n.toml` 保持一致。
2. **特殊语法**：保留 `!!! tip`、`??? info`、`<!-- more -->`、`<div class="grid cards" markdown>` 和图标短码（如 `:lucide-arrow-right:`）。
3. **链接与代码块**：不修改相对链接和代码本身，仅翻译代码块中的注释。

## 术语表（博客分类与常用词）
| English | 中文 |
|---|---|
| Agent | Agent |
| Frontend | 前端 |
| Backend | 后端 |
| Architecture | 架构 |
| DSA | 数据结构与算法 |
| Productivity Tools | 效率工具 |
| Archive | 归档 |
| Categories | 分类 |
