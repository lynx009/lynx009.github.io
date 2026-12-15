# lynx009.github.io

Personal website, digital garden, blog, and projects — powered by [Zensical](https://zensical.org/) and [uv](https://docs.astral.sh/uv/).

- **Live Site (中文)**: https://lynx009.github.io/
- **Live Site (English)**: https://lynx009.github.io/en/

## Highlights

- **Fast static builds**: Powered by Zensical (Rust core + Python ecosystem) with Python 3.13 managed by `uv`.
- **Zero-plugin bilingual setup**: Chinese builds to `site/` (`/`) and English builds to `site/en/` (`/en/`). Untranslated pages automatically fall back to Chinese with a notice banner and mapped categories/tags via `i18n.toml`.
- **Auto-scanned Notes & Home feed**: `scripts/docs.py` automatically generates the Home blog feed, nested Notes sidebar navigation, per-category excerpt lists, and note metadata.
- **Custom reader layout**: Theme overrides in `overrides/` provide an immersive blog reader, Notes detail sidebar, and monochrome custom SVG logo.
- **Automated deployment**: Every push to `main` builds and deploys to GitHub Pages via GitHub Actions.

## Project Structure

```text
.
├── .github/workflows/docs.yml   # GitHub Actions CI/CD workflow for GitHub Pages
├── docs/
│   ├── zh/                      # Primary Chinese content (built to site/)
│   │   ├── blog/                # Blog posts & archive
│   │   ├── notes/               # Nested topic notes (auto-scanned into nav)
│   │   ├── projects/            # Projects showcase
│   │   ├── assets/              # Static assets (favicon, etc.)
│   │   └── stylesheets/         # Custom CSS overrides
│   └── en/                      # English translations (overlaid onto docs/zh -> site/en/)
├── overrides/                   # Zensical template & icon overrides
├── prompts/                     # Translation style guides & glossaries (zh <-> en)
├── scripts/docs.py              # Multilingual staging, feed syncing, build & local preview CLI
├── i18n.toml                    # Category/tag mappings and localized Notes directory labels
├── zensical.zh.toml             # Chinese site configuration
├── zensical.en.toml             # English site configuration
├── pyproject.toml               # Python project & Zensical dependency
└── uv.lock                      # Locked dependency graph
```

## Local Development

Requires [uv](https://docs.astral.sh/uv/) (Python 3.13 is pinned in `.python-version` and provisioned automatically by `uv`).

```bash
# Install dependencies
uv sync

# Preview the full bilingual site locally at http://127.0.0.1:8000/ (with working language switcher)
uv run python scripts/docs.py serve

# Live-reload preview for a single locale
uv run python scripts/docs.py serve zh
uv run python scripts/docs.py serve en

# Build static output into site/ (add --strict to fail on warnings)
uv run python scripts/docs.py build --strict
```

## Content & Translation Workflow

- **Blog posts**: Add Markdown files under `docs/zh/blog/posts/` and matching translations under `docs/en/blog/posts/`.
- **Notes**: Add Markdown files (or nested category folders with an `index.md`) under `docs/zh/notes/` and `docs/en/notes/`. Register localized directory titles and ordering in `i18n.toml`.
- **Translation guidelines**: Follow [`prompts/en.md`](prompts/en.md) (`zh -> en`) and [`prompts/zh.md`](prompts/zh.md) (`en -> zh`) to keep terminology, front matter, and Zensical syntax consistent.

## Deployment

Deployment is handled by [`.github/workflows/docs.yml`](.github/workflows/docs.yml) using GitHub Actions (`actions/configure-pages`, `actions/upload-pages-artifact`, `actions/deploy-pages`) with **Settings → Pages → Source** set to **GitHub Actions**. Manual runs are also enabled via `workflow_dispatch`.
