# Compress PDF tools

A lightweight Python tool that watches a folder and automatically compresses any PDF dropped into it, saving the result to a separate output folder.

Drop a PDF in → get a smaller PDF out. No manual steps.

## Features

- Watches a folder in real time for new PDFs
- Compresses using [Ghostscript](https://www.ghostscript.com/) — industry-standard, handles text, vectors, and images correctly
- Configurable quality presets and DPI
- Logs original size, compressed size, and reduction ratio to console
- Cross-platform: Windows, macOS, Linux

## Requirements

- Python 3.9+
- [Ghostscript](https://www.ghostscript.com/releases/) installed and on PATH

## Installation

**1. Clone the repo**

```bash
git clone ren-tao01/compress-pdf-tool
cd compress-pdf-tool
```

**2. Install Python dependencies**

```bash
pip install -r requirements.txt
```

**3. Install Ghostscript**

- **Windows:** [Download installer](https://www.ghostscript.com/releases/) or `winget install ghostscript.ghostscript`
- **macOS:** `brew install ghostscript`
- **Linux:** `sudo apt install ghostscript`

Verify it's on your PATH:

```bash
# Windows
gswin64c --version

# macOS / Linux
gs --version
```

## Configuration

Copy the example config, then edit it for your machine:

```bash
# Windows
copy config.example.toml config.toml

# macOS / Linux
cp config.example.toml config.toml
```

```toml
input_folder = "C:/Users/you/Desktop/to-compress"
output_folder = "C:/Users/you/Desktop/compressed"
dpi = 150
quality = "ebook"
```

| Setting | Description |
|---|---|
| `input_folder` | Folder to watch for new PDFs |
| `output_folder` | Where compressed PDFs are saved (created if missing) |
| `dpi` | Image resolution in the output PDF (72–300) |
| `quality` | Ghostscript preset — see table below |

### Quality presets

| Value | Best for | Typical DPI |
|---|---|---|
| `screen` | Screen viewing, smallest file | 72 |
| `ebook` | Email, web sharing (default) | 150 |
| `printer` | Desktop printing, documents you submit | 300 |
| `prepress` | High-quality print production | 300+ |

> **Tip for resumes and job applications:** Use `quality = "printer"` and `dpi = 300` to avoid any visible quality loss while still reducing file size.

## Usage

```bash
python watcher.py
```

```
Watching: C:/Users/you/Desktop/to-compress
Output:   C:/Users/you/Desktop/compressed
Quality:  ebook  DPI: 150
Press Ctrl+C to stop.
```

Drop any PDF into the input folder. Within a second you'll see:

```
[OK] report.pdf  2400KB → 580KB  (75.8% smaller)
```

Press **Ctrl+C** to stop.

## How it works

```
Drop PDF → watchdog detects file → 0.5s settle delay → Ghostscript compresses → output folder
```

- `watcher.py` uses [watchdog](https://pypi.org/project/watchdog/) to monitor the input folder for `FileCreatedEvent` on `.pdf` files.
- `compressor.py` builds a Ghostscript command and runs it as a subprocess. On Windows it calls `gswin64c`; on macOS/Linux it calls `gs`.
- Configuration is read from `config.toml` at startup using Python's built-in `tomllib` (3.11+) or `tomli` (3.9–3.10).

## Project structure

```
pdf-compress-watch/
├── watcher.py          # Entry point — folder watcher and event handler
├── compressor.py       # Ghostscript wrapper
├── config.toml         # User configuration
├── requirements.txt    # Python dependencies
└── tests/
    ├── test_compressor.py
    └── test_watcher.py
```

## Running tests

```bash
pytest tests/ -v
```

All tests use mocks — no Ghostscript or real PDFs required.

## Notes

- Only **new** files are processed. Files already in the folder when the watcher starts are ignored.
- If a file with the same name already exists in the output folder, it is overwritten.
- Text-based PDFs (created in Word, Google Docs, etc.) compress safely — text and vectors are not downsampled. Image-heavy or scanned PDFs may show quality reduction at lower DPI settings.

## Third-party dependencies

This project is MIT-licensed, but it relies on external software with its own terms:

- **Ghostscript** — required at runtime, installed separately. The open-source
  version is licensed under the **AGPL v3**; commercial use may require a
  commercial license from Artifex. This project only invokes Ghostscript as an
  external process and does not include or redistribute it.
- **watchdog** (Apache 2.0), **tomli** (MIT) — installed via pip.

The MIT license below covers only this project's own code, not its dependencies.

## License

Released under the [MIT License](LICENSE).
