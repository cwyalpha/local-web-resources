#!/usr/bin/env python3
"""Compose local video clips, overlays and audio tracks from a JSON timeline."""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def number(value, low=0, high=86400):
    value = float(value)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Expected number in [{low}, {high}], got {value}")
    return value


def pixels(value):
    n = number(value, 2, 8192)
    if n % 2:
        raise ValueError("Use even pixel dimensions")
    return int(n)


def compose(spec, output):
    config = json.loads(spec.read_text(encoding="utf-8"))
    w, h = pixels(config.get("width", 1920)), pixels(config.get("height", 1080))
    fps = int(number(config.get("fps", 30), 1, 120))
    if output.suffix.lower() not in (".mp4", ".webm") or output.exists():
        raise ValueError("Expected a new MP4 or WebM output")
    if not config.get("clips"):
        raise ValueError("Provide at least one clip")
    args = ["ffmpeg", "-nostdin", "-v", "error"]
    graph = []
    sources = []

    def source(file):
        path = (spec.parent / file).resolve(strict=True)
        if path.is_dir() and path.suffix == ".frames":
            args.extend(["-framerate", str(fps), "-i", str(path / "%08d.png")])
        elif path.is_file():
            if path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                args.extend(["-loop", "1", "-framerate", str(fps)])
            args.extend(["-i", str(path)])
        else:
            raise ValueError(f"Invalid input {file}")
        sources.append(path)
        return len(sources) - 1

    def trim(clip):
        start = number(clip.get("start", 0))
        duration = number(clip["duration"], 1/fps)
        return f"trim=start={start}:duration={duration}", duration

    total = 0
    main = ""
    for i, clip in enumerate(config["clips"]):
        idx = source(clip["file"])
        cut, length = trim(clip)
        speed = number(clip.get("speed", 1), 0.125, 8)
        length /= speed
        color = (f"eq=brightness={number(clip.get('brightness',0),-1,1)}"
                 f":contrast={number(clip.get('contrast',1),0,4)}"
                 f":saturation={number(clip.get('saturation',1),0,4)}")
        graph.append(f"[{idx}:v]{cut},setpts=(PTS-STARTPTS)/{speed},fps={fps},"
                     f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
                     f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,{color},"
                     f"format=yuv444p,settb=AVTB[c{i}]")
        fade = number(clip.get("fade", 0))
        if fade and fade >= min(total, length, previous if i else 0):
            raise ValueError("Transition must be shorter than both adjacent clips")
        if i:
            join = (f"xfade=transition=fade:duration={fade}:offset={total-fade}"
                    if fade else "concat=n=2:v=1:a=0")
            graph.append(f"[{main}][c{i}]{join},fps={fps},settb=AVTB[v{i}]")
        main = f"v{i}" if i else "c0"
        total += length - fade
        previous = length - fade

    for i, layer in enumerate(config.get("overlays", [])):
        idx = source(layer["file"])
        cut, length = trim(layer)
        x, y = (int(number(layer.get(k, 0), -8192, 8192)) for k in ("x", "y"))
        size = f"{pixels(layer.get('width',w))}:{pixels(layer.get('height',h))}"
        at = number(layer.get("at",0), 0, total)
        graph.append(f"[{idx}:v]{cut},setpts=PTS-STARTPTS,fps={fps},scale={size},format=rgba[layer{i}]")
        label = f"layer{i}"
        if layer.get("mask"):
            mask = source(layer["mask"])
            graph.append(f"[{mask}:v]scale={size},format=gray[mask{i}]")
            graph.append(f"[{label}][mask{i}]alphamerge=shortest=1[masked{i}]")
            label = f"masked{i}"
        graph.append(f"[{label}]setpts=PTS+{at}/TB[shift{i}]")
        graph.append(f"[{main}][shift{i}]overlay={x}:{y}:eof_action=pass:"
                     f"enable='gte(t,{at})*lt(t,{at+length})'[o{i}]")
        main = f"o{i}"

    tracks = []
    for i, track in enumerate(config.get("audio", [])):
        idx = source(track["file"])
        at = round(1000 * number(track.get("at",0), 0, total))
        start = number(track.get("start",0))
        duration = number(track.get("duration",total), 0.001)
        gain = number(track.get("volume",1), 0, 8)
        speed = number(track.get("speed",1), 0.5, 2)
        graph.append(f"[{idx}:a]atrim=start={start}:duration={duration},asetpts=PTS-STARTPTS,"
                     f"atempo={speed},volume={gain},adelay={at}:all=1[a{i}]")
        tracks.append(f"[a{i}]")
    if tracks:
        graph.append("".join(tracks)+f"amix=inputs={len(tracks)}:normalize=0,alimiter=latency=1,apad[audio]")
    webm = output.suffix.lower() == ".webm"
    args.extend(["-filter_complex", ";".join(graph), "-map", f"[{main}]"])
    if tracks:
        args.extend(["-map", "[audio]", "-c:a", "libopus" if webm else "aac"])
    args.extend(["-t", str(total), "-c:v", "libvpx-vp9" if webm else "libx264", "-pix_fmt", "yuv420p"])
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        tmp = Path(temp) / output.name
        subprocess.run([*args, str(tmp)], check=True)
        probe = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-of", "json", "-show_streams", "-count_frames", str(tmp)]))
        video = next(s for s in probe["streams"] if s["codec_type"] == "video")
        count = int(video["nb_read_frames"])
        if abs(count - total * fps) > max(1, len(config["clips"])):
            raise ValueError(f"Got {count} frames instead of {total*fps:.1f}. Check source lengths.")
        os.link(tmp, output)
    print(json.dumps(dict(ok=True, output=str(output), frames=count, fps=fps, audioTracks=len(tracks))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        compose(args.timeline, args.output.resolve())
    except Exception as exc:
        print(json.dumps(dict(ok=False, error=str(exc))), file=sys.stderr)
        sys.exit(1)
