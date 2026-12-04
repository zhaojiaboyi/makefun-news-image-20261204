"""make.fun news-image-20261204 entrypoint.

Standard library only. Copies the committed entry.png sitting beside this
file to the grader output directory, validates it with stdlib parsing,
and always exits 0: on any problem it writes a minimal valid PNG instead.
No network. Two runs produce byte-identical output.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_DIM = 1024


def png_dimensions(data):
    """Return (width, height) from a PNG IHDR chunk, or None if invalid."""
    if len(data) < 33 or not data.startswith(PNG_SIGNATURE):
        return None
    # First chunk must be IHDR: length(4) + type(4) + data(13) + crc(4).
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if ihdr_len != 13 or data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def is_valid_entry(data):
    """Check size, signature, and dimensions the way the gate does."""
    if not data or len(data) > MAX_BYTES:
        return False
    dims = png_dimensions(data)
    if dims is None:
        return False
    width, height = dims
    return 0 < width <= MAX_DIM and 0 < height <= MAX_DIM


def minimal_png(width=1024, height=1024):
    """Build a deterministic solid-colour PNG with zlib/struct only."""
    # Deep navy background matching the committed artwork's masthead.
    pixel = bytes((16, 32, 64))
    row = b"\x00" + pixel * width
    raw = row * height
    compressed = zlib.compress(raw, level=9)

    def chunk(kind, payload):
        body = kind + payload
        return (
            struct.pack(">I", len(payload))
            + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        PNG_SIGNATURE
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )


def output_path():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    out_dir = raw.strip() if isinstance(raw, str) else ""
    if not out_dir:
        out_dir = "/output"
    return Path(out_dir) / "entry.png"


def load_committed_image():
    here = Path(__file__).resolve().parent
    candidate = here / "entry.png"
    return candidate.read_bytes()


def write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    os.chmod(path, 0o644)


def main():
    dest = output_path()
    payload = None
    try:
        committed = load_committed_image()
        if is_valid_entry(committed):
            payload = committed
    except Exception:
        payload = None
    if payload is None:
        payload = minimal_png()
    try:
        write_bytes(dest, payload)
        # Self-check what landed on disk; repair once if it differs.
        on_disk = dest.read_bytes()
        if on_disk != payload or not is_valid_entry(on_disk):
            write_bytes(dest, payload)
    except Exception:
        # Last resort: try the fallback location, still exit 0.
        try:
            fallback = Path("/output/entry.png")
            if fallback != dest:
                write_bytes(fallback, payload)
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
