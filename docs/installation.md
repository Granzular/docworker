# Installation

This guide explains how to install DocWorker using either PyPI or from source.

---

# Requirements

Before installing DocWorker, ensure you have:

* Python 3.10 or later
* pip

Verify your Python installation:

```bash
python --version
```

---

# Install from PyPI (Recommended)

Install the latest stable release directly from PyPI:

```bash
pip install docworker
```

Verify the installation:

```bash
docworker --version
```

or

```bash
python -m docworker --version
```

If the version is displayed, the installation was successful.

---

# Install from Source

Clone the repository:

```bash
git clone https://github.com/Granzular/docworker.git
```

Navigate into the project directory:

```bash
cd docworker
```

Build the package:

```bash
python -m build
```

Install the generated wheel:

```bash
pip install dist/*.whl
```

Alternatively, install in editable mode for development:

```bash
pip install -e .
```

---

# Upgrading

To upgrade to the latest release:

```bash
pip install --upgrade docworker
```

---

# Uninstalling

Remove DocWorker from your environment:

```bash
pip uninstall docworker
```

---

# Troubleshooting

## Command not found

Ensure Python's Scripts (Windows) or bin (Linux/macOS) directory is included in your system PATH.

---

## ModuleNotFoundError

Confirm that DocWorker was installed into the currently active Python environment.

---

## Permission denied

Try installing within a virtual environment or use the appropriate permissions for your operating system.

---

# Next Steps

Once DocWorker is installed, continue with the **User Guide** to learn how to use the application.
