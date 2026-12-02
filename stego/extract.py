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
    payload = np.packbits(bits).tobytes()
    if len(payload) < HEADER_BYTES:
        raise ValueError("No hidden message found in this file.")
    length = int.from_bytes(payload[:HEADER_BYTES], "big")
    data = payload[HEADER_BYTES: HEADER_BYTES + length]
    if len(data) < length:
        raise ValueError("No hidden message found in this file.")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("No hidden message found in this file.")


def _extract_from_image(image):
    """Return the bits written into the start of the color values"""
    arr = np.array(image.convert("RGB"), dtype=np.uint8)
    flat = arr.reshape(-1)
    return flat & 0x1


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
    frames = sorted(frames_dir.glob("frame_*.png"))
    if not frames:
        raise ValueError("No frames found in " + str(frames_dir))
    chunks = []
    total = 0
    need = None
    for f in frames:
        bits = _extract_from_image(Image.open(f))
        chunks.append(bits)
        total += len(bits)
        if need is None and total >= HEADER_BYTES * 8:
            head_bits = np.concatenate(chunks)[: HEADER_BYTES * 8]
            length = int.from_bytes(np.packbits(head_bits).tobytes(), "big")
            need = HEADER_BYTES * 8 + length * 8
        if need is not None and total >= need:
            break
    return unmake_payload_bits(np.concatenate(chunks))
