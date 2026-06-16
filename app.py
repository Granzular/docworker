"""
Simple Documentation Server

Dependencies:

    pip install flask markdown pygments

Directory:

    docs/
    ├── index.md
    ├── guide.md
    ├── api/
    │   ├── README.md
    │   └── auth.md
    └── images/
        └── logo.png

Routes:

    /                   -> index.md / index.html / README.md / listing
    /guide              -> guide.md
    /api                -> api/index.md or README.md
    /assets/...         -> static assets from docs root
    /_refresh           -> clear caches

"""

import re
import time
from pathlib import Path
from urllib.parse import urlparse

from flask import (
    Flask,
    abort,
    render_template_string,
    send_file,
)

from markdown import Markdown
from pygments.formatters import HtmlFormatter

# ============================================================
# CONFIGURATION
# ============================================================

DOCS_ROOT = Path(".")

HOST = "127.0.0.1"
PORT = 5000
DEBUG = True

ENABLE_CACHE = True

CONTENT_CACHE_TTL = 300      # 5 min
SIDEBAR_CACHE_TTL = 1800     # 30 min

# ============================================================
# MARKDOWN
# ============================================================

MARKDOWN_EXTENSIONS = [
    "abbr",
    "admonition",
    "attr_list",
    "def_list",
    "fenced_code",
    "footnotes",
    "md_in_html",
    "meta",
    "nl2br",
    "sane_lists",
    "smarty",
    "tables",
    "toc",
    "wikilinks",
    "codehilite",
]

MARKDOWN_EXTENSION_CONFIGS = {
    "codehilite": {
        "guess_lang": False,
        "linenums": False,
        "css_class": "highlight",
    }
}

PYGMENTS_CSS = HtmlFormatter().get_style_defs(".highlight")

# ============================================================
# APP
# ============================================================

app = Flask(__name__)

# ============================================================
# CACHE
# ============================================================

CONTENT_CACHE = {}

SIDEBAR_CACHE = None
SIDEBAR_CACHE_EXPIRES = 0

# ============================================================
# TEMPLATE
# ============================================================

PAGE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{{ title }}</title>

<style>

:root {
    --bg: #ffffff;
    --text: #222;
    --border: #ddd;
    --link: #0366d6;
    --sidebar-bg: #fafafa;
}

@media (prefers-color-scheme: dark) {
    :root {
        --bg: #111;
        --text: #ddd;
        --border: #333;
        --link: #58a6ff;
        --sidebar-bg: #181818;
    }
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, sans-serif;
    display: flex;
}

.sidebar {
    width: 280px;
    height: 100vh;
    overflow-y: auto;
    border-right: 1px solid var(--border);
    background: var(--sidebar-bg);
    padding: 1rem;
}

.content {
    flex: 1;
    max-width: 1200px;
    padding: 2rem;
}

a {
    color: var(--link);
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

.sidebar ul {
    list-style: none;
    padding-left: 1rem;
}

.sidebar li {
    margin: .3rem 0;
}

.active {
    font-weight: bold;
}

.breadcrumbs {
    margin-bottom: 1.5rem;
    color: #888;
}

pre {
    overflow-x: auto;
}

table {
    border-collapse: collapse;
}

th, td {
    border: 1px solid var(--border);
    padding: .5rem;
}

img {
    max-width: 100%;
}

.toc {
    border: 1px solid var(--border);
    padding: 1rem;
    margin-bottom: 2rem;
}

{{ pygments_css }}

</style>
</head>
<body>

<div class="sidebar">
    <h3>Documentation</h3>
    {{ sidebar|safe }}
</div>

<div class="content">

<div class="breadcrumbs">
{{ breadcrumbs|safe }}
</div>

{% if toc %}
<div class="toc">
<strong>Table of Contents</strong>
{{ toc|safe }}
</div>
{% endif %}

{{ content|safe }}

</div>

</body>
</html>
"""

# ============================================================
# HELPERS
# ============================================================

def secure_path(relative_path: str) -> Path:
    path = (DOCS_ROOT / relative_path).resolve()

    try:
        path.relative_to(DOCS_ROOT.resolve())
    except ValueError:
        abort(404)

    return path


def humanize(name: str) -> str:
    return (
        name.replace("-", " ")
        .replace("_", " ")
        .title()
    )


def cache_get(cache, key):
    if not ENABLE_CACHE:
        return None

    item = cache.get(key)

    if not item:
        return None

    if time.time() > item["expires"]:
        cache.pop(key, None)
        return None

    return item["value"]


def cache_set(cache, key, value, ttl):
    if not ENABLE_CACHE:
        return

    cache[key] = {
        "value": value,
        "expires": time.time() + ttl,
    }

# ============================================================
# LINK REWRITING
# ============================================================

HREF_PATTERN = re.compile(r'href="([^"]+)"')


def normalize_href(current_doc: Path, href: str):

    if not href:
        return href

    if href.startswith("#"):
        return href

    parsed = urlparse(href)

    if parsed.scheme:
        return href

    path_part = parsed.path
    fragment = parsed.fragment

    if not (
        path_part.endswith(".md")
        or path_part.endswith(".html")
    ):
        return href

    current_rel = current_doc.relative_to(DOCS_ROOT)

    target = (
        current_rel.parent / path_part
    ).resolve()

    try:
        target = target.relative_to(DOCS_ROOT.resolve())
    except Exception:
        return href

    target = Path(target)

    if target.stem.lower() in ("index", "readme"):
        target = target.parent
    else:
        target = target.with_suffix("")

    url = "/" + target.as_posix().strip("/")

    if url == "":
        url = "/"

    if fragment:
        url += f"#{fragment}"

    return url


def rewrite_links(html: str, current_doc: Path):

    def replace(match):
        href = match.group(1)

        return f'href="{normalize_href(current_doc, href)}"'

    return HREF_PATTERN.sub(replace, html)

# ============================================================
# SIDEBAR
# ============================================================

def build_sidebar_tree(directory, current_path, base=""):

    html = ["<ul>"]

    entries = sorted(directory.iterdir())

    for entry in entries:

        if entry.name.startswith("."):
            continue

        rel = (Path(base) / entry.name).as_posix()

        if entry.is_dir():

            active = (
                current_path == rel
                or current_path.startswith(rel + "/")
            )

            cls = "active" if active else ""

            html.append(
                f'<li><a class="{cls}" href="/{rel}">{humanize(entry.name)}</a>'
            )

            html.append(
                build_sidebar_tree(
                    entry,
                    current_path,
                    rel,
                )
            )

            html.append("</li>")

        elif entry.suffix in (".md", ".html"):

            if entry.stem.lower() in ("index", "readme"):
                continue

            route = str(
                Path(rel).with_suffix("")
            )

            cls = (
                "active"
                if current_path == route
                else ""
            )

            html.append(
                f'<li><a class="{cls}" href="/{route}">{humanize(entry.stem)}</a></li>'
            )

    html.append("</ul>")

    return "".join(html)


def build_sidebar(current_path):

    global SIDEBAR_CACHE
    global SIDEBAR_CACHE_EXPIRES

    now = time.time()

    if (
        ENABLE_CACHE
        and SIDEBAR_CACHE
        and now < SIDEBAR_CACHE_EXPIRES
    ):
        return SIDEBAR_CACHE

    html = build_sidebar_tree(
        DOCS_ROOT,
        current_path,
    )

    SIDEBAR_CACHE = html
    SIDEBAR_CACHE_EXPIRES = (
        now + SIDEBAR_CACHE_TTL
    )

    return html

# ============================================================
# BREADCRUMBS
# ============================================================

def build_breadcrumbs(path):

    if not path:
        return '<a href="/">Home</a>'

    crumbs = ['<a href="/">Home</a>']

    parts = path.split("/")

    current = []

    for part in parts:
        current.append(part)

        crumbs.append(
            f'<a href="/{"/".join(current)}">{humanize(part)}</a>'
        )

    return " / ".join(crumbs)

# ============================================================
# DIRECTORY LISTING
# ============================================================

def render_directory_listing(directory, route_path):

    items = []

    for entry in sorted(directory.iterdir()):

        if entry.name.startswith("."):
            continue

        href = (
            Path(route_path) / entry.name
        ).as_posix()

        if entry.is_dir():
            items.append(
                f'<li><a href="/{href}">{entry.name}/</a></li>'
            )

        elif entry.suffix in (".md", ".html"):
            items.append(
                f'<li><a href="/{Path(href).with_suffix("")}">{entry.name}</a></li>'
            )

    return (
        "<h1>Directory Listing</h1>"
        "<ul>"
        + "".join(items)
        + "</ul>"
    )

# ============================================================
# MARKDOWN RENDERING
# ============================================================

def render_markdown(path: Path):

    cache_key = str(path)

    cached = cache_get(
        CONTENT_CACHE,
        cache_key,
    )

    if cached:
        return cached

    md = Markdown(
        extensions=MARKDOWN_EXTENSIONS,
        extension_configs=MARKDOWN_EXTENSION_CONFIGS,
    )

    text = path.read_text(
        encoding="utf-8"
    )

    html = md.convert(text)

    html = rewrite_links(
        html,
        path.resolve(),
    )

    result = {
        "html": html,
        "toc": md.toc,
    }

    cache_set(
        CONTENT_CACHE,
        cache_key,
        result,
        CONTENT_CACHE_TTL,
    )

    return result

# ============================================================
# CONTENT RESOLUTION
# ============================================================

def resolve_content(route_path):

    route_path = route_path.strip("/")

    if route_path:

        md = secure_path(
            route_path + ".md"
        )

        html = secure_path(
            route_path + ".html"
        )

        if md.exists():
            return "markdown", md

        if html.exists():
            return "html", html

    directory = secure_path(route_path)

    if directory.exists() and directory.is_dir():

        for name in (
            "index.md",
            "index.html",
            "README.md",
            "README.html",
        ):

            candidate = directory / name

            if candidate.exists():

                if candidate.suffix == ".md":
                    return "markdown", candidate

                return "html", candidate

        return "directory", directory

    abort(404)

# ============================================================
# ROUTES
# ============================================================

@app.route("/assets/<path:asset_path>")
def assets(asset_path):

    path = secure_path(asset_path)

    if not path.exists():
        abort(404)

    return send_file(path)


@app.route("/_refresh")
def refresh():

    CONTENT_CACHE.clear()

    global SIDEBAR_CACHE
    global SIDEBAR_CACHE_EXPIRES

    SIDEBAR_CACHE = None
    SIDEBAR_CACHE_EXPIRES = 0

    return "Cache cleared"


@app.route("/", defaults={"page_path": ""})
@app.route("/<path:page_path>")
def page(page_path):

    kind, target = resolve_content(
        page_path
    )

    if kind == "html":
        return send_file(target)

    if kind == "directory":

        content = render_directory_listing(
            target,
            page_path,
        )

        toc = ""

    else:

        rendered = render_markdown(
            target
        )

        content = rendered["html"]
        toc = rendered["toc"]

    return render_template_string(
        PAGE_TEMPLATE,
        title=target.stem,
        content=content,
        toc=toc,
        sidebar=build_sidebar(page_path),
        breadcrumbs=build_breadcrumbs(page_path),
        pygments_css=PYGMENTS_CSS,
    )

# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    #DOCS_ROOT.mkdir(
    #   parents=True,
    #    exist_ok=True,
    #)

    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG,
    )
