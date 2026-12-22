#!/usr/bin/env python3
"""Write public/cats.json: every GIF in gifs/, with its credit from credits.json if it has one."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
credits = json.loads((root / "credits.json").read_text())
names = sorted(p.name for p in (root / "gifs").iterdir() if p.suffix.lower() == ".gif" and p.name[0] != ".")
cats = [{"name": n, **credits.get(n, {})} for n in names]
(root / "public/cats.json").write_text(json.dumps(cats, ensure_ascii=False, indent=1) + "\n")
print(len(cats), "cats")
