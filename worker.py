#!/usr/bin/env python3

"""
The docworker central utility to manage all apps and services of docworker

"""

import mkserver.app
import mkserver.utils
import printerx.app
import argparse

parser = argparse.ArgumentParser(description="Docworker central utility. In the name of the Emperor...")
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
