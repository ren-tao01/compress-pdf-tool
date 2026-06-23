from pathlib import Path
from unittest.mock import patch, MagicMock
import pytest

import watcher


# ── config loading ──────────────────────────────────────────────

def test_load_config_returns_expected_keys(tmp_path):
    cfg_file = tmp_path / "config.toml"
    cfg_file.write_text(
        'input_folder = "/in"\n'
        'output_folder = "/out"\n'
        'dpi = 120\n'
        'quality = "screen"\n'
    )
    cfg = watcher.load_config(cfg_file)
    assert cfg["input_folder"] == "/in"
    assert cfg["output_folder"] == "/out"
    assert cfg["dpi"] == 120
    assert cfg["quality"] == "screen"


def test_load_config_raises_on_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        watcher.load_config(tmp_path / "missing.toml")


# ── PDF handler ─────────────────────────────────────────────────

def test_handler_ignores_non_pdf(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    handler = watcher.PDFHandler(
        output_folder=out,
        dpi=150,
        quality="ebook",
    )
    event = MagicMock()
    event.src_path = str(tmp_path / "notes.txt")
    with patch("watcher.compressor.compress") as mock_compress:
        handler.on_created(event)
    mock_compress.assert_not_called()


def test_handler_compresses_pdf(tmp_path):
    in_pdf = tmp_path / "doc.pdf"
    in_pdf.write_bytes(b"%PDF-1.4 fake")
    out = tmp_path / "out"
    out.mkdir()
    handler = watcher.PDFHandler(
        output_folder=out,
        dpi=150,
        quality="ebook",
    )
    event = MagicMock()
    event.src_path = str(in_pdf)
    with patch("watcher.compressor.compress") as mock_compress:
        with patch("watcher.time.sleep"):
            handler.on_created(event)
    mock_compress.assert_called_once_with(
        input_path=in_pdf,
        output_path=out / "doc.pdf",
        dpi=150,
        quality="ebook",
    )


def test_handler_logs_error_on_compress_failure(tmp_path, capsys):
    in_pdf = tmp_path / "bad.pdf"
    in_pdf.write_bytes(b"%PDF-1.4 fake")
    out = tmp_path / "out"
    out.mkdir()
    handler = watcher.PDFHandler(output_folder=out, dpi=150, quality="ebook")
    event = MagicMock()
    event.src_path = str(in_pdf)
    with patch("watcher.compressor.compress", side_effect=Exception("gs error")):
        with patch("watcher.time.sleep"):
            handler.on_created(event)
    captured = capsys.readouterr()
    assert "ERROR" in captured.out
    assert "bad.pdf" in captured.out
