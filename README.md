# Video Steganography and Quality Analysis (CS 4372, Group 3)

Hide text in the lowest color bits of image and video frames, then measure quality (PSNR, SSIM) and capacity.

## Setup (once)
1. Install Python 3.10+ and FFmpeg (`ffmpeg -version` must work in a terminal).
   - Windows: `winget install ffmpeg`   Mac: `brew install ffmpeg`
2. `pip install -r requirements.txt`

## Run
- Web app: `python app.py`
- Tests: `python -m pytest`

## Who owns which file
| File | Owner |
|---|---|
| `stego/video_io.py`, `stego/embed.py` | Gavin |
| `stego/extract.py`, `stego/metrics.py` | Christian |
| `tests/`, report, slides | JJ |
| `app.py` | shared, small edits only |

## Shared rules
- Bit format is written at the top of `stego/embed.py`. Do not change it without telling everyone.
- Hidden videos must be saved lossless (FFV1 in .mkv) and images as PNG. JPEG or normal MP4 compression destroys the message.
- Everyone works in their own files and on their own branch, then opens a pull request. Do not edit someone else's file.
