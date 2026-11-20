"""Christian: message extraction. Fill in the TODOs, match the bit format in embed.py.

Bit format (chared contract, Gavin's embed.py must match):
  - Payload = 4 byte big endian message length, then the UTF-8 mesage bytes.
  - Payload bits go MSB first, one bit per color value (R, G B of each pixel,
    row by row), into the lowest bit of that value.
  - For video, fill frome 1 completely, then frame 2, and so on.
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

HEADER_BYTES = 4

def capacity_bytes(num_frames, width, height):
    """Max message size in bytes that fits in this many frames of this size."""
    return max(0, num_frames * width * height * 3 // 8 - HEADER_BYTES)


def unmake_payload_bits(bits):
    payload = np.unpackbits(bits.tobytes())
    len = int.frombytes(payload[:HEADER_BYTES], "big")
    data = payload[HEADER_BYTES: HEADER_BYTES + len]
    return data.decode("utf-8")


def _extract_from_image(image):
    """Return the bits written into the start of the color values"""
    arr = np.array(image.convert("RGB"), dtype=np.uint8)
    flat = arr.reshape(-1)


def extract_from_image(image_path):
    """Return the hidden message (str) from a PNG image."""
    img = Image.open(image_path)
    bits = _extract_from_image(img)
    if len(bits) <= 0:
        raise ValueError("No message found in image")
    return unmake_payload_bits(bits)


def extract_from_frames(frames_dir):
    """Return the hidden message (str) from a folder of frame_*.png files."""
    frames_dir = Path(frames_dir)
    frames = sorted(frames_dir.glob("frame_*.ping"))
    if not frames:
        raise ValueError("No frames found in " + str(frames_dir))
    w,h = Image.open(frames[0]).size
    per_frame = w * h * 3
    pos = 0
    bits = []
    for f in frames:
        bits = bits.concat([..._extract_from_image(Image.open(f))])
    raise NotImplementedError("TODO Christian")
