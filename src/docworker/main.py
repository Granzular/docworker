#!/usr/bin/env python3

"""
The docworker central utility to manage all apps and services of docworker

"""

from docworker import mkserver, printerx
import argparse

__version__ = "v0.0.1-alpha"

def app():
    parser = argparse.ArgumentParser(description="Docworker central utility. In the name of the Emperor...")
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    subparsers = parser.add_subparsers(dest="command",required=True)

    # commands
    p = subparsers.add_parser("mkserver")
    mkserver.utils.build_parser(p) 

    p = subparsers.add_parser("printerx")
    printerx.utils.build_parser(p)


    args = parser.parse_args()


    # route commands

    if args.command == "mkserver":
        mkserver.app.main(args)

    elif args.command == "printerx":
        printerx.app.main(args)
    

if __name__ == "__main__":
    app()
