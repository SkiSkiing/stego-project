"""Simple web app. Run with: python app.py  (opens at http://127.0.0.1:7860)"""
import tempfile
from pathlib import Path

import gradio as gr
from PIL import Image

from stego import embed, extract, video_io

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def _is_image(path):
    return Path(path).suffix.lower() in IMAGE_EXT


def capacity_info(path):
    if not path:
        return "Upload a file to see how much text it can hold."
    if _is_image(path):
        img = Image.open(path)
        cap = embed.capacity_bytes(1, img.width, img.height)
        return f"Image {img.width}x{img.height}: holds about {cap:,} characters."
    w, h, _, n = video_io.probe_video(path)
    cap = embed.capacity_bytes(n, w, h)
    return f"Video {w}x{h}, {n} frames: holds about {cap:,} characters."


def hide(path, message):
    if not path or not message:
        raise gr.Error("Upload a file and type a message.")
    try:
        work = Path(tempfile.mkdtemp())
        if _is_image(path):
            out = embed.embed_in_image(path, message, work / "hidden.png")
        else:
            _, _, fps, _ = video_io.probe_video(path)
            video_io.extract_frames(path, work / "orig")
            embed.embed_in_frames(work / "orig", work / "mod", message)
            out = video_io.rebuild_video(work / "mod", path, work / "hidden.mkv", fps)
        return str(out), "Done. Download the file below. Do not re-save or compress it, or the message is lost."
    except ValueError as e:
        raise gr.Error(str(e))


def reveal(path):
    if not path:
        raise gr.Error("Upload a file that has a hidden message.")
    try:
        if _is_image(path):
            return extract.extract_from_image(path)
        work = Path(tempfile.mkdtemp())
        video_io.extract_frames(path, work / "frames")
        return extract.extract_from_frames(work / "frames")
    except NotImplementedError:
        raise gr.Error("Extraction is not finished yet.")


with gr.Blocks(title="Video and Image Steganography") as demo:
    gr.Markdown("# Hide a message in an image or video (LSB)")
    with gr.Tab("Hide"):
        f_in = gr.File(label="Image or video")
        cap = gr.Markdown("Upload a file to see how much text it can hold.")
        msg = gr.Textbox(label="Secret message", lines=3)
        btn = gr.Button("Hide message")
        f_out = gr.File(label="Result")
        status = gr.Markdown()
        f_in.change(capacity_info, f_in, cap)
        btn.click(hide, [f_in, msg], [f_out, status])
    with gr.Tab("Reveal"):
        f2 = gr.File(label="File with a hidden message")
        btn2 = gr.Button("Reveal message")
        out_msg = gr.Textbox(label="Recovered message")
        btn2.click(reveal, f2, out_msg)

if __name__ == "__main__":
    demo.launch()
