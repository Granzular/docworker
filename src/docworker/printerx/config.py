import os,logging

logger = logging.getLogger(__name__)

HTML_DIR = "html_temp"
PDF_DIR = "pdf_output"

ALLOWED_EXTENSIONS = [".py", ".js", ".java", ".c", ".cpp", ".txt"]

STYLE = "friendly"
FONT_FAMILY = "'JetBrains Mono', Consolas, monospace"
FONT_SIZE = "14px"
FONT_WEIGHT = "600"
LINE_HEIGHT = "1.4"
DPI = 400

WKHTML = "wkhtmltopdf"

ADD_HEADER = False  # if True, a header would be added to the output
HEADER_TEMPLATE = "" # for loading template
ADD_TIMESTAMP = False # whether to include a timestamp in the header