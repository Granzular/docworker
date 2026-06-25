from pathlib import Path
from pygments.formatters import HtmlFormatter
import logging


logger = logging.getLogger("__main__")



DOCS_ROOT = Path(".")
BASE_DIR = Path(__file__).resolve().parent

HOST = "127.0.0.1"
PORT = 5000
DEBUG = True

ENABLE_CACHE = True

CONTENT_CACHE_TTL = 300      # 5 min
SIDEBAR_CACHE_TTL = 1800     # 30 min


# MARKDOWN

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


# CACHE

CONTENT_CACHE = {}

SIDEBAR_CACHE = None
SIDEBAR_CACHE_EXPIRES = 0
