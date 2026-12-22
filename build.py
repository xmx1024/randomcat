#!/usr/bin/env python3
"""Prepare the site from gifs/ and credits.json. Needs gifsicle.

public/cats.json  every GIF with its credit, for the page
sized/HEIGHT/     smaller copies of each GIF, for /WIDTHxHEIGHT.gif
sized/light/      stand-ins for GIFs over MAX_BYTES, for embeds
sizes.js          the dimensions and bytes of every copy, for cats.js
"""
import json
import os
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HEIGHTS = [30, 40, 50, 60, 75, 90, 100, 120, 150, 200, 250, 300]
MAX_BYTES = 1500 * 1024  # keep in step with cats.js

root = Path(__file__).resolve().parent
credits = json.loads((root / "credits.json").read_text())
gifs = sorted(p for p in (root / "gifs").iterdir() if p.suffix.lower() == ".gif" and p.name[0] != ".")


def dimensions(path):
    with path.open("rb") as f:
        return struct.unpack("<HH", f.read(10)[6:])


def shrink(job):
    src, height = job
    out = root / "sized" / str(height) / src.name
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        subprocess.run(["gifsicle", "-w", "-U", "--resize-fit", f"_x{height}", "--resize-method", "mix",
                        "--resize-colors", "256", "--lossy=40", "-O3", str(src), "-o", str(tmp)], check=True)
        tmp.replace(out)
    return out


def lighten(src):
    """The largest copy of src that is under MAX_BYTES."""
    out = root / "sized/light" / src.name
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        for scale in (1, .9, .8, .7, .6, .5, .4, .3):
            subprocess.run(["gifsicle", "-w", "-U", "--scale", str(scale), "--resize-method", "mix",
                            "--colors", "128", "--lossy=80", "-O3", str(src), "-o", str(tmp)], check=True)
            if tmp.stat().st_size <= MAX_BYTES:
                break
        tmp.replace(out)
    return out


jobs = [(g, h) for g in gifs for h in HEIGHTS if h < dimensions(g)[1]]
with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as pool:
    made = set(pool.map(shrink, jobs))
    made |= set(pool.map(lighten, [g for g in gifs if g.stat().st_size > MAX_BYTES]))
for old in (root / "sized").glob("*/*"):
    if old not in made:
        old.unlink()  # its original is gone from gifs/

sizes = []
for g in gifs:
    copies = [p for p in made if p.name == g.name] + [g]
    sizes.append(sorted(([*dimensions(p), p.stat().st_size, str(p.relative_to(root))] for p in copies), reverse=True))
(root / "sizes.js").write_text("export default " + json.dumps(sizes) + ";\n")

cats = [{"name": g.name, **credits.get(g.name, {})} for g in gifs]
(root / "public/cats.json").write_text(json.dumps(cats, ensure_ascii=False, indent=1) + "\n")
print(len(cats), "cats,", len(made), "smaller copies")
