import shutil
import subprocess
import sys
from pathlib import Path


class GhostscriptNotFoundError(Exception):
    pass


class CompressorError(Exception):
    pass


def find_ghostscript() -> str:
    binary = "gswin64c" if sys.platform == "win32" else "gs"
    if shutil.which(binary) is None:
        raise GhostscriptNotFoundError(
            f"Ghostscript binary '{binary}' not found on PATH. "
            "Install Ghostscript: https://www.ghostscript.com/releases/"
        )
    return binary


def compress(input_path: Path, output_path: Path, dpi: int, quality: str) -> None:
    binary = find_ghostscript()
    cmd = [
        binary,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS=/{quality}",
        f"-dColorImageResolution={dpi}",
        "-dNOPAUSE",
        "-dBATCH",
        "-dQUIET",
        f"-sOutputFile={output_path}",
        str(input_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise CompressorError(
            f"Ghostscript failed for '{input_path.name}': {result.stderr.strip()}"
        )
