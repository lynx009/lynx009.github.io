"""Build and preview helper for multilingual Zensical site.

Primary language (zh): docs/zh -> site/
Secondary language (en): docs/en overlaid on docs/zh fallback -> site/en/
"""

from __future__ import annotations

import argparse
import functools
import http.server
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH_DOCS = ROOT / "docs" / "zh"
EN_DOCS = ROOT / "docs" / "en"
STAGING_EN = ROOT / ".i18n-build" / "en"
SITE_DIR = ROOT / "site"
I18N_CONFIG = ROOT / "i18n.toml"

FALLBACK_BANNER = (
    '!!! note "Translation pending"\n'
    "    This page has not been translated into English yet and is currently displayed in Chinese.\n"
)


def load_i18n_mappings() -> tuple[dict[str, str], dict[str, str]]:
    """Load category and tag translations from i18n.toml."""
    if not I18N_CONFIG.exists():
        return {}, {}
    data = tomllib.loads(I18N_CONFIG.read_text(encoding="utf-8"))
    categories = {str(k): str(v) for k, v in data.get("categories", {}).items()}
    tags = {str(k): str(v) for k, v in data.get("tags", {}).items()}
    return categories, tags


def translate_frontmatter_taxonomy(
    markdown: str,
    category_map: dict[str, str],
    tag_map: dict[str, str],
) -> str:
    """Map Chinese categories/tags in YAML frontmatter to English for fallback posts."""
    lines = markdown.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return markdown

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return markdown

    active_map: dict[str, str] | None = None
    for idx in range(1, end_idx):
        line = lines[idx]
        stripped = line.strip()
        if stripped.startswith("categories:"):
            active_map = category_map
            continue
        if stripped.startswith("tags:"):
            active_map = tag_map
            continue
        if active_map is not None:
            if stripped.startswith("- "):
                raw_val = stripped[2:].strip().strip("'\"")
                if raw_val in active_map:
                    prefix = line[: line.index("- ") + 2]
                    newline = "\n" if line.endswith("\n") else ""
                    lines[idx] = f"{prefix}{active_map[raw_val]}{newline}"
            elif stripped and not stripped.startswith("#"):
                active_map = None

    return "".join(lines)


def inject_fallback_banner(markdown: str) -> str:
    """Insert fallback notice after the first H1 heading (preserving frontmatter & page title)."""
    lines = markdown.splitlines(keepends=True)
    body_start = 0

    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                body_start = idx + 1
                break

    for idx in range(body_start, len(lines)):
        if lines[idx].startswith("# "):
            insert_at = idx + 1
            return (
                "".join(lines[:insert_at])
                + "\n"
                + FALLBACK_BANNER
                + "\n"
                + "".join(lines[insert_at:])
            )

    return (
        "".join(lines[:body_start])
        + "\n"
        + FALLBACK_BANNER
        + "\n"
        + "".join(lines[body_start:])
    )


def stage_en() -> None:
    """Build .i18n-build/en by falling back to docs/zh for untranslated files."""
    category_map, tag_map = load_i18n_mappings()
    if STAGING_EN.exists():
        shutil.rmtree(STAGING_EN)
    shutil.copytree(ZH_DOCS, STAGING_EN)

    for staged_file in STAGING_EN.rglob("*"):
        if not staged_file.is_file():
            continue
        rel = staged_file.relative_to(STAGING_EN)
        en_file = EN_DOCS / rel
        if en_file.exists():
            shutil.copy2(en_file, staged_file)
        elif staged_file.suffix.lower() == ".md":
            content = staged_file.read_text(encoding="utf-8")
            content = translate_frontmatter_taxonomy(content, category_map, tag_map)
            staged_file.write_text(inject_fallback_banner(content), encoding="utf-8")

    # Copy any English-only files that do not exist in docs/zh
    if EN_DOCS.exists():
        for en_file in EN_DOCS.rglob("*"):
            if not en_file.is_file():
                continue
            rel = en_file.relative_to(EN_DOCS)
            target = STAGING_EN / rel
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(en_file, target)


def run_zensical(*args: str) -> None:
    cmd = ["zensical", *args]
    print(f"-> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=ROOT, check=True)


def build_all(clean: bool = True) -> None:
    zh_args = ["build", "-f", "zensical.zh.toml"]
    if clean:
        zh_args.append("--clean")
    run_zensical(*zh_args)

    stage_en()
    run_zensical("build", "-f", "zensical.en.toml")
    print(f"Done! Multilingual site built at {SITE_DIR}")


def serve(target: str, port: int) -> None:
    if target == "zh":
        run_zensical("serve", "-f", "zensical.zh.toml", "-a", f"127.0.0.1:{port}")
    elif target == "en":
        stage_en()
        run_zensical("serve", "-f", "zensical.en.toml", "-a", f"127.0.0.1:{port}")
    else:
        build_all(clean=True)
        handler = functools.partial(
            http.server.SimpleHTTPRequestHandler, directory=str(SITE_DIR)
        )
        print(f"Serving multilingual site at http://127.0.0.1:{port}/ (zh) and /en/ (en)")
        print("Press Ctrl+C to stop.")
        with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                print("\nStopped.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage multilingual Zensical site.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Build both zh (site/) and en (site/en/)")
    p_build.add_argument("--no-clean", action="store_true", help="Skip --clean on zh build")

    p_serve = sub.add_parser("serve", help="Preview site locally")
    p_serve.add_argument(
        "target",
        nargs="?",
        default="all",
        choices=["all", "zh", "en"],
        help="all: full built site with working language switcher; zh/en: live reload",
    )
    p_serve.add_argument("--port", type=int, default=8000, help="Port to listen on")

    args = parser.parse_args()
    if args.command == "build":
        build_all(clean=not args.no_clean)
    elif args.command == "serve":
        serve(args.target, args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
