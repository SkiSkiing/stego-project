"""JJ: verification tests. Run with: python -m pytest
These use a private reference decoder so Gavin's part can be checked before extract.py exists.
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from stego import embed, video_io

MESSAGE = "Hello from Group 3. Hidden text with symbols: 123 !?"


def _decode_array(arr):
    bits = (arr.reshape(-1) & 1)
    n = int.from_bytes(np.packbits(bits[:32]).tobytes(), "big")
    return np.packbits(bits[32: 32 + n * 8]).tobytes().decode("utf-8")


def _make_test_video(path):
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=size=160x120:rate=10:duration=2",
                    "-pix_fmt", "yuv420p", str(path)], check=True, capture_output=True)


def test_image_roundtrip(tmp_path):
    src = tmp_path / "a.png"
    Image.fromarray(np.random.randint(0, 256, (50, 60, 3), dtype=np.uint8)).save(src)
    out = embed.embed_in_image(src, MESSAGE, tmp_path / "b.png")
    assert _decode_array(np.array(Image.open(out))) == MESSAGE


def test_video_roundtrip(tmp_path):
    src = tmp_path / "in.mp4"
    _make_test_video(src)
    w, h, fps, _ = video_io.probe_video(src)
    video_io.extract_frames(src, tmp_path / "orig")
    embed.embed_in_frames(tmp_path / "orig", tmp_path / "mod", MESSAGE * 20)
    out = video_io.rebuild_video(tmp_path / "mod", src, tmp_path / "out.mkv", fps)
    video_io.extract_frames(out, tmp_path / "back")
    # read bits across frames in order
    frames = sorted((tmp_path / "back").glob("frame_*.png"))
    flat = np.concatenate([np.array(Image.open(f).convert("RGB")).reshape(-1) for f in frames])
    assert _decode_array(flat) == MESSAGE * 20
