#!/usr/bin/env python3
"""Create non-destructive derivatives of local still images."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps


def convert(src, dest, args):
    with Image.open(src) as original:
        if getattr(original, "n_frames", 1) != 1:
            raise ValueError("Multi-frame input requires explicit frame selection")
        img = ImageOps.exif_transpose(original)
        if img.mode == "P":
            img = img.convert("RGBA" if "transparency" in img.info else "RGB")
        if args.max_edge:
            img.thumbnail((args.max_edge, args.max_edge), Image.Resampling.LANCZOS)
        if args.format == "jpeg":
            rgba = img.convert("RGBA")
            img = Image.new("RGB", rgba.size, args.background)
            img.paste(rgba, mask=rgba.getchannel("A"))
        elif img.mode not in ("RGB", "RGBA", "L", "LA"):
            img = img.convert("RGBA")
        options = {"optimize": True} if args.format == "png" else {"quality": args.quality}
        if args.format == "webp" and args.quality == 100:
            options["lossless"] = True
        with tempfile.TemporaryDirectory(dir=dest.parent) as work:
            tmp = Path(work) / dest.name
            img.save(tmp, format=args.format.upper(), **options)
            with Image.open(tmp) as result:
                result.load()
                if result.size != img.size:
                    raise ValueError("Output size mismatch")
            # Publish without replacing an existing file, including a concurrent writer.
            os.link(tmp, dest)
        return {"output": str(dest), "size": img.size, "bytes": dest.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--format", choices=["png", "jpeg", "webp", "avif"], default="webp")
    parser.add_argument("--max-edge", type=int)
    parser.add_argument("--quality", type=int, default=90)
    parser.add_argument("--background", default="white")
    args = parser.parse_args()
    if not 1 <= args.quality <= 100 or (args.max_edge is not None and args.max_edge < 1):
        parser.error("Quality must be 1..100 and max-edge must be positive")
    args.out_dir.mkdir(exist_ok=True, parents=True)
    results = []
    for src in args.inputs:
        try:
            if src.resolve().parent == args.out_dir.resolve():
                raise ValueError("Use a separate output directory")
            dest = args.out_dir / (src.name + "." + args.format)
            results.append({"input": str(src), **convert(src, dest, args)})
        except Exception as exc:
            results.append({"input": str(src), "error": str(exc)})
    failed = sum("error" in item for item in results)
    print(json.dumps({"ok": not failed, "failed": failed, "files": results}, ensure_ascii=False))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
