#!/usr/bin/env python3
"""One Image: Santa's Reindeer Caught Napping on the Job.

Wordless gag, staged left to right: the loaded sleigh waits with its
lantern lit, the reindeer is sprawled in the snow with his head on a
gift-box pillow, snow piled on his back, nightcap on one antler, one
harness strap buckled and the other dangling loose with its bells in
the snow, an alarm clock ringing ignored at his hooves, Zzz rising --
and one guilty eye cracked open at Santa, hands on hips, tapping a
boot. The picture was drawn by tools/draw.py (offline, PIL) and ships
as entry.png; this entrypoint is standard-library only and copies it
to /output/entry.png, so it runs in the bare grading sandbox.
"""
import os
import shutil
import sys


def source_png():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def check_png(path):
    """Stdlib sanity check: PNG signature and IHDR size within caps."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return 0 < width <= 1024 and 0 < height <= 1024


def main():
    src = source_png()
    if not os.path.isfile(src) or not check_png(src):
        print("entry.png missing beside main.py", file=sys.stderr)
        return 1
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
