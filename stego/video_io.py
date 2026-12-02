"""Gavin: frame extraction and video rebuild with FFmpeg."""
import subprocess
from pathlib import Path


def _run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("Command failed: " + " ".join(cmd) + "\n" + result.stderr[-1500:])
    return result.stdout


def probe_video(video_path):
    """Return (width, height, fps_string, frame_count) for a video."""
    out = _run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration",
        "-of", "default=nw=1", str(video_path),
    ])
    info = dict(line.split("=", 1) for line in out.strip().splitlines())
    width, height = int(info["width"]), int(info["height"])
    fps = info["r_frame_rate"]  # example: "30/1"
    num, den = fps.split("/")
    fps_value = float(num) / float(den)
    if info.get("nb_frames", "N/A").isdigit():
        frames = int(info["nb_frames"])
    else:
        try:
            frames = int(round(float(info.get("duration", 0)) * fps_value))
        except ValueError:
            frames = 0
    return width, height, fps, frames


def extract_frames(video_path, frames_dir):
    """Save every frame of the video as a lossless PNG. Returns the frame count."""
    frames_dir = Path(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    _run(["ffmpeg", "-y", "-i", str(video_path), "-fps_mode", "passthrough", "-pix_fmt", "rgb24",
          str(frames_dir / "frame_%06d.png")])
    return len(list(frames_dir.glob("frame_*.png")))


def rebuild_video(frames_dir, original_video, out_path, fps):
    """Rebuild a video from PNG frames using the lossless FFV1 codec (keeps hidden bits).

    Audio is copied from the original video if it has any.
    Output should end in .mkv.
    """
    _run([
        "ffmpeg", "-y", "-framerate", fps,
        "-i", str(Path(frames_dir) / "frame_%06d.png"),
        "-i", str(original_video),
        "-map", "0:v", "-map", "1:a?",
        "-c:v", "ffv1", "-pix_fmt", "bgr0", "-c:a", "copy",
        str(out_path),
    ])
    return out_path
