from printerx.config import ALLOWED_EXTENSIONS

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