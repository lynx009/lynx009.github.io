# lynx009.github.io

Bilingual personal website (Blog, Projects, Notes) built with [Zensical](https://zensical.org/) and [uv](https://docs.astral.sh/uv/).

- **中文**: https://lynx009.github.io/
- **English**: https://lynx009.github.io/en/

## Structure

```text
.
├── .github/workflows/docs.yml   # Build & deploy to GitHub Pages (push / workflow_dispatch)
├── docs/
│   ├── zh/                      # Primary Chinese source -> site/
│   │   ├── index.md             # Home (merged personal header + native Blog)
│   │   ├── blog/                # Blog posts & .authors.yml
│   │   ├── notes/               # Filterable Notes hub & nested topic notes
│   │   ├── projects/            # Projects showcase
│   │   ├── assets/              # Favicon and static assets
│   │   ├── javascripts/         # Client-side Notes category filter
│   │   └── stylesheets/         # Custom CSS overrides
│   └── en/                      # English translations (fallback to docs/zh -> site/en/)
├── overrides/                   # Custom Lynx SVG icon, immersive blog post & 3-column note reader
├── prompts/                     # Translation guidelines (zh <-> en)
├── scripts/docs.py              # Bilingual staging, Notes scanning, build & local preview CLI
├── i18n.toml                    # Taxonomy translations & localized Notes directory labels
├── zensical.zh.toml             # Chinese site config
└── zensical.en.toml             # English site config
```

## Development

Requires [uv](https://docs.astral.sh/uv/) (Python 3.13 is pinned in `.python-version`).

```bash
uv sync

# Full bilingual preview at http://127.0.0.1:8000/
uv run python scripts/docs.py serve

# Single-locale live reload
uv run python scripts/docs.py serve zh
uv run python scripts/docs.py serve en

# Strict production build -> site/
uv run python scripts/docs.py build --strict
```

## Content & Deployment

- **Blog**: Add posts under `docs/zh/blog/posts/` (and English counterparts under `docs/en/blog/posts/`).
- **Notes**: Add Markdown files under `docs/zh/notes/<category>/` (and `docs/en/notes/<category>/`), and register new directory labels in `i18n.toml`. `scripts/docs.py` auto-updates the Notes hub, category filters, sidebar nav, and note metadata.
- **Fallback**: Any untranslated page in `docs/en/` falls back to `docs/zh/` with a translation notice and mapped categories/tags.
- **Deploy**: Pushing to `main` (or triggering `Deploy Site` manually via `workflow_dispatch`) builds and publishes to GitHub Pages.
