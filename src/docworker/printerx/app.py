import os, shutil, sys
import subprocess
from datetime import datetime
from pygments import highlight
from pygments.lexers import get_lexer_for_filename, TextLexer
from pygments.formatters import HtmlFormatter
import argparse
from .config import *
from .utils import build_parser


# ----------------- FUNCTIONS -----------------
def generate_html(file_path, html_path, student_info):
    """Generate syntax-highlighted HTML."""
    try:

        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
    except FileNotFoundError as err:
        print(f"The file: {file_path} was not found.")
        clean_up(1)
    except Exception as err:
        print(f"An Error occurred while attempting to open file: {file_path}")
        clean_up(1)

    buffer = '' # the whole code file text

    # Add optional Header Text to file

    if ADD_HEADER:
        header_text = HEADER_TEMPLATE
        if ADD_TIMESTAMP:
            header_text += "\n" + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        buffer += header_text # add header text to buffer
    
    buffer += code

    # Lexer detection
    try:
        lexer = get_lexer_for_filename(file_path)
    except Exception:
        lexer = TextLexer()

    # Pygments formatter
    formatter = HtmlFormatter(
        linenos=None,
        cssclass="highlight",
        style=STYLE
    )
    pygments_css = formatter.get_style_defs('.highlight')

    # Custom CSS
    custom_css = f"""
    <style>
    {pygments_css}
    body {{
        font-family: {FONT_FAMILY};
        margin: 10px;
        border: solid 1px #777;
    }}
    .highlight pre {{
        font-size: {FONT_SIZE} !important;
        font-weight: {FONT_WEIGHT} !important;
        line-height: {LINE_HEIGHT} !important;
        white-space: pre-wrap !important;
        word-break: break-word !important;
        background-color: #fff !important;
        padding-left: 5px;
    }}
    </style>
    """

    html_content = f"""
    <html>
    <head>{custom_css}</head>
    <body>
    <div style="
    background: #eeeeee;
    border-bottom: 1px solid #cfcfcf;
    padding: 6px 10px;
    font-family: Consolas, monospace;
    font-size: 13px;
    font-weight: 500;
    color: #000;
">
    File &nbsp; Edit &nbsp; Format &nbsp; Run &nbsp; Options &nbsp; Window &nbsp; Help
</div>

        {highlight(buffer, lexer, formatter)}
    </body>
    </html>
    """

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)


def generate_pdf(html_path, pdf_path):
    """Convert HTML to PDF using wkhtmltopdf."""
    subprocess.run([
        WKHTML,
        "--enable-local-file-access",
        "--disable-smart-shrinking",
        "--dpi", str(DPI),
        "-s", "A4",
        "-O", "Portrait",
        html_path,
        pdf_path
    ], check=True)


def process_file(file_path, student_info):
    base = os.path.splitext(os.path.basename(file_path))[0]
    html_path = os.path.join(HTML_DIR, base + "_output" + ".html")
    pdf_path = os.path.join(PDF_DIR, base + "_output" + ".pdf")

    generate_html(file_path, html_path, student_info)
    generate_pdf(html_path, pdf_path)
    print(f"Created: {pdf_path}")


def find_files(directories, extensions):
    """Recursively search directories for allowed files."""
    found = []
    for directory in directories:
        for root, _, files in os.walk(directory):
            for f in files:
                if any(f.endswith(ext) for ext in extensions):
                    found.append(os.path.join(root, f))
    return found

def clean_up(code):
    shutil.rmtree(HTML_DIR)
    sys.exit(code)





# PROGRAM ENTRY #

def main(args):

    if args.extensions:
        ALLOWED_EXTENSIONS = args.extensions
    if args.header:
        global ADD_HEADER
        global HEADER_TEMPLATE
        global ADD_TIMESTAMP
        if args.timestamp:
            ADD_TIMESTAMP = True
       
        ## check file existence
        try:
            with open(args.header,'r') as fd:
                HEADER_TEMPLATE = str(fd.read())
                ADD_HEADER = True
        except FileNotFoundError as err:
            logger.critical(err)
            logger.critical("header ommitted")
        except Exception as err:
            logger.critical(err)
            logger.critical("header ommitted")

    if args.files:
        files_to_process = args.files
    else:
        files_to_process = find_files(args.dirs, ALLOWED_EXTENSIONS)

    if not files_to_process:
        print("No source files with allowed extensions found.")
        return

    for file_path in files_to_process:
        # SETUP DIRECTORIES
        os.makedirs(HTML_DIR, exist_ok=True)
        os.makedirs(PDF_DIR, exist_ok=True)
        # Process files
        process_file(file_path, {})

    print("All files processed.")
    clean_up(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate PDFs from source code with headers.")
    build_parser(parser)
    args = parser.parse_args()
    main(args)