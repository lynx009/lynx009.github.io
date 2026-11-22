---
date: 2026-11-22
categories:
  - 效率工具
tags:
  - Zensical
  - uv
  - GitHub Pages
  - Python
authors:
  - lynx009
---

# 使用 Zensical + uv + GitHub Pages 搭建双语个人网站

记录这个个人网站从零搭建到自动化部署到 GitHub Pages 的完整过程，包括如何用 `uv` 管理 Python 环境、无第三方插件实现中英双语回退架构，以及 GitHub Actions 自动构建上线。

<!-- more -->

## 为什么选择 Zensical

个人站的核心诉求很克制：**纯 Markdown 写作、加载快、自带博客与全文搜索、维护成本低**。

[Zensical](https://zensical.org/) 是 *Material for MkDocs* 原班团队打造的下一代静态站点生成器，采用 **Rust 核心 + Python 生态**：

- 增量与全量构建都在毫秒级完成（当前全量构建约 `0.5s`）
- 原生内置博客系统（分类、归档、摘要、作者信息）、暗色模式、代码高亮与本地全文搜索
- 支持通过 `overrides/.icons/` 注入自定义纯色 SVG 图标，自动适配浅/深色主题

## 使用 `uv` 管理 Python 环境

项目使用 [uv](https://docs.astral.sh/uv/) 管理 Python 解释器和依赖，避免污染系统环境，并确保本地与 CI 环境完全一致。

### 1. 初始化项目并锁定 Python 版本

```bash
# 仅生成最小化的 pyproject.toml（跳过多余的示例源码和 README）
uv init --bare --python 3.13

# 生成 .python-version，锁定开发环境使用 Python 3.13
uv python pin 3.13

# 安装 Zensical 并生成 uv.lock
uv add zensical
```

> `pyproject.toml` 中的 `requires-python = ">=3.13"` 声明兼容范围，而 `.python-version` 精确锁定当前使用的 Python 版本，防止本机或 CI 升级 Python 后静默切换环境。

另外，记得在 `.gitignore` 中忽略 `.venv/`、`site/`、`.cache/` 与 `.i18n-build/`，避免将虚拟环境和构建产物提交到仓库。

### 2. 初始化与日常环境维护

```bash
# 初始化 Zensical 基础目录结构
uv run zensical new .

# 更新 uv 自身、升级 uv 管理的 Python 小版本，并查看当前已安装的 Python
uv self update
uv python upgrade
uv python list --only-installed
```

借助 `uv run`，无需手动 `source .venv/bin/activate` 即可直接调用项目虚拟环境中的命令。

## 零第三方插件的多语言方案

受 [FastAPI](https://github.com/fastapi/fastapi) 官方文档多语言思路的启发，仓库直接采用原生 Zensical 配置配合轻量脚本（纯 Python 标准库，无额外依赖），当前内置中英文，后续也可按同样方式扩展更多语言：

```text
├── docs/
│   ├── zh/              # 默认主站源码（输出到 site/）
│   └── en/              # 英文翻译源码（输出到 site/en/）
├── prompts/             # AI 辅助翻译规范与术语表（位于 docs/ 外，不参与编译）
├── i18n.toml            # 未翻译回退文章的分类 / 标签映射表
├── zensical.zh.toml     # 中文站配置（language = "zh"）
├── zensical.en.toml     # 英文站配置（language = "en"）
└── scripts/docs.py      # 合并回退、多语言构建与本地预览脚本
```

核心机制：

1. **分语言独立构建**：中文构建至 `site/`（访问 `/`），英文构建至 `site/en/`（访问 `/en/`），搜索索引与博客归档完全隔离。
2. **未翻译页面自动回退**：构建英文站前，`scripts/docs.py` 在临时目录 `.i18n-build/en/` 中以 `docs/zh/` 为底，用 `docs/en/` 中已翻译的文件覆盖；未翻译的文章自动插入 `Translation pending` 提示条，并按 `i18n.toml` 自动转换 Front Matter 中的分类和标签，确保英文站不会 404，也不会混入中文分类。
3. **顶部原生语言切换**：通过 Zensical 原生的 `[project.extra].alternate` 配置 `中文 ↔ English` 切换入口。

> **扩展与演进**：如果后续需要新增更多语言，只需增加 `docs/<lang>/`、`zensical.<lang>.toml`、在 `i18n.toml` 中按语言分节，并将 `scripts/docs.py` 扩展为循环构建即可。由于所有内容均为标准 Markdown 且按语言目录隔离，未来若 Zensical 原生支持多语言，也可以低成本评估并直接切换回官方方案。

## GitHub Pages 自动部署

在 GitHub 新建一个 Public 仓库（GitHub 免费账号需公开仓库）：命名为 `<username>.github.io` 可直接通过根路径 `https://<username>.github.io/` 访问，也可使用自定义仓库名 `<repo>`（通过 `https://<username>.github.io/<repo>/` 访问，同时相应调整 `zensical.*.toml` 中的 `site_url` 与 `[project.extra].alternate`）。工作流文件位于 `.github/workflows/docs.yml`，每次推送到 `main` 分支后自动执行：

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

配合仓库 **Settings → Pages → Build and deployment → Source** 选择 **GitHub Actions**，只需 `git push` 即可在几十秒内自动构建并发布到 `https://<username>.github.io/`。

## 日常写作速查

```bash
# 本地预览完整多语言站（支持右上角语言实时切换）
uv run python scripts/docs.py serve

# 单语言热重载预览（如 zh / en，其他语言同理）
uv run python scripts/docs.py serve zh

# 仅验证多语言静态构建
uv run python scripts/docs.py build
```
