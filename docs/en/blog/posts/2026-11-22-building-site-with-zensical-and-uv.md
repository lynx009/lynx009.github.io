---
date: 2026-11-22
categories:
  - Productivity Tools
tags:
  - Zensical
  - uv
  - GitHub Pages
  - GitHub Actions
  - Python
authors:
  - lynx009
---

# Building a Bilingual Personal Site with Zensical, uv, and GitHub Pages

A walkthrough of how this site was built and deployed to GitHub Pages — covering Python environment management with `uv`, a zero-dependency bilingual fallback setup, and automated deployment with GitHub Actions.

<!-- more -->

## Why Zensical

My requirements for a personal site are simple: **pure Markdown authoring, fast builds, built-in blog and search, and minimal maintenance overhead**.

[Zensical](https://zensical.org/) is the next-generation static site generator from the creators of *Material for MkDocs*, built with a **Rust core and Python ecosystem**:

- Sub-second builds (a full multi-language build takes around `0.5s`)
- Built-in blog support (categories, archives, excerpts, author metadata), dark mode, syntax highlighting, and local full-text search
- Native custom monochrome SVG icon support via `overrides/.icons/`, automatically adapting to light and dark themes

## Managing Python with `uv`

The repository uses [uv](https://docs.astral.sh/uv/) to manage the Python interpreter and dependencies cleanly across local development and CI.

### 1. Initialize the Project and Pin Python

```bash
# Create a minimal pyproject.toml (skipping boilerplate source files and README)
uv init --bare --python 3.13

# Write .python-version to pin the development environment to Python 3.13
uv python pin 3.13

# Add Zensical and lock dependencies in uv.lock
uv add zensical
```

> `requires-python = ">=3.13"` in `pyproject.toml` declares the compatibility range, while `.python-version` pins the exact interpreter version so neither local setups nor CI silently drift to a newer minor release.

Remember to add `.venv/`, `site/`, `.cache/`, and `.i18n-build/` to `.gitignore` so the virtual environment and build artifacts stay out of Git.

### 2. Scaffolding and Routine Maintenance

```bash
# Scaffold the initial Zensical structure
uv run zensical new .

# Keep uv and uv-managed Python patch versions up to date, then inspect installed versions
uv self update
uv python upgrade
uv python list --only-installed
```

Using `uv run` runs commands inside the project's `.venv` directly without manually activating it.

## Zero-Dependency Multilingual Architecture

Inspired by [FastAPI](https://github.com/fastapi/fastapi)'s multilingual documentation workflow, the site uses native Zensical configs paired with a tiny standard-library script (`scripts/docs.py`) and zero third-party i18n plugins — starting with Chinese and English, and easy to extend to more locales:

```text
├── docs/
│   ├── zh/              # Primary Chinese content (built to site/)
│   └── en/              # English translations (built to site/en/)
├── prompts/             # AI translation guidelines & glossary (outside docs/)
├── i18n.toml            # Category / tag mappings for untranslated fallback posts
├── zensical.zh.toml     # Chinese site config (language = "zh")
├── zensical.en.toml     # English site config (language = "en")
└── scripts/docs.py      # Staging fallback, multilingual build, and local preview helper
```

How it works:

1. **Isolated per-language builds**: Chinese builds to `site/` (`/`) and English builds to `site/en/` (`/en/`), keeping search indexes and blog archives cleanly separated.
2. **Automatic fallback**: Before building English, `scripts/docs.py` stages `docs/zh/` into `.i18n-build/en/` and overlays translated files from `docs/en/`. Untranslated posts automatically receive a `Translation pending` notice and have their frontmatter categories/tags mapped via `i18n.toml` so `/en/` never hits 404s or leaks untranslated taxonomy labels.
3. **Native header language switcher**: Configured via `[project.extra].alternate` for seamless `中文 ↔ English` switching.

> **Extensibility & future migration**: Adding another language later only requires adding `docs/<lang>/` and `zensical.<lang>.toml`, grouping `i18n.toml` per locale, and iterating over locales in `scripts/docs.py`. Because all content stays standard Markdown in per-locale folders, switching to native multi-language support if Zensical adds it in the future is also straightforward.

## Automated Deployment to GitHub Pages

### 1. GitHub Actions vs. GitHub Pages

A common source of confusion when setting up deployment is seeing **GitHub Actions** inside the GitHub Pages settings and assuming they are competing hosting options. In reality, they play completely different roles and work together as a **build pipeline + hosting service**:

| Aspect | GitHub Actions | GitHub Pages |
| :--- | :--- | :--- |
| **Role** | Automation workflow / CI/CD platform | Static site hosting service |
| **What it does** | Triggers on events (like `git push`) to run cloud scripts (install deps, build, test, deploy, etc.) | Hosts static HTML / CSS / JS files and serves them at `xxx.github.io` or a custom domain |
| **Scope** | General-purpose automation (tests, packaging, scheduled jobs, deployments, etc.) | Dedicated to static websites (blogs, docs, personal sites) |

Under **Settings → Pages → Build and deployment → Source**, the two choices simply determine **what builds and delivers the static files**:

- **Deploy from a branch (Classic Pages)**: Serves files directly from a designated branch (with built-in build support limited to Jekyll). With modern generators like Zensical, you typically have to build locally and push the output to a `gh-pages` branch.
- **GitHub Actions (recommended)**: Clean separation of concerns — on every push, **GitHub Actions** runs `uv` and Zensical in the cloud to build and upload the site artifact, and **GitHub Pages** hosts and serves it publicly without needing a separate `gh-pages` branch.

> Either way, the published site is still a **GitHub Pages website**. Keeping **Use your GitHub Pages website** checked under **About → Edit repository details** works seamlessly with GitHub Actions and automatically tracks your Pages URL (including any custom domain configured later).

### 2. Repository and Workflow Setup

Create a public GitHub repository (GitHub Free requires a public repo): naming it `<username>.github.io` serves the site at the root URL `https://<username>.github.io/`, or you can use any custom repository name `<repo>` (served at `https://<username>.github.io/<repo>/`, updating `site_url` and `[project.extra].alternate` in `zensical.*.toml` accordingly). The workflow file lives at `.github/workflows/docs.yml` and runs on every push to `main`:

```yaml
steps:
  - uses: actions/configure-pages@v6
  - uses: actions/checkout@v7
  - uses: astral-sh/setup-uv@v5
  - run: uv sync --frozen
  - run: uv run python scripts/docs.py build
  - uses: actions/upload-pages-artifact@v5
    with:
      path: site
  - uses: actions/deploy-pages@v5
    id: deployment
```

With **Settings → Pages → Build and deployment → Source** set to **GitHub Actions**, every `git push` automatically builds and deploys the updated site to `https://<username>.github.io/`.

## Daily Workflow Cheat Sheet

```bash
# Preview the full multilingual site locally with a working language switcher
uv run python scripts/docs.py serve

# Live-reload preview for a single locale (e.g., zh or en)
uv run python scripts/docs.py serve zh

# Build static output for all locales into site/
uv run python scripts/docs.py build
```
