#!/usr/bin/env python3
"""Draws text on a GIF. nginx calls this on localhost, and caches the results.

GET /caption?f=sized/100/tuxedo.gif&top=HELLO&bottom=WORLD&max=204800
"""
import re
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from PIL import Image, ImageDraw, ImageFont

from words import allowed

ROOT = Path("/srv/randomcat")
MEME = str(ROOT / "caption/Anton-Regular.ttf")
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"  # more alphabets
MAX_CHARS = 80
SAFE_FILE = re.compile(r"(gifs|sized/(light|\d+))/[A-Za-z0-9][A-Za-z0-9_-]*\.gif")

drawing = threading.Semaphore(3)
waiting = threading.BoundedSemaphore(24)


def clean(text):
    text = " ".join(text.split())[:MAX_CHARS]
    return "".join(c for c in text if c.isprintable() and ord(c) < 0x10000)


def wrap(draw, text, font, stroke, width):
    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if draw.textlength(trial, font=font) + 2 * stroke <= width or not lines[-1]:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


def draw_text(draw, text, size, at_top):
    """The largest text that fits the width in at most two lines."""
    width, height = size
    path = MEME if all(ord(c) < 0x250 for c in text) else FALLBACK
    margin = max(2, height // 40)
    for px in range(max(10, min(height // 5, 72)), 7, -1):
        font = ImageFont.truetype(path, px)
        stroke = max(1, px // 12)
        lines = wrap(draw, text, font, stroke, width - 2 * margin)
        if len(lines) <= 2 and all(draw.textlength(l, font=font) + 2 * stroke <= width - 2 * margin for l in lines):
            break
    y = margin if at_top else height - margin
    where = {"xy": (width / 2, y), "text": "\n".join(lines), "font": font, "align": "center",
             "anchor": "ma" if at_top else "md", "stroke_width": stroke, "spacing": max(1, px // 10)}
    draw.multiline_text(fill="white", stroke_fill="black", **where)


def run(*args):
    subprocess.run(args, check=True, timeout=15, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE)


def caption(src, top, bottom, max_bytes):
    with Image.open(src) as im:
        size = im.size
    overlay = Image.new("RGBA", size)
    draw = ImageDraw.Draw(overlay)
    if top:
        draw_text(draw, top, size, True)
    if bottom:
        draw_text(draw, bottom, size, False)
    with tempfile.TemporaryDirectory() as tmp:
        text, palette, raw, out = (f"{tmp}/{n}" for n in ("text.png", "palette.png", "raw.gif", "out.gif"))
        overlay.save(text)
        ffmpeg = ("ffmpeg", "-v", "error", "-y", "-filter_threads", "1", "-filter_complex_threads", "1", "-threads", "1", "-i", str(src), "-i", text)
        # Two passes, so memory use doesn't grow with the number of frames.
        run(*ffmpeg, "-filter_complex", "[0][1]overlay=format=auto,palettegen=max_colors=255:stats_mode=full", palette)
        run(*ffmpeg, "-i", palette, "-filter_complex",
            "[0][1]overlay=format=auto[x];[x][2]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
            "-fps_mode", "passthrough", "-loop", "0", raw)
        data = Path(raw).read_bytes()
        # Squeezing takes far longer than drawing, so only do it when there's a limit to meet.
        for lossy, scale in ((60, 1), (120, 1), (120, .8), (150, .6), (200, .45)):
            if len(data) <= max_bytes:
                break
            resize = () if scale == 1 else ("-U", "--scale", str(scale), "--resize-method", "mix")
            run("gifsicle", "-w", *resize, "-O3", f"--lossy={lossy}", raw, "-o", out)
            data = Path(out).read_bytes()
        return data


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}
        name = q.get("f", "")
        if not SAFE_FILE.fullmatch(name) or not (ROOT / name).is_file():
            return self.send_error(404)
        top, bottom = clean(q.get("top", "")), clean(q.get("bottom", ""))
        if not allowed(top, bottom):
            return self.send_error(403)  # nginx sends the cat without text for these too
        if not waiting.acquire(blocking=False):
            return self.send_error(503)  # nginx then sends the cat without text
        try:
            with drawing:
                data = caption(ROOT / name, top, bottom, int(q.get("max", 1536000)))
        except Exception as e:
            print("failed:", name, type(e).__name__, getattr(e, "stderr", b"") or e, file=sys.stderr, flush=True)
            return self.send_error(500)
        finally:
            waiting.release()
        self.send_response(200)
        self.send_header("Content-Type", "image/gif")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 256  # the default, 5, makes nginx wait and time out when busy


if __name__ == "__main__":
    Server(("127.0.0.1", 8081), Handler).serve_forever()
