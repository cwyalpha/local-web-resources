"""Local extension regression tests. Requires Pillow, Chrome, Playwright and FFmpeg."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parent


def invoke(*args, success=True):
    result = subprocess.run(args, capture_output=True, text=True, timeout=90)
    if (result.returncode == 0) != success:
        raise AssertionError(result.stderr or result.stdout)
    return json.loads(result.stdout or result.stderr.splitlines()[-1])


class Extensions(unittest.TestCase):
    def test_batch_keeps_alpha_and_continues_after_error(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            photo = root / "transparency.png"
            Image.new("RGBA", (30, 20), (10, 30, 50, 0)).save(photo)
            original = photo.read_bytes()
            bad = root / "broken.png"
            bad.write_bytes(b"broken")
            args = (sys.executable, SCRIPTS/"images.py", "--max-edge", "15",
                    "--out-dir", root/"result", "--format", "webp")
            result = invoke(*args, bad, photo, success=False)
            self.assertEqual(result["failed"], 1)
            with Image.open(result["files"][1]["output"]) as out:
                self.assertEqual(out.size, (15, 10))
                self.assertEqual(out.getpixel((0, 0))[-1], 0)
            self.assertEqual(invoke(*args, photo, success=False)["failed"], 1)
            self.assertEqual(photo.read_bytes(), original)

    def test_seek_and_composition(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            scene = root/"scene.html"
            scene.write_text("""<!doctype html><meta charset="utf-8"><script>
              window.__RENDER_AT__ = t => document.body.style.background = t < .5 ? 'red' : 'blue';
              </script>""", encoding="utf-8")
            args = ("node", SCRIPTS/"video.mjs", "--input", scene, "--width", "160",
                    "--height", "90", "--seconds", "1", "--fps", "10", "--output")
            for ext in ("mp4", "webm", "gif", "frames"):
                result = invoke(*args, root/("clip."+ext))
                self.assertEqual(result["frames"], 10)
            for index, color in [(0, (255, 0, 0)), (9, (0, 0, 255))]:
                with Image.open(root/"clip.frames"/f"{index:08}.png") as frame:
                    self.assertEqual(frame.convert("RGB").getpixel((20, 20)), color)
            spec = root/"timeline.json"
            spec.write_text(json.dumps({
                "width": 160, "height": 90, "fps": 10,
                "clips": [{"file": "clip.mp4", "duration": 1},
                          {"file": "clip.webm", "duration": 1, "fade": 0.2}],
                "overlays": [{"file": "clip.frames", "width": 80, "height": 44,
                              "duration": 0.5, "at": 0.4}]}))
            result = invoke(sys.executable, SCRIPTS/"compose.py", spec, root/"mix.mp4")
            self.assertEqual(result["frames"], 18)
            scene.write_text("<!doctype html><title>No timeline</title>")
            error = invoke(*args, root/"invalid.mp4", success=False)
            self.assertIn("__RENDER_AT__", error["error"])
            self.assertFalse((root/"invalid.mp4").exists())


if __name__ == "__main__":
    unittest.main()
