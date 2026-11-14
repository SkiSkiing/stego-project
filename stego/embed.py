"""Gavin: LSB embedding into images and video frames.

Bit format (shared contract, Christian's extract.py must match):
  - Payload = 4 byte big endian message length, then the UTF-8 message bytes.
  - Payload bits go MSB first, one bit per color value (R, G, B of each pixel,
    row by row), into the lowest bit of that value.
  - For video, fill frame 1 completely, then frame 2, and so on.
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

HEADER_BYTES = 4


def capacity_bytes(num_frames, width, height):
    """Max message size in bytes that fits in this many frames of this size."""
    return max(0, num_frames * width * height * 3 // 8 - HEADER_BYTES)


def make_payload_bits(message):
    data = message.encode("utf-8")
    payload = len(data).to_bytes(HEADER_BYTES, "big") + data
    return np.unpackbits(np.frombuffer(payload, dtype=np.uint8))


def _embed_bits_in_image(image, bits):
    """Return a new RGB image with bits written into the start of its color values."""
    arr = np.array(image.convert("RGB"), dtype=np.uint8)
    flat = arr.reshape(-1)
    flat[: len(bits)] = (flat[: len(bits)] & 0xFE) | bits
    return Image.fromarray(flat.reshape(arr.shape), "RGB")


def embed_in_image(src_path, message, out_path):
    """Hide a message in one image. Output is always PNG (lossless)."""
    img = Image.open(src_path)
    bits = make_payload_bits(message)
    if len(bits) > img.width * img.height * 3:
        raise ValueError(f"Message too long. This image holds {capacity_bytes(1, img.width, img.height)} bytes.")
    _embed_bits_in_image(img, bits).save(out_path, format="PNG")
    return out_path


def embed_in_frames(src_dir, dst_dir, message):
    """Copy all frames from src_dir to dst_dir, hiding the message in the first frames needed."""
    src_dir, dst_dir = Path(src_dir), Path(dst_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(src_dir.glob("frame_*.png"))
    if not frames:
        raise ValueError("No frames found in " + str(src_dir))
    w, h = Image.open(frames[0]).size
    bits = make_payload_bits(message)
    per_frame = w * h * 3
    if len(bits) > per_frame * len(frames):
        raise ValueError(f"Message too long. This video holds {capacity_bytes(len(frames), w, h)} bytes.")
    pos = 0
    for f in frames:
        if pos < len(bits):
            chunk = bits[pos: pos + per_frame]
            _embed_bits_in_image(Image.open(f), chunk).save(dst_dir / f.name, format="PNG")
            pos += len(chunk)
        else:
            shutil.copy(f, dst_dir / f.name)
    return len(frames)
