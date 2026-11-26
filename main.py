"""Entry point for the make.fun news-image-20261126 entry.

Renders the 1024x1024 summary image straight into $MAKEFUN_OUTPUT_DIR.
If Pillow cannot be imported, falls back to the pre-rendered entry.png
shipped in this repo. Never writes into the repo directory and never
spawns a subprocess (the grader runs read-only).
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    try:
        import render
    except Exception:
        render = None
    if render is not None:
        render.build(target)
    else:
        fallback = os.path.join(HERE, "entry.png")
        shutil.copyfile(fallback, target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
