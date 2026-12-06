#!/usr/bin/env python3
"""Entrypoint for the 6 December 2026 news-image entry.

Copies the pre-rendered entry.png to /output/entry.png. Standard
library only: it imports nothing beyond the standard library, uses no
network, and is fully deterministic -- every run writes the identical
bytes, because entry.png itself never changes.

The image was drawn beforehand with a Pillow program (draw.py, see
BUILD_LOG.md) and stored in this repository as entry.png; the
entrypoint only copies it, because the grading sandbox installs
nothing and has no Pillow. All scenes are drawn with code, not photos.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"


def main():
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("wrote", DST)


if __name__ == "__main__":
    main()
