"""Simple robustness attacks for the live demo.

Each attack takes a PIL image and returns a new RGB image of the SAME size.
LSB hiding is fragile, so all of these should destroy (or garble) the message.
Results are saved as PNG (lossless) so the damage is exactly what the attack did.
"""
import io
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

from stego import video_io

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def jpeg_attack(img, quality=75):
    """Re-save as JPEG at the given quality, then load it back."""
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def resize_attack(img, scale=0.5):
    """Shrink the image, then scale it back up to the original size."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    small = rgb.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BILINEAR)
    return small.resize((w, h), Image.BILINEAR)


def noise_attack(img, sigma=3.0):
    """Add light Gaussian noise (sigma in pixel values, 0-255 scale)."""
    arr = np.array(img.convert("RGB"), dtype=np.float32)
    rng = np.random.default_rng()
    arr += rng.normal(0, sigma, arr.shape)
    return Image.fromarray(np.clip(np.rint(arr), 0, 255).astype(np.uint8), "RGB")


ATTACKS = {
    "jpeg": jpeg_attack,
    "resize": resize_attack,
    "noise": noise_attack,
}


def attack_image(src_path, attack_name, out_path):
    """Attack one image file. Output is PNG."""
    img = Image.open(src_path)
    ATTACKS[attack_name](img).save(out_path, format="PNG")
    return out_path


def attack_video(src_path, attack_name, work_dir, out_path):
    """Attack every frame of a video, then rebuild it losslessly (FFV1 .mkv)."""
    work_dir = Path(work_dir)
    _, _, fps, _ = video_io.probe_video(src_path)
    video_io.extract_frames(src_path, work_dir / "frames")
    out_frames = work_dir / "attacked"
    out_frames.mkdir(parents=True, exist_ok=True)
    for f in sorted((work_dir / "frames").glob("frame_*.png")):
        ATTACKS[attack_name](Image.open(f)).save(out_frames / f.name, format="PNG")
    return video_io.rebuild_video(out_frames, src_path, out_path, fps)


def attack_file(src_path, attack_name, work_dir):
    """Attack an image or a video file. Returns the path of the attacked file."""
    if attack_name not in ATTACKS:
        raise ValueError("Unknown attack: " + attack_name)
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    if Path(src_path).suffix.lower() in IMAGE_EXT:
        return attack_image(src_path, attack_name, work_dir / "attacked.png")
    return attack_video(src_path, attack_name, work_dir, work_dir / "attacked.mkv")
