"""Copy the pre-rendered 3 December 2026 news image to /output/entry.png.

The image is rendered locally by render.py (Pillow) and committed as
entry.png; this program only copies it, using the standard library, so it
runs identically in the no-network sandbox.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        magic = f.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"copied entry.png ({os.path.getsize(dst)} bytes) to {dst}")


if __name__ == "__main__":
    sys.exit(main())
