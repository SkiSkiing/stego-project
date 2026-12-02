"""Simple web app. Run with: python app.py  (opens at http://127.0.0.1:7860)"""
import tempfile
from pathlib import Path

import gradio as gr
from PIL import Image

from stego import attacks, embed, extract, video_io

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
            msg = extract.extract_from_image(path)
        else:
            work = Path(tempfile.mkdtemp())
            video_io.extract_frames(path, work / "frames")
            msg = extract.extract_from_frames(work / "frames")
    except ValueError as e:
        raise gr.Error(str(e))
    if not msg:
        raise gr.Error("No hidden message found in this file.")
    return msg


def _toggle(label):
    """Flip a setting button between OFF (grey) and ON (highlighted)."""
    def flip(is_on):
        is_on = not is_on
        return is_on, gr.update(value=f"{label}: {'ON' if is_on else 'OFF'}",
                                variant="primary" if is_on else "secondary")
    return flip


def attack(path, name):
    if not path:
        raise gr.Error("Upload a file with a hidden message first.")
    try:
        out = attacks.attack_file(path, name, Path(tempfile.mkdtemp()))
        return str(out), f"Applied the **{name}** attack. Now click 'Reveal attacked file' to see if the message survived."
    except (ValueError, RuntimeError) as e:
        raise gr.Error(str(e))


with gr.Blocks(title="Video and Image Steganography") as demo:
    gr.Markdown("# Hide a message in an image or video (LSB)")
    with gr.Tab("Hide"):
        f_in = gr.File(label="Image or video")
        cap = gr.Markdown("Upload a file to see how much text it can hold.")
        msg = gr.Textbox(label="Secret message", lines=3)
        btn = gr.Button("Hide message")
        # Settings: toggles show ON/OFF, but they don't change anything yet
        with gr.Row():
            quality_on = gr.State(False)
            clear_on = gr.State(False)
            btn_quality = gr.Button("Show quality: OFF", variant="secondary")
            btn_clear = gr.Button("Make message clear: OFF", variant="secondary")
        btn_quality.click(_toggle("Show quality"), quality_on, [quality_on, btn_quality])
        btn_clear.click(_toggle("Make message clear"), clear_on, [clear_on, btn_clear])
        f_out = gr.File(label="Result")
        status = gr.Markdown()
        f_in.change(capacity_info, f_in, cap)
        btn.click(hide, [f_in, msg], [f_out, status])
    with gr.Tab("Reveal"):
        f2 = gr.File(label="File with a hidden message")
        btn2 = gr.Button("Reveal message")
        out_msg = gr.Textbox(label="Recovered message")
        btn2.click(reveal, f2, out_msg)

        gr.Markdown("### Attack (robustness test)")
        gr.Markdown("Damages a copy of the file above, then try to reveal it again.")
        with gr.Row():
            a_jpeg = gr.Button("JPEG compress")
            a_resize = gr.Button("Resize")
            a_noise = gr.Button("Add noise")
        f_att = gr.File(label="Attacked file")
        att_status = gr.Markdown()
        btn3 = gr.Button("Reveal attacked file")
        a_jpeg.click(lambda p: attack(p, "jpeg"), f2, [f_att, att_status])
        a_resize.click(lambda p: attack(p, "resize"), f2, [f_att, att_status])
        a_noise.click(lambda p: attack(p, "noise"), f2, [f_att, att_status])
        btn3.click(reveal, f_att, out_msg)

if __name__ == "__main__":
    demo.launch()
