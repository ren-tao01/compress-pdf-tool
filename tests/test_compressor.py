import subprocess
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock
import pytest

import compressor


def test_find_ghostscript_returns_correct_binary_on_windows():
    with patch("compressor.sys") as mock_sys:
        mock_sys.platform = "win32"
        with patch("compressor.shutil.which", return_value="C:/Program Files/gs/gswin64c.exe"):
            result = compressor.find_ghostscript()
    assert result == "gswin64c"


def test_find_ghostscript_returns_gs_on_linux():
    with patch("compressor.sys") as mock_sys:
        mock_sys.platform = "linux"
        with patch("compressor.shutil.which", return_value="/usr/bin/gs"):
            result = compressor.find_ghostscript()
    assert result == "gs"


def test_find_ghostscript_raises_when_not_found():
    with patch("compressor.shutil.which", return_value=None):
        with pytest.raises(compressor.GhostscriptNotFoundError):
            compressor.find_ghostscript()


def test_compress_calls_ghostscript_with_correct_args():
    with patch("compressor.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        with patch("compressor.find_ghostscript", return_value="gswin64c"):
            compressor.compress(
                input_path=Path("input.pdf"),
                output_path=Path("output.pdf"),
                dpi=150,
                quality="ebook",
            )
    call_args = mock_run.call_args[0][0]
    assert "gswin64c" in call_args
    assert "-dPDFSETTINGS=/ebook" in call_args
    assert "-dColorImageResolution=150" in call_args
    assert "input.pdf" in call_args
    assert "output.pdf" in " ".join(str(a) for a in call_args)


def test_compress_raises_on_ghostscript_failure():
    with patch("compressor.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=1, stderr="some error")
        with patch("compressor.find_ghostscript", return_value="gswin64c"):
            with pytest.raises(compressor.CompressorError):
                compressor.compress(
                    input_path=Path("input.pdf"),
                    output_path=Path("output.pdf"),
                    dpi=150,
                    quality="ebook",
                )
