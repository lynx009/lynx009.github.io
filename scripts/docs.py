"""Build and preview helper for multilingual Zensical site.

Primary language (zh): docs/zh -> site/
Secondary language (en): docs/en overlaid on docs/zh fallback -> site/en/
Auto-scans:
  - docs/<lang>/notes/ -> Notes sidebar navigation + filterable Notes hub + per-category feeds
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import math
import re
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

AUTO_NOTES_MARKER = "# __AUTO_NOTES_NAV__"
NOTES_HUB_START = "<!-- AUTO_NOTES_HUB_START -->"
NOTES_HUB_END = "<!-- AUTO_NOTES_HUB_END -->"
NOTES_FEED_START = "<!-- AUTO_NOTES_LIST_START -->"
NOTES_FEED_END = "<!-- AUTO_NOTES_LIST_END -->"

FALLBACK_BANNER = (
    '!!! note "Translation pending"\n'
    "    This page has not been translated into English yet and is currently displayed in Chinese.\n"
)


def load_i18n_config() -> tuple[dict[str, str], dict[str, str], dict[str, dict[str, str]]]:
    """Load category/tag translations and localized Notes directory labels from i18n.toml."""
    if not I18N_CONFIG.exists():
        return {}, {}, {}
    data = tomllib.loads(I18N_CONFIG.read_text(encoding="utf-8"))
    categories = {str(k): str(v) for k, v in data.get("categories", {}).items()}
    tags = {str(k): str(v) for k, v in data.get("tags", {}).items()}
    notes_raw = data.get("notes", {})
    notes_labels = {
        str(lang): {str(k): str(v) for k, v in mapping.items()}
        for lang, mapping in notes_raw.items()
        if isinstance(mapping, dict)
    }
    return categories, tags, notes_labels


def _toml_str(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _format_dir_title(name: str, labels: dict[str, str]) -> str:
    if name in labels:
        return labels[name]
    return name.replace("-", " ").replace("_", " ").title()


def _render_notes_dir(
    directory: Path,
    docs_root: Path,
    labels: dict[str, str],
    indent: int,
) -> list[str]:
    """Recursively render Markdown files and subdirectories into TOML nav entries."""
    pad = " " * indent
    entries: list[str] = []

    index_file = directory / "index.md"
    if index_file.is_file():
        rel = index_file.relative_to(docs_root).as_posix()
        entries.append(f"{pad}{_toml_str(rel)},")

    md_files = sorted(
        p
        for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() == ".md" and p.name != "index.md"
    )
    for md in md_files:
        rel = md.relative_to(docs_root).as_posix()
        entries.append(f"{pad}{_toml_str(rel)},")

    subdirs = [p for p in directory.iterdir() if p.is_dir() and not p.name.startswith(".")]
    order_index = {key: idx for idx, key in enumerate(labels)}
    subdirs.sort(key=lambda p: (order_index.get(p.name, len(order_index)), p.name.lower()))

    for subdir in subdirs:
        children = _render_notes_dir(subdir, docs_root, labels, indent + 2)
        if not children:
            continue
        title = _format_dir_title(subdir.name, labels)
        entries.append(f"{pad}{{ {_toml_str(title)} = [")
        entries.extend(children)
        entries.append(f"{pad}] }},")

    return entries


def build_notes_nav(docs_root: Path, lang: str, notes_labels: dict[str, dict[str, str]]) -> str:
    """Scan docs_root/notes and return the TOML nav block for the Notes tab."""
    notes_dir = docs_root / "notes"
    if not notes_dir.is_dir():
        return ""
    labels = notes_labels.get(lang, {})
    items = _render_notes_dir(notes_dir, docs_root, labels, indent=4)
    if not items:
        return ""
    lines = ['  { "Notes" = [', *items, "  ] },"]
    return "\n".join(lines)


def _slugify(text: str) -> str:
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s]+", "-", slug)
    return slug


def _estimate_readtime(text: str) -> int:
    # Match Zensical's native reading-speed estimate (~265 wpm / ~550 CJK chars/min)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    non_cjk_words = len(re.findall(r"[A-Za-z0-9_]+", text))
    minutes = (cjk / 550.0) + (non_cjk_words / 265.0)
    return max(1, math.ceil(minutes))


def _parse_markdown_doc(path: Path) -> dict:
    """Extract frontmatter metadata, H1 title, excerpt, and estimated readtime."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    date_str = ""
    updated_str = ""
    categories: list[str] = []
    tags: list[str] = []
    body_start = 0

    if lines and lines[0].strip() == "---":
        end_idx = None
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                end_idx = idx
                break
        if end_idx is not None:
            body_start = end_idx + 1
            section: str | None = None
            for line in lines[1:end_idx]:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                if s.startswith("date:"):
                    val = s.split(":", 1)[1].strip().strip("'\"")
                    if val:
                        date_str = val
                        section = None
                    else:
                        section = "date"
                    continue
                if s.startswith("updated:") and section != "date":
                    updated_str = s.split(":", 1)[1].strip().strip("'\"")
                    section = None
                    continue
                if s.startswith("categories:"):
                    section = "categories"
                    continue
                if s.startswith("tags:"):
                    section = "tags"
                    continue
                if section == "date" and s.startswith("created:"):
                    date_str = s.split(":", 1)[1].strip().strip("'\"")
                    continue
                if section == "date" and s.startswith("updated:"):
                    updated_str = s.split(":", 1)[1].strip().strip("'\"")
                    continue
                if s.startswith("- ") and section in ("categories", "tags"):
                    item = s[2:].strip().strip("'\"")
                    if section == "categories":
                        categories.append(item)
                    else:
                        tags.append(item)
                    continue
                if not line.startswith(" ") and not line.startswith("\t"):
                    section = None

    body_lines = lines[body_start:]
    title = path.stem
    after_h1 = 0
    for idx, line in enumerate(body_lines):
        if line.startswith("# "):
            title = line[2:].strip()
            after_h1 = idx + 1
            break

    rest_lines = body_lines[after_h1:]
    rest_text = "\n".join(rest_lines)

    # Extract excerpt: prefer content before <!-- more -->, else first plain paragraph
    excerpt = ""
    more_match = re.search(r"<!--\s*more\s*-->", rest_text)
    if more_match:
        pre = rest_text[: more_match.start()].strip()
        # Strip injected fallback admonition if present
        pre = re.sub(r'!!!\s+note\s+"Translation pending"\n(?:[ \t]+.*\n?)*', "", pre).strip()
        excerpt = pre
    else:
        para: list[str] = []
        skip_admonition = False
        for line in rest_lines:
            s = line.strip()
            if s.startswith("!!! ") or s.startswith("??? "):
                skip_admonition = True
                continue
            if skip_admonition:
                if line.startswith("    ") or line.startswith("\t") or not s:
                    continue
                skip_admonition = False
            if not s:
                if para:
                    break
                continue
            if s.startswith("#") or s.startswith("```") or s.startswith("|") or s.startswith("<"):
                if para:
                    break
                continue
            para.append(s)
        excerpt = " ".join(para)

    if not date_str:
        m = re.match(r"^(\d{4}-\d{2}-\d{2})", path.name)
        if m:
            date_str = m.group(1)

    return {
        "path": path,
        "date": date_str,
        "updated": updated_str,
        "title": title,
        "excerpt": excerpt,
        "categories": categories,
        "tags": tags,
        "readtime": _estimate_readtime(rest_text),
    }


def _format_date(date_str: str, lang: str) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", date_str)
    if not m:
        return date_str
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if lang == "zh":
        return f"{y}年{mo}月{d}日"
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    return f"{months[mo - 1]} {d}, {y}"


def _replace_managed_block(path: Path, start_marker: str, end_marker: str, content: str) -> None:
    text = path.read_text(encoding="utf-8")
    block = f"{start_marker}\n{content}\n{end_marker}" if content else ""
    pattern = re.compile(
        rf"\n*{re.escape(start_marker)}.*?{re.escape(end_marker)}\n*",
        re.S,
    )
    if pattern.search(text):
        new_text = pattern.sub(f"\n\n{block}\n" if block else "\n", text).rstrip() + "\n"
    else:
        new_text = (text.rstrip() + f"\n\n{block}\n") if block else (text.rstrip() + "\n")
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")


def _render_inline_md(text: str) -> str:
    """Convert basic inline Markdown (`code`, **bold**) and escape HTML for excerpt paragraphs."""
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def _load_default_author() -> dict[str, str]:
    """Read default author metadata from docs/zh/blog/.authors.yml with sensible fallback."""
    author = {
        "name": "lynx009",
        "description": "Site Owner",
        "avatar": "https://github.com/lynx009.png",
        "url": "https://github.com/lynx009",
    }
    authors_yml = ZH_DOCS / "blog" / ".authors.yml"
    if not authors_yml.is_file():
        return author
    for line in authors_yml.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        for key in ("name", "description", "avatar", "url"):
            if s.startswith(f"{key}:"):
                val = s.split(":", 1)[1].strip().strip("'\"")
                if val:
                    author[key] = val
    return author


def sync_notes_hub(docs_root: Path, lang: str) -> None:
    """Render top filter pills + flat newest-first scannable note list inside notes/index.md."""
    notes_dir = docs_root / "notes"
    hub_index = notes_dir / "index.md"
    if not notes_dir.is_dir() or not hub_index.is_file():
        return

    _, _, notes_labels = load_i18n_config()
    labels = notes_labels.get(lang, {})
    is_zh = lang == "zh"
    all_label = "全部" if is_zh else "All"

    note_files = [
        p for p in notes_dir.rglob("*.md")
        if p.is_file()
        and p.name != "index.md"
        and p.parent != notes_dir
        and not any(part.startswith(".") for part in p.relative_to(notes_dir).parts)
    ]

    entries: list[dict] = []
    cat_counts: dict[str, int] = {}
    for note_path in note_files:
        info = _parse_markdown_doc(note_path)
        rel_dir_parts = note_path.parent.relative_to(notes_dir).parts
        rel_dir = "/".join(rel_dir_parts)
        for part in rel_dir_parts:
            cat_counts[part] = cat_counts.get(part, 0) + 1
        leaf_key = rel_dir_parts[-1]
        entries.append({
            "info": info,
            "href": f"{rel_dir}/{note_path.stem}/",
            "cats": list(rel_dir_parts),
            "badge": _format_dir_title(leaf_key, labels),
        })

    entries.sort(key=lambda e: (e["info"]["date"], e["info"]["path"].name), reverse=True)

    order_index = {key: idx for idx, key in enumerate(labels)}
    ordered_cats = sorted(
        cat_counts.keys(),
        key=lambda k: (order_index.get(k, len(order_index)), k.lower()),
    )

    pill_lines = [
        f'    <button type="button" class="notes-pill is-active" data-filter="all" role="tab" aria-selected="true">{all_label}<span class="notes-pill__count">{len(entries)}</span></button>',
    ]
    for cat_key in ordered_cats:
        cat_label = _format_dir_title(cat_key, labels)
        pill_lines.append(
            f'    <button type="button" class="notes-pill" data-filter="{cat_key}" role="tab" aria-selected="false">{cat_label}<span class="notes-pill__count">{cat_counts[cat_key]}</span></button>'
        )

    row_lines: list[str] = []
    updated_label = "更新" if is_zh else "Updated"
    for entry in entries:
        info = entry["info"]
        title_html = _render_inline_md(info["title"])
        desc_html = _render_inline_md(info["excerpt"]) if info["excerpt"] else ""
        cats_attr = " ".join(entry["cats"])
        date_str = info["date"]
        updated_str = info["updated"]
        row_lines.append(
            f'    <a class="notes-hub-row" href="{entry["href"]}" data-cats="{cats_attr}">'
        )
        row_lines.append('      <div class="notes-hub-row__main">')
        row_lines.append(f'        <div class="notes-hub-row__title">{title_html}</div>')
        if desc_html:
            row_lines.append(f'        <div class="notes-hub-row__desc">{desc_html}</div>')
        row_lines.append("      </div>")
        row_lines.append('      <div class="notes-hub-row__meta">')
        row_lines.append('        <div class="notes-hub-row__meta-top">')
        row_lines.append(f'          <span class="notes-hub-row__badge">{entry["badge"]}</span>')
        if date_str:
            row_lines.append(
                f'          <time class="notes-hub-row__date" datetime="{date_str}">{date_str}</time>'
            )
        row_lines.append("        </div>")
        if updated_str and updated_str != date_str:
            row_lines.append(
                f'        <time class="notes-hub-row__updated" datetime="{updated_str}">{updated_label} {updated_str}</time>'
            )
        row_lines.append("      </div>")
        row_lines.append("    </a>")

    hub_html = "\n".join([
        '<div class="notes-hub">',
        '  <div class="notes-filter-bar" role="tablist">',
        *pill_lines,
        "  </div>",
        '  <div class="notes-hub-list">',
        *row_lines,
        "  </div>",
        "</div>",
    ])

    _replace_managed_block(hub_index, NOTES_HUB_START, NOTES_HUB_END, hub_html)


def sync_notes_category_feeds(docs_root: Path, lang: str) -> None:
    """Render native Zensical blog-excerpt cards inside each notes/<category>/index.md."""
    notes_dir = docs_root / "notes"
    if not notes_dir.is_dir():
        return

    _, _, notes_labels = load_i18n_config()
    labels = notes_labels.get(lang, {})
    author = _load_default_author()
    is_zh = lang == "zh"
    continue_label = "继续阅读" if is_zh else "Continue reading"

    cat_dirs = sorted(
        p for p in notes_dir.rglob("*")
        if p.is_dir() and not any(part.startswith(".") for part in p.relative_to(notes_dir).parts)
    )
    for subdir in cat_dirs:
        cat_index = subdir / "index.md"
        if not cat_index.is_file():
            continue

        note_files = [
            p for p in subdir.rglob("*.md")
            if p.is_file()
            and p.name != "index.md"
            and not any(part.startswith(".") for part in p.relative_to(subdir).parts)
        ]
        notes_info = [_parse_markdown_doc(p) for p in note_files]
        notes_info.sort(key=lambda n: (n["date"], n["path"].name), reverse=True)

        cards: list[str] = []
        for info in notes_info:
            rel_dir = info["path"].parent.relative_to(subdir).as_posix()
            if rel_dir == ".":
                href = f'{info["path"].stem}/'
                cat_title = _format_dir_title(subdir.name, labels)
                cat_href = "."
            else:
                href = f'{rel_dir}/{info["path"].stem}/'
                cat_title = _format_dir_title(info["path"].parent.name, labels)
                cat_href = f"{rel_dir}/"
            meta_items: list[str] = []
            if info["date"]:
                date_display = _format_date(info["date"], lang)
                meta_items.append(
                    f'        <li class="md-meta__item"><time datetime="{info["date"]}">{date_display}</time></li>'
                )
            if info["updated"] and info["updated"] != info["date"]:
                upd_prefix = "更新于" if is_zh else "Updated"
                upd_display = _format_date(info["updated"], lang)
                meta_items.append(
                    f'        <li class="md-meta__item">{upd_prefix} <time datetime="{info["updated"]}">{upd_display}</time></li>'
                )
            cat_prefix = "分类于" if is_zh else "in"
            meta_items.append(
                f'        <li class="md-meta__item">{cat_prefix} <a href="{cat_href}" class="md-meta__link">{cat_title}</a></li>'
            )
            rt = info["readtime"]
            rt_label = f"需要 {rt} 分钟阅读时间" if is_zh else f"{rt} min read"
            meta_items.append(f'        <li class="md-meta__item">{rt_label}</li>')

            title_html = _render_inline_md(info["title"])
            excerpt_html = _render_inline_md(info["excerpt"]) if info["excerpt"] else ""

            lines = [
                '<article class="md-post md-post--excerpt">',
                '  <header class="md-post__header">',
                '    <nav class="md-post__authors md-typeset">',
                '      <span class="md-author">',
                f'        <img src="{author["avatar"]}" alt="{author["name"]}">',
                "      </span>",
                "    </nav>",
                '    <div class="md-post__meta md-meta">',
                '      <ul class="md-meta__list">',
                *meta_items,
                "      </ul>",
                "    </div>",
                "  </header>",
                '  <div class="md-post__content md-typeset">',
                f'    <h2><a class="toclink" href="{href}">{title_html}</a></h2>',
            ]
            if excerpt_html:
                lines.append(f"    <p>{excerpt_html}</p>")
            lines.extend([
                '    <nav class="md-post__action">',
                f'      <a href="{href}">{continue_label}</a>',
                "    </nav>",
                "  </div>",
                "</article>",
            ])
            cards.append("\n".join(lines))

        _replace_managed_block(cat_index, NOTES_FEED_START, NOTES_FEED_END, "\n\n".join(cards))


def build_notes_meta_toml(docs_root: Path, lang: str, notes_labels: dict[str, dict[str, str]]) -> str:
    """Build [project.extra.notes_meta] TOML tables for note detail pages."""
    notes_dir = docs_root / "notes"
    if not notes_dir.is_dir():
        return ""

    labels = notes_labels.get(lang, {})
    blocks: list[str] = []
    note_paths = sorted(
        p for p in notes_dir.rglob("*.md")
        if p.is_file()
        and p.name != "index.md"
        and p.parent != notes_dir
        and not any(part.startswith(".") for part in p.relative_to(notes_dir).parts)
    )
    for note_path in note_paths:
        rel_dir = note_path.parent.relative_to(notes_dir).as_posix()
        cat_key = note_path.parent.name
        cat_title = _format_dir_title(cat_key, labels)
        cat_url = f"notes/{rel_dir}/"
        info = _parse_markdown_doc(note_path)
        note_url = f"notes/{rel_dir}/{note_path.stem}/"
        date_str = info["date"]
        date_display = _format_date(date_str, lang) if date_str else ""
        updated_str = info["updated"]
        updated_display = _format_date(updated_str, lang) if updated_str else ""
        lines = [
            f"[project.extra.notes_meta.{_toml_str(note_url)}]",
            f"date = {_toml_str(date_str)}",
            f"date_display = {_toml_str(date_display)}",
            f"updated = {_toml_str(updated_str)}",
            f"updated_display = {_toml_str(updated_display)}",
            f"category_key = {_toml_str(cat_key)}",
            f"category_title = {_toml_str(cat_title)}",
            f"category_url = {_toml_str(cat_url)}",
            f'readtime = {info["readtime"]}',
        ]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def prepare_config(lang: str, docs_root: Path) -> str:
    """Generate an ephemeral Zensical config with auto-scanned Notes navigation and metadata."""
    _, _, notes_labels = load_i18n_config()
    src_cfg = ROOT / f"zensical.{lang}.toml"
    gen_name = f".zensical.{lang}.generated.toml"
    gen_cfg = ROOT / gen_name

    text = src_cfg.read_text(encoding="utf-8")
    notes_nav = build_notes_nav(docs_root, lang, notes_labels)
    if AUTO_NOTES_MARKER in text:
        text = text.replace(f"  {AUTO_NOTES_MARKER}", notes_nav)
    notes_meta = build_notes_meta_toml(docs_root, lang, notes_labels)
    if notes_meta:
        text = text.rstrip() + "\n\n" + notes_meta + "\n"
    gen_cfg.write_text(text, encoding="utf-8")
    return gen_name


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
    category_map, tag_map, _ = load_i18n_config()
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

    sync_notes_hub(STAGING_EN, "en")
    sync_notes_category_feeds(STAGING_EN, "en")


def run_zensical(*args: str) -> None:
    cmd = ["zensical", *args]
    print(f"-> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=ROOT, check=True)


def build_all(clean: bool = True, strict: bool = False) -> None:
    sync_notes_hub(ZH_DOCS, "zh")
    sync_notes_category_feeds(ZH_DOCS, "zh")
    zh_cfg = prepare_config("zh", ZH_DOCS)
    zh_args = ["build", "-f", zh_cfg]
    if clean:
        zh_args.append("--clean")
    if strict:
        zh_args.append("--strict")
    run_zensical(*zh_args)

    stage_en()
    en_cfg = prepare_config("en", STAGING_EN)
    en_args = ["build", "-f", en_cfg]
    if strict:
        en_args.append("--strict")
    run_zensical(*en_args)
    print(f"Done! Multilingual site built at {SITE_DIR}")


class _NoCacheHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        super().end_headers()


def serve(target: str, port: int) -> None:
    if target == "zh":
        sync_notes_hub(ZH_DOCS, "zh")
        sync_notes_category_feeds(ZH_DOCS, "zh")
        zh_cfg = prepare_config("zh", ZH_DOCS)
        run_zensical("serve", "-f", zh_cfg, "-a", f"127.0.0.1:{port}")
    elif target == "en":
        stage_en()
        en_cfg = prepare_config("en", STAGING_EN)
        run_zensical("serve", "-f", en_cfg, "-a", f"127.0.0.1:{port}")
    else:
        build_all(clean=True)
        handler = functools.partial(
            _NoCacheHTTPRequestHandler, directory=str(SITE_DIR)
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
    p_build.add_argument("--strict", action="store_true", help="Abort build on warnings")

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
        build_all(clean=not args.no_clean, strict=args.strict)
    elif args.command == "serve":
        serve(args.target, args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
