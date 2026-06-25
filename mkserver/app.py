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

from flask import (
    Flask,
    abort,
    render_template_string,
    send_file,
)

from mkserver.utils import *
from mkserver.config import *
import argparse

app = Flask(__name__)


# ROUTES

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
    
    PAGE_TEMPLATE = get_page_template()

    return render_template_string(
        PAGE_TEMPLATE,
        title=target.stem,
        content=content,
        toc=toc,
        sidebar=build_sidebar(page_path),
        breadcrumbs=build_breadcrumbs(page_path),
        pygments_css=PYGMENTS_CSS,
    )



def main(args):
    HOST = args.host if args.host else HOST
    PORT = args.port if args.port else PORT

    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG,
    )


if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(description="docworker markdown server")
    build_parser(parser)

    args = parser.parse_args()
    main(args)