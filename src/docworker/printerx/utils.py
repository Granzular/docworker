from .config import ALLOWED_EXTENSIONS

def build_parser(parser):
    parser.description = f"""
    PrinterX. Converts source code to pdf. The command creates an output folder pdf_output/ that stores all the output file(pdf)\n
    Supported file Extensions: {ALLOWED_EXTENSIONS}
    
    """
    
    parser.add_argument(
        "-d", "--dirs",
        nargs="+",
        default=["."],
        help="Directories to search for source files (default = current directory)"
    )
    parser.add_argument("-f","--files",
        nargs="*",
        help="provide one or more Files to convert",
    )

    parser.add_argument("-e","--extensions",
        nargs="*",
        default=["*"],
        help="provide one or more file extension to target (e.g .py .txt .java)"
    )

    parser.add_argument("--header",
        help="provide a path pointing to a file containing a header text to be added to the output"
    )

    parser.add_argument("--timestamp",
        action="store_true",
        help="add timestamp to header"
    )
