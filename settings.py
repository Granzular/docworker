from pathlib import Path
from pygments.formatters import HtmlFormatter
import logging, argparse

parser = argparse.ArgumentParser(description="Docworker server")
parser.add_argument("--dir",help="directory containing markdown",default=".")
parser.add_argument("--host",default="127.0.0.1")
parser.add_argument("--port",default=5000)
args = parser.parse_args()

logger = logging.getLogger("__main__")



DOCS_ROOT = Path(args.dir)
BASE_DIR = Path(__file__).resolve().parent

HOST = args.host
PORT = args.port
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


# CACHE

CONTENT_CACHE = {}

SIDEBAR_CACHE = None
SIDEBAR_CACHE_EXPIRES = 0
