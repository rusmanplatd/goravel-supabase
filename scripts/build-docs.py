#!/usr/bin/env python3
"""Build static HTML documentation from README.md and docs/*.md into docs/."""

from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
ASSETS_DIR = DOCS_DIR / "assets"
REPO_URL = "https://github.com/rusmanplatd/goravel-supabase"

PAGES = [
    {
        "slug": "index",
        "source": ROOT / "README.md",
        "title": "Overview",
        "nav_title": "Overview",
        "description": "1:1 supabase-js compliant Supabase SDK for Go and Goravel.",
    },
    {
        "slug": "client",
        "source": DOCS_DIR / "client.md",
        "title": "Client & Goravel Facade",
        "nav_title": "Client & Facade",
        "description": "Root client setup, options, Goravel facades.Supabase(), named connections, and per-request scoping.",
    },
    {
        "slug": "auth",
        "source": DOCS_DIR / "auth.md",
        "title": "Auth (GoTrue)",
        "nav_title": "Auth (GoTrue)",
        "description": "Password, OTP, OAuth + PKCE, MFA, Passkeys, SSO, Web3, JWKS, and Admin API.",
    },
    {
        "slug": "postgrest",
        "source": DOCS_DIR / "postgrest.md",
        "title": "PostgREST",
        "nav_title": "PostgREST",
        "description": "Fluent SELECT, INSERT, UPSERT, UPDATE, DELETE, filters, full-text search, and RPC.",
    },
    {
        "slug": "storage",
        "source": DOCS_DIR / "storage.md",
        "title": "Storage",
        "nav_title": "Storage",
        "description": "Buckets, file uploads/downloads, image transforms, signed URLs, Analytics Iceberg, and Vectors.",
    },
    {
        "slug": "realtime",
        "source": DOCS_DIR / "realtime.md",
        "title": "Realtime",
        "nav_title": "Realtime",
        "description": "Phoenix Channels WebSocket Broadcast, Postgres Changes, Presence, and HTTP Broadcast.",
    },
    {
        "slug": "functions",
        "source": DOCS_DIR / "functions.md",
        "title": "Edge Functions",
        "nav_title": "Edge Functions",
        "description": "JSON, binary, MultipartBody uploads, SSE streaming, regional routing, and typed errors.",
    },
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{page_title} — Goravel Supabase Docs</title>
  <meta name="description" content="{meta_description}" />
  <link rel="icon" type="image/svg+xml" href="assets/goravel.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="assets/style.css" />
  <script>
    (function () {{
      try {{
        var saved = localStorage.getItem("gsb-theme");
        if (saved === "dark" || saved === "light") {{
          document.documentElement.setAttribute("data-theme", saved);
        }} else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {{
          document.documentElement.setAttribute("data-theme", "dark");
        }} else {{
          document.documentElement.setAttribute("data-theme", "light");
        }}
      }} catch (e) {{
        document.documentElement.setAttribute("data-theme", "light");
      }}
    }})();
  </script>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="topbar-left">
        <button class="menu-btn" id="menu-toggle" type="button" aria-label="Toggle navigation">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <line x1="3" y1="6" x2="21" y2="6"></line>
            <line x1="3" y1="12" x2="21" y2="12"></line>
            <line x1="3" y1="18" x2="21" y2="18"></line>
          </svg>
        </button>
        <a class="brand" href="index.html">
          <img src="assets/goravel.svg" alt="Goravel" />
          <span class="brand-text">Goravel Supabase</span>
        </a>
        <span class="version-pill">Go SDK</span>
      </div>
      <div class="topbar-right">
        <div class="search-wrap">
          <input id="nav-search" type="search" placeholder="Filter pages..." aria-label="Filter documentation pages" />
        </div>
        <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Toggle color theme" title="Toggle light/dark theme">
          <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4"></circle>
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>
          </svg>
          <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
          </svg>
        </button>
        <a class="repo-link" href="{repo_url}" target="_blank" rel="noopener noreferrer">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0 0 24 12c0-6.63-5.37-12-12-12z"/>
          </svg>
          <span>GitHub</span>
        </a>
      </div>
    </div>
  </header>

  <div class="layout">
    <aside class="sidebar" id="sidebar">
      <div class="sidebar-section">
        <div class="sidebar-heading">Documentation</div>
        <nav class="sidebar-nav" id="sidebar-nav">
          {sidebar_links}
        </nav>
      </div>
      <div class="sidebar-section sidebar-meta">
        <div class="sidebar-heading">Resources</div>
        <nav class="sidebar-nav">
          <a class="nav-link" href="{repo_url}/blob/master/sdk-compliance.yaml" target="_blank" rel="noopener noreferrer">SDK Compliance (257)</a>
          <a class="nav-link" href="{repo_url}/blob/master/LICENSE" target="_blank" rel="noopener noreferrer">MIT License</a>
        </nav>
      </div>
      <div class="sidebar-section sidebar-meta">
        <div class="sidebar-heading">Author</div>
        <nav class="sidebar-nav">
          <a class="nav-link" href="mailto:rusmanplatd@gmail.com">Email</a>
          <a class="nav-link" href="https://rusmanplatd.id" target="_blank" rel="noopener noreferrer">Website</a>
          <a class="nav-link" href="https://instagram.com/rusmanplatd" target="_blank" rel="noopener noreferrer">Instagram</a>
          <a class="nav-link" href="https://linkedin.com/in/rusmanplatd" target="_blank" rel="noopener noreferrer">LinkedIn</a>
          <a class="nav-link" href="https://twitter.com/rusmanplatd" target="_blank" rel="noopener noreferrer">Twitter / X</a>
        </nav>
      </div>
    </aside>

    <div class="sidebar-backdrop" id="sidebar-backdrop"></div>

    <main class="content">
      <article class="prose">
        {content_html}
      </article>
      {pager_html}
      <footer class="site-footer">
        <span>MIT License &copy; 2026 <a href="https://rusmanplatd.id" target="_blank" rel="noopener noreferrer">rusmanplatd</a></span>
        <span class="footer-links">
          <a href="mailto:rusmanplatd@gmail.com">Email</a>
          <a href="https://rusmanplatd.id" target="_blank" rel="noopener noreferrer">Web</a>
          <a href="https://instagram.com/rusmanplatd" target="_blank" rel="noopener noreferrer">Instagram</a>
          <a href="https://linkedin.com/in/rusmanplatd" target="_blank" rel="noopener noreferrer">LinkedIn</a>
          <a href="https://twitter.com/rusmanplatd" target="_blank" rel="noopener noreferrer">X / Twitter</a>
        </span>
      </footer>
    </main>

    <aside class="toc" aria-label="Table of contents">
      <div class="toc-inner">
        <div class="toc-heading">On this page</div>
        {toc_html}
      </div>
    </aside>
  </div>

  <script src="assets/app.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/highlight.min.js" defer onload="window.hljs && hljs.highlightAll()"></script>
</body>
</html>
"""


def rewrite_links(raw_md: str, is_readme: bool) -> str:
    """Rewrite markdown relative links so they resolve cleanly in docs/*.html."""
    if is_readme:
        raw_md = re.sub(r"\(docs/([a-z0-9_-]+)\.md\)", r"(\1.html)", raw_md)
        raw_md = raw_md.replace(
            "(sdk-compliance.yaml)",
            f"({REPO_URL}/blob/master/sdk-compliance.yaml)",
        )
    else:
        raw_md = re.sub(r"\(\./([a-z0-9_-]+)\.md\)", r"(\1.html)", raw_md)
        raw_md = re.sub(r"\(([a-z0-9_-]+)\.md\)", r"(\1.html)", raw_md)
        raw_md = raw_md.replace("(../README.md)", "(index.html)")
    return raw_md


def postprocess_html(content_html: str) -> str:
    """Wrap code blocks and tables for Apple-style presentation and Highlight.js."""
    # Map `.env` fenced blocks to `ini` so Highlight.js highlights keys/values cleanly.
    content_html = content_html.replace('class="language-env"', 'class="language-ini"')

    # Wrap <pre>...</pre> in .code-wrap with a copy button.
    content_html = re.sub(
        r"(<pre>.*?</pre>)",
        r'<div class="code-wrap"><button class="copy-btn" type="button" data-copy>Copy</button>\1</div>',
        content_html,
        flags=re.DOTALL,
    )

    # Wrap <table>...</table> in .table-wrap for rounded borders and horizontal scroll.
    content_html = re.sub(
        r"(<table>.*?</table>)",
        r'<div class="table-wrap">\1</div>',
        content_html,
        flags=re.DOTALL,
    )
    return content_html


def build_sidebar(active_slug: str) -> str:
    links = []
    for page in PAGES:
        cls = "nav-link active" if page["slug"] == active_slug else "nav-link"
        links.append(
            f'<a class="{cls}" href="{page["slug"]}.html">{html.escape(page["nav_title"])}</a>'
        )
    return "\n          ".join(links)


def build_pager(index: int) -> str:
    prev_page = PAGES[index - 1] if index > 0 else None
    next_page = PAGES[index + 1] if index + 1 < len(PAGES) else None
    parts = ['<nav class="pager" aria-label="Pagination">']
    if prev_page:
        parts.append(
            f'<a class="pager-card pager-prev" href="{prev_page["slug"]}.html">'
            f'<span class="pager-label">Previous</span>'
            f'<span class="pager-title">&larr; {html.escape(prev_page["nav_title"])}</span>'
            f"</a>"
        )
    else:
        parts.append("<div></div>")
    if next_page:
        parts.append(
            f'<a class="pager-card pager-next" href="{next_page["slug"]}.html">'
            f'<span class="pager-label">Next</span>'
            f'<span class="pager-title">{html.escape(next_page["nav_title"])} &rarr;</span>'
            f"</a>"
        )
    parts.append("</nav>")
    return "\n".join(parts)


def write_assets() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    css = """:root,
[data-theme="light"] {
  color-scheme: light;
  --bg: #ffffff;
  --bg-secondary: #f5f5f7;
  --bg-sidebar: #fbfbfd;
  --bg-elevated: rgba(255, 255, 255, 0.78);
  --bg-card: #f5f5f7;
  --bg-card-hover: #efeff4;
  --bg-code: #f5f5f7;
  --bg-inline-code: rgba(0, 0, 0, 0.05);
  --border: rgba(0, 0, 0, 0.08);
  --border-strong: rgba(0, 0, 0, 0.14);
  --text: #1d1d1f;
  --text-muted: #6e6e73;
  --text-tertiary: #86868b;
  --text-heading: #1d1d1f;
  --accent: #0071e3;
  --accent-hover: #0077ed;
  --accent-soft: rgba(0, 113, 227, 0.1);
  --accent-border: rgba(0, 113, 227, 0.22);
  --code-text: #1d1d1f;
  --inline-code-text: #1d1d1f;
  --success: #248a3d;
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.04);
  --shadow-card-hover: 0 8px 24px rgba(0, 0, 0, 0.06);
  --topbar-h: 52px;
  --sidebar-w: 264px;
  --toc-w: 224px;
  --radius: 14px;
  --radius-lg: 20px;
  --radius-pill: 980px;
  --ease-apple: cubic-bezier(0.25, 0.1, 0.25, 1);
  --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-display: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  /* Xcode Light syntax palette */
  --hl-keyword: #9b2393;
  --hl-string: #c41a16;
  --hl-comment: #6c7986;
  --hl-number: #1c00cf;
  --hl-type: #0b4f79;
  --hl-function: #326d74;
  --hl-property: #643820;
  --hl-tag: #0b4f79;
  --hl-attr: #836c28;
  --hl-meta: #643820;
  --hl-punctuation: #6e6e73;
}

[data-theme="dark"] {
  color-scheme: dark;
  --bg: #000000;
  --bg-secondary: #161617;
  --bg-sidebar: #0b0b0c;
  --bg-elevated: rgba(22, 22, 23, 0.78);
  --bg-card: #1c1c1e;
  --bg-card-hover: #242426;
  --bg-code: #161618;
  --bg-inline-code: rgba(255, 255, 255, 0.09);
  --border: rgba(255, 255, 255, 0.1);
  --border-strong: rgba(255, 255, 255, 0.16);
  --text: #f5f5f7;
  --text-muted: #a1a1a6;
  --text-tertiary: #86868b;
  --text-heading: #f5f5f7;
  --accent: #2997ff;
  --accent-hover: #40a5ff;
  --accent-soft: rgba(41, 151, 255, 0.15);
  --accent-border: rgba(41, 151, 255, 0.3);
  --code-text: #f5f5f7;
  --inline-code-text: #e5e5ea;
  --success: #30d158;
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.3);
  --shadow-card-hover: 0 10px 28px rgba(0, 0, 0, 0.45);
  /* Xcode Dark syntax palette */
  --hl-keyword: #fc5fa3;
  --hl-string: #fc6a5d;
  --hl-comment: #7f8c98;
  --hl-number: #d0bf69;
  --hl-type: #5dd8ff;
  --hl-function: #67b7a4;
  --hl-property: #a167e6;
  --hl-tag: #5dd8ff;
  --hl-attr: #d0bf69;
  --hl-meta: #fd8f3f;
  --hl-punctuation: #a1a1a6;
}

* {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
  scroll-padding-top: calc(var(--topbar-h) + 24px);
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-sans);
  font-size: 16px;
  letter-spacing: -0.011em;
  line-height: 1.62;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
  transition: background-color 0.25s var(--ease-apple), color 0.25s var(--ease-apple);
}

a {
  color: var(--accent);
  text-decoration: none;
  transition: color 0.18s var(--ease-apple);
}

a:hover {
  color: var(--accent-hover);
  text-decoration: underline;
  text-underline-offset: 2px;
}

/* Top Navbar */
.topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  height: var(--topbar-h);
  background: var(--bg-elevated);
  border-bottom: 1px solid var(--border);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  backdrop-filter: saturate(180%) blur(20px);
}

.topbar-inner {
  max-width: 1440px;
  margin: 0 auto;
  height: 100%;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.topbar-left,
.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.menu-btn {
  display: none;
  align-items: center;
  justify-content: center;
  background: var(--bg-card);
  border: 1px solid var(--border-strong);
  color: var(--text-heading);
  border-radius: var(--radius-pill);
  width: 32px;
  height: 32px;
  padding: 0;
  cursor: pointer;
  transition: background-color 0.18s var(--ease-apple), border-color 0.18s var(--ease-apple);
}

.menu-btn:hover {
  background: var(--bg-card-hover);
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--text-heading);
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 0.98rem;
  letter-spacing: -0.018em;
}

.brand:hover {
  color: var(--text-heading);
  text-decoration: none;
}

.brand img {
  width: 24px;
  height: 24px;
  display: block;
}

.version-pill {
  font-family: var(--font-sans);
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.01em;
  padding: 2px 9px;
  border-radius: var(--radius-pill);
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid var(--accent-border);
}

.search-wrap input {
  width: 196px;
  padding: 6px 13px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-strong);
  background: var(--bg-card);
  color: var(--text);
  font-family: var(--font-sans);
  font-size: 0.82rem;
  outline: none;
  transition: border-color 0.18s var(--ease-apple), background-color 0.18s var(--ease-apple);
}

.search-wrap input::placeholder {
  color: var(--text-tertiary);
}

.search-wrap input:focus {
  border-color: var(--accent);
  background: var(--bg);
}

.theme-toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-pill);
  background: transparent;
  border: 1px solid var(--border-strong);
  color: var(--text-muted);
  cursor: pointer;
  padding: 0;
  transition: background-color 0.18s var(--ease-apple), color 0.18s var(--ease-apple), border-color 0.18s var(--ease-apple);
}

.theme-toggle:hover {
  background: var(--bg-card);
  color: var(--text-heading);
}

.theme-toggle svg {
  width: 15px;
  height: 15px;
  display: block;
}

[data-theme="light"] .icon-sun,
[data-theme="dark"] .icon-moon {
  display: none;
}

.repo-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-strong);
  background: transparent;
  color: var(--text-muted);
  font-size: 0.82rem;
  font-weight: 500;
  letter-spacing: -0.008em;
  transition: background-color 0.18s var(--ease-apple), color 0.18s var(--ease-apple), border-color 0.18s var(--ease-apple);
}

.repo-link:hover {
  background: var(--bg-card);
  color: var(--text-heading);
  text-decoration: none;
}

/* Layout */
.layout {
  max-width: 1440px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr) var(--toc-w);
  gap: 28px;
  padding: 0 24px 0 0;
}

/* Sidebar */
.sidebar {
  position: sticky;
  top: var(--topbar-h);
  height: calc(100vh - var(--topbar-h));
  overflow-y: auto;
  padding: 24px 14px 32px 18px;
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border);
}

.sidebar::-webkit-scrollbar,
.toc::-webkit-scrollbar {
  width: 6px;
}

.sidebar::-webkit-scrollbar-track,
.toc::-webkit-scrollbar-track {
  background: transparent;
}

.sidebar::-webkit-scrollbar-thumb,
.toc::-webkit-scrollbar-thumb {
  background: var(--border-strong);
  border-radius: 999px;
}

.sidebar-section + .sidebar-section {
  margin-top: 24px;
}

.sidebar-heading {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-tertiary);
  padding: 0 12px 8px;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-link {
  display: block;
  padding: 6px 12px;
  border-radius: 8px;
  color: var(--text-muted);
  font-size: 0.875rem;
  font-weight: 500;
  letter-spacing: -0.01em;
  transition: background-color 0.16s var(--ease-apple), color 0.16s var(--ease-apple);
}

.nav-link:hover {
  color: var(--text-heading);
  background: var(--bg-card);
  text-decoration: none;
}

.nav-link.active {
  color: var(--accent);
  background: var(--accent-soft);
  font-weight: 600;
}

.nav-link.hidden {
  display: none;
}

.sidebar-backdrop {
  display: none;
}

/* Main Content */
.content {
  min-width: 0;
  padding: 36px 24px 80px;
  max-width: 860px;
  width: 100%;
  margin: 0 auto;
}

.prose h1 {
  font-family: var(--font-display);
  font-size: clamp(1.85rem, 3.2vw, 2.35rem);
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: -0.03em;
  color: var(--text-heading);
  margin: 0 0 18px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border);
}

.prose h1 code {
  font-size: 0.65em;
  vertical-align: middle;
}

.prose h2 {
  font-family: var(--font-display);
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.24;
  letter-spacing: -0.022em;
  color: var(--text-heading);
  margin: 42px 0 16px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}

.prose h3 {
  font-family: var(--font-display);
  font-size: 1.12rem;
  font-weight: 600;
  line-height: 1.35;
  letter-spacing: -0.016em;
  color: var(--text-heading);
  margin: 28px 0 10px;
}

.prose h4 {
  font-family: var(--font-display);
  font-size: 0.98rem;
  font-weight: 600;
  color: var(--text-heading);
  margin: 20px 0 8px;
}

.prose p {
  margin: 0 0 16px;
  color: var(--text);
}

.prose ul,
.prose ol {
  margin: 0 0 18px;
  padding-left: 22px;
}

.prose li {
  margin-bottom: 7px;
}

.prose hr {
  border: 0;
  border-top: 1px solid var(--border);
  margin: 32px 0;
}

.prose blockquote {
  margin: 18px 0 24px;
  padding: 14px 18px;
  border-radius: var(--radius);
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
  color: var(--text);
  font-size: 0.94rem;
}

.prose blockquote p:last-child {
  margin-bottom: 0;
}

.prose code {
  font-family: var(--font-mono);
  font-size: 0.84em;
  background: var(--bg-inline-code);
  border: 1px solid var(--border);
  padding: 2px 6px;
  border-radius: 6px;
  color: var(--inline-code-text);
}

/* Code Blocks & Highlight.js (Xcode Light / Dark) */
.code-wrap {
  position: relative;
  margin: 16px 0 24px;
}

.prose pre {
  margin: 0;
  padding: 18px 20px;
  background: var(--bg-code);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow-x: auto;
  font-family: var(--font-mono);
  font-size: 0.84rem;
  line-height: 1.6;
  color: var(--code-text);
}

.prose pre code {
  background: transparent;
  border: 0;
  padding: 0;
  color: inherit;
  font-size: inherit;
  border-radius: 0;
}

.prose pre code.hljs {
  display: block;
  background: transparent;
  padding: 0;
  color: var(--code-text);
}

.hljs-comment,
.hljs-quote { color: var(--hl-comment); font-style: italic; }
.hljs-keyword,
.hljs-selector-tag,
.hljs-subst { color: var(--hl-keyword); font-weight: 500; }
.hljs-string,
.hljs-doctag,
.hljs-regexp,
.hljs-template-tag { color: var(--hl-string); }
.hljs-number,
.hljs-literal,
.hljs-symbol,
.hljs-bullet { color: var(--hl-number); }
.hljs-type,
.hljs-built_in,
.hljs-class .hljs-title,
.hljs-title.class_,
.hljs-title.class_.inherited__ { color: var(--hl-type); }
.hljs-title.function_,
.hljs-function .hljs-title,
.hljs-section { color: var(--hl-function); }
.hljs-attr,
.hljs-attribute,
.hljs-property { color: var(--hl-property); }
.hljs-tag,
.hljs-name { color: var(--hl-tag); }
.hljs-tag .hljs-attr { color: var(--hl-attr); }
.hljs-meta,
.hljs-meta .hljs-keyword { color: var(--hl-meta); }
.hljs-punctuation,
.hljs-operator { color: var(--hl-punctuation); }
.hljs-params,
.hljs-variable { color: var(--code-text); }

.copy-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  background: var(--bg);
  border: 1px solid var(--border-strong);
  color: var(--text-muted);
  font-family: var(--font-sans);
  font-size: 0.72rem;
  font-weight: 500;
  padding: 4px 11px;
  border-radius: var(--radius-pill);
  cursor: pointer;
  z-index: 2;
  transition: color 0.16s var(--ease-apple), border-color 0.16s var(--ease-apple), background-color 0.16s var(--ease-apple);
}

.copy-btn:hover {
  color: var(--text-heading);
  border-color: var(--accent);
}

.copy-btn.copied {
  color: var(--success);
  border-color: var(--success);
}

/* Tables */
.table-wrap {
  overflow-x: auto;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  margin: 16px 0 24px;
  background: var(--bg);
}

.prose table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.prose th,
.prose td {
  text-align: left;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}

.prose th {
  background: var(--bg-secondary);
  color: var(--text-muted);
  font-size: 0.76rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.prose tr:last-child td {
  border-bottom: none;
}

/* Pagination */
.pager {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
  margin-top: 48px;
  padding-top: 28px;
  border-top: 1px solid var(--border);
}

.pager-card {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 16px 20px;
  border-radius: 16px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text);
  transition: background-color 0.18s var(--ease-apple), border-color 0.18s var(--ease-apple), transform 0.18s var(--ease-apple), box-shadow 0.18s var(--ease-apple);
}

.pager-card:hover {
  background: var(--bg-card-hover);
  border-color: var(--accent-border);
  transform: translateY(-2px);
  box-shadow: var(--shadow-card-hover);
  text-decoration: none;
}

.pager-next {
  text-align: right;
}

.pager-label {
  font-size: 0.72rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-tertiary);
}

.pager-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--accent);
}

/* Footer */
.site-footer {
  margin-top: 36px;
  padding-top: 22px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-size: 0.84rem;
  color: var(--text-muted);
}

.footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.footer-links a {
  color: var(--text-muted);
}

.footer-links a:hover {
  color: var(--text-heading);
}

/* Table of Contents */
.toc {
  position: sticky;
  top: var(--topbar-h);
  height: calc(100vh - var(--topbar-h));
  overflow-y: auto;
  padding: 36px 0 32px 12px;
}

.toc-heading {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-tertiary);
  margin-bottom: 10px;
}

.toc ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

.toc ul ul {
  padding-left: 12px;
}

.toc li {
  margin: 3px 0;
}

.toc a {
  display: block;
  font-size: 0.8rem;
  color: var(--text-muted);
  line-height: 1.45;
  padding: 3px 0;
  transition: color 0.16s var(--ease-apple);
}

.toc a:hover,
.toc a.active {
  color: var(--accent);
  text-decoration: none;
}

.toc a.active {
  font-weight: 600;
}

/* Responsive */
@media (max-width: 1120px) {
  .layout {
    grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
  }
  .toc {
    display: none;
  }
}

@media (max-width: 820px) {
  .topbar-inner {
    padding: 0 16px;
  }
  .menu-btn {
    display: inline-flex;
  }
  .search-wrap {
    display: none;
  }
  .layout {
    grid-template-columns: minmax(0, 1fr);
    padding: 0;
  }
  .content {
    padding: 28px 18px 64px;
  }
  .sidebar {
    position: fixed;
    top: var(--topbar-h);
    left: 0;
    width: var(--sidebar-w);
    z-index: 45;
    padding: 20px 14px;
    transform: translateX(-100%);
    transition: transform 0.22s var(--ease-apple);
  }
  .sidebar.open {
    transform: translateX(0);
  }
  .sidebar-backdrop.open {
    display: block;
    position: fixed;
    inset: var(--topbar-h) 0 0 0;
    background: rgba(0, 0, 0, 0.35);
    -webkit-backdrop-filter: blur(4px);
    backdrop-filter: blur(4px);
    z-index: 40;
  }
  .pager {
    grid-template-columns: 1fr;
  }
}
"""

    js = """(function () {
  var root = document.documentElement;
  var themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
      var next = current === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try {
        localStorage.setItem("gsb-theme", next);
      } catch (e) {}
    });
  }

  var menuBtn = document.getElementById("menu-toggle");
  var sidebar = document.getElementById("sidebar");
  var backdrop = document.getElementById("sidebar-backdrop");
  function toggleSidebar(force) {
    if (!sidebar || !backdrop) return;
    var open = typeof force === "boolean" ? force : !sidebar.classList.contains("open");
    sidebar.classList.toggle("open", open);
    backdrop.classList.toggle("open", open);
  }
  if (menuBtn) {
    menuBtn.addEventListener("click", function () {
      toggleSidebar();
    });
  }
  if (backdrop) {
    backdrop.addEventListener("click", function () {
      toggleSidebar(false);
    });
  }
  if (sidebar) {
    sidebar.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        toggleSidebar(false);
      });
    });
  }

  var searchInput = document.getElementById("nav-search");
  if (searchInput) {
    searchInput.addEventListener("input", function () {
      var q = searchInput.value.trim().toLowerCase();
      document.querySelectorAll("#sidebar-nav .nav-link").forEach(function (link) {
        var match = !q || link.textContent.toLowerCase().indexOf(q) !== -1;
        link.classList.toggle("hidden", !match);
      });
    });
  }

  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var pre = btn.parentElement && btn.parentElement.querySelector("pre");
      var text = pre ? pre.textContent || "" : "";
      if (!navigator.clipboard) return;
      navigator.clipboard.writeText(text).then(function () {
        btn.textContent = "Copied!";
        btn.classList.add("copied");
        setTimeout(function () {
          btn.textContent = "Copy";
          btn.classList.remove("copied");
        }, 1600);
      }).catch(function () {
        btn.textContent = "Error";
      });
    });
  });

  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  if (tocLinks.length) {
    var headings = tocLinks
      .map(function (a) {
        var id = decodeURIComponent(a.getAttribute("href").slice(1));
        return { link: a, el: document.getElementById(id) };
      })
      .filter(function (item) {
        return item.el !== null;
      });

    function onScroll() {
      var scrollY = window.scrollY + 100;
      var active = headings[0];
      for (var i = 0; i < headings.length; i++) {
        if (headings[i].el.offsetTop <= scrollY) {
          active = headings[i];
        }
      }
      tocLinks.forEach(function (a) {
        a.classList.remove("active");
      });
      if (active) active.link.classList.add("active");
    }

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }
})();
"""

    (ASSETS_DIR / "style.css").write_text(css, encoding="utf-8")
    (ASSETS_DIR / "app.js").write_text(js, encoding="utf-8")


def main() -> None:
    write_assets()
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    for idx, page in enumerate(PAGES):
        raw_md = page["source"].read_text(encoding="utf-8")
        processed_md = rewrite_links(raw_md, is_readme=(page["slug"] == "index"))

        md = markdown.Markdown(
            extensions=[
                "fenced_code",
                "tables",
                "toc",
                "sane_lists",
            ],
            extension_configs={
                "toc": {"permalink": False, "toc_depth": "2-3"},
            },
        )
        content_html = postprocess_html(md.convert(processed_md))
        toc_html = md.toc or ""

        rendered = HTML_TEMPLATE.format(
            page_title=html.escape(page["title"]),
            meta_description=html.escape(page["description"]),
            repo_url=REPO_URL,
            sidebar_links=build_sidebar(page["slug"]),
            content_html=content_html,
            pager_html=build_pager(idx),
            toc_html=toc_html,
        )
        out_path = DOCS_DIR / f'{page["slug"]}.html'
        out_path.write_text(rendered, encoding="utf-8")
        print(f"Generated {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
