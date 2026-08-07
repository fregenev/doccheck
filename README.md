#  DocCheck CLI

[![License: MIT](https://shields.io)](https://opensource.org)
[![Python Version](https://shields.io)](https://python.org)

A blazing fast, multi-threaded command-line utility to hunt down and expose dead or broken links within your Markdown documentation files.

## Features

-  **Multi-Threaded**: Pings dozens of links concurrently rather than one-by-one.
-  **Smart Pings**: Uses rapid `HEAD` server requests first to save bandwidth, falling back gracefully to `GET` requests only when required.
-  **User-Agent Spoofing**: Mimics regular browser sessions to avoid false positives caused by anti-bot firewalls.
-  **CI/CD Ready**: Returns explicit terminal failure status codes (`exit 1`), making it perfect for integration into automated GitHub Workflow workflows.

## Installation

To test and run this tool locally from any directory on your computer, clone your project repository and run an editable installation:

```bash
# Clone the repository
git clone https://github.com/fregenev/doccheck.git
cd doccheck

# Install the project globally onto your machine
pip install -e .
```

##  Usage

Simply execute the tool from any project folder containing documentation.

```bash
# Scan the current directory and all subfolders
doccheck

# Scan a specific documentation path
doccheck ./docs

# Speed up scanning by specifying more parallel worker threads
doccheck . --workers 20
```
Test file example
test.md and TROUBLESHOOT.md

Run python doccheck.py in your terminal.

### Output Example

```text
 Scanning for Markdown files in: /Users/dev/project
 Found 42 links. Validating targets simultaneously...

Scan Report Summary:
 Found 1 broken link(s):

    File: docs/setup.md (Line 14)
      URL:  https://example-broken-link.com
      Issue: Status [404]
```



```yaml
name: Check Docs for Dead Links

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  link-checker:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.x'

      - name: Install DocCheck Tool
        run: pip install git+https://github.com

      - name: Execute Link Scan
        run: doccheck .
```

##  License

This project is licensed under the MIT License - see the LICENSE file for details.