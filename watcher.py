import sys
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

import compressor
from compressor import GhostscriptNotFoundError

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path, "rb") as f:
        return tomllib.load(f)


class PDFHandler(FileSystemEventHandler):
    def __init__(self, output_folder: Path, dpi: int, quality: str):
        self.output_folder = output_folder
        self.dpi = dpi
        self.quality = quality

    def on_created(self, event):
        src = Path(event.src_path)
        if src.suffix.lower() != ".pdf":
            return
        time.sleep(0.5)
        output_path = self.output_folder / src.name
        original_size = src.stat().st_size
        try:
            compressor.compress(
                input_path=src,
                output_path=output_path,
                dpi=self.dpi,
                quality=self.quality,
            )
            compressed_size = output_path.stat().st_size
            ratio = (1 - compressed_size / original_size) * 100 if original_size else 0
            print(
                f"[OK] {src.name}  "
                f"{original_size // 1024}KB → {compressed_size // 1024}KB  "
                f"({ratio:.1f}% smaller)"
            )
        except Exception as exc:
            print(f"[ERROR] {src.name}: {exc}")


def main():
    config_path = Path(__file__).parent / "config.toml"
    cfg = load_config(config_path)

    input_folder = Path(cfg["input_folder"])
    output_folder = Path(cfg["output_folder"])
    dpi = int(cfg["dpi"])
    quality = cfg["quality"]

    if not input_folder.exists():
        print(f"ERROR: Input folder does not exist: {input_folder}")
        sys.exit(1)

    output_folder.mkdir(parents=True, exist_ok=True)

    try:
        compressor.find_ghostscript()
    except GhostscriptNotFoundError as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)

    handler = PDFHandler(output_folder=output_folder, dpi=dpi, quality=quality)
    observer = Observer()
    observer.schedule(handler, str(input_folder), recursive=False)
    observer.start()

    print(f"Watching: {input_folder}")
    print(f"Output:   {output_folder}")
    print(f"Quality:  {quality}  DPI: {dpi}")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        observer.stop()
        observer.join()
        print("\nStopped.")


if __name__ == "__main__":
    main()
