# User Guide

Welcome to the DocWorker User Guide.

This guide provides a high-level overview of DocWorker and introduces its two primary applications:

* **MkServer** — A lightweight documentation server for viewing Markdown-based documentation through a web interface.
* **PrinterX** — A document processing utility for converting and manipulating supported document formats.


---

# Understanding DocWorker

DocWorker bundles multiple document-related utilities into a single package.

Each utility can be used independently from the command line.

```
docworker
├── mkserver
└── printerx
```

Both applications have their own commands and workflows but share the same installation.

---

# MkServer

## Overview

MkServer provides a local web server for viewing project documentation.

Instead of reading Markdown files directly, MkServer renders them into a searchable documentation website.

Typical use cases include:

* Viewing project documentation locally
* Browsing Markdown files
* Hosting project documentation
* Reading API documentation
* Sharing documentation during development

---

## Starting the Server

Launch the documentation server:

```bash
docworker mkserver 
```

The server starts on the default host(127.0.0.1) and port(5000).

Open your browser and navigate to:

```
http://localhost:5000
```

You can specify host and port using
docworker mkserver --host <host> --port <port>
e.g:
```bash
docworker mkserver --host 0.0.0.0 --port 8000
```

 **You can stop the server with Ctrl-C**

---

## What You Can Do

MkServer provides features such as:

* Markdown rendering
* Sidebar navigation
* Automatic table of contents
* Syntax highlightin

---

## Typical Workflow

1. Create or collect Markdown documentation.
2. Start MkServer.
3. Open the documentation in your browser.
4. Navigate using the sidebar or search.
5. Stop the server when finished.

---

# PrinterX

## Overview

PrinterX provides tools for processing and transforming source code to pdf while adding an editor window.


---

## Basic Usage

Most PrinterX commands follow the format:

```bash
docworker printerx [options] [target]

```

### passing file names

```bash
docworker printerx --files file1 file2

```

### specifying whole directories


```bash
docworker printerx --dirs <directory_path> -e [.ext1 .ext2 ...]

```
Example:
```bash
docworker printerx --dirs docs -e .py .java

```

if --dirs and --files flags are absent, then printerx defaults to the current directory, and processes all 
source codes in that directory.
The -e specifies file extensions to target, you can provide one or more. if omitted it will default to supported extensions;
It is recommended to use -e

i.e

```bash
docworker printerx

```
Supported file Extensions: '.py',
'.js', '.java', '.c', '.cpp', '.txt', '.toml'

---

### adding a header and timestamp
A header is a block of text to be dynamically added to each output. 
To achieve this, a file is created containing the header text, then passed using the --header 
The --timestamp is optional, and should only be added if you want a timestamp appended to the header text

```bash
docworker printerx --dirs <directory_path> --header header.txt --timestamp

```

## Typical Workflow

1. Prepare the source document.
2. Select the desired option.
3. Execute the command.
4. Review the generated output.

---

# Getting Help

Display general help:

```bash
docworker --help
```

Display help for MkServer:

```bash
docworker mkserver --help
```

Display help for PrinterX:

```bash
docworker printerx --help
```

For detailed syntax and available options, consult the **Command Reference**.

---

# Next Steps

After becoming familiar with the basic workflow, continue with:

* Command Reference
* Configuration Guide
* Examples
* Frequently Asked Questions
