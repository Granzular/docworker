import os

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

# Student info template 

STUDENT_INFO = {
    "name": "JOHN DOE",
    "matric": "AAA/00/000",
    "department": "DEPARTMENT"
}

HEADER_TEMPLATE = """\
NAME: {name}
MATRIC NO: {matric}
DEPARTMENT: {department}
File: {filename}
Generated: {timestamp}
--------------------------
"""

# ----------------- SETUP DIRECTORIES -----------------
os.makedirs(HTML_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)