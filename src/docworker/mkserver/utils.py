import re
import time
from pathlib import Path
from urllib.parse import urlparse
from flask import abort
from markdown import Markdown
from pygments.formatters import HtmlFormatter

from .config import *


## ARGUMENT PARSER

def build_parser(parser):
    parser.add_argument("--dir",help="directory containing markdown",default=".")
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",default=5000)

    


def get_page_template(name=None):

    buff = ""

    if name:
        ...
    else:
        name = "default.html"
    try:
        with open(BASE_DIR / "templates" / name,"r") as fd:
            buff = str(fd.read())
    except FileNotFoundError as err:
        logger.critical(f"{__file__}: {name} file not found\n BASE_DIR: {BASE_DIR}")
        abort(500)
    return buff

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


# LINK REWRITING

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


# SIDEBAR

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


# BREADCRUMBS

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


# DIRECTORY LISTING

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