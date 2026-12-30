"""Measure one video: cuts, camera, faces, colour, text, speech, music and effects.

Usage: python -I gauge.py <workdir> [--stems auto|on|off] [--ocr auto|off] [--model medium] [--lang en] [--vad] [--force]

The folder comes from grab.py. Writes numbers.json, report.md, transcript.txt, screen_text.txt and boards/.
Finished steps are kept in cache/; --force repeats them."""

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from probe import motion, report  # noqa: E402
from probe.session import ses  # noqa: E402
from probe.toolbox import inspect_media, read_json, to_even  # noqa: E402


def options():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir")
    ap.add_argument("--stems", default="auto", choices=["auto", "on", "off"])
    ap.add_argument("--ocr", default="auto", choices=["auto", "off"])
    ap.add_argument("--model", default="medium", help="Whisper size")
    ap.add_argument("--lang", default="en", help="spoken language (English by default)")
    ap.add_argument("--vad", action="store_true", help="Whisper's voice filter")
    ap.add_argument("--force", action="store_true", help="ignore the cache")
    return ap.parse_args()


def open_video(opts):
    """Fill the shared session: folders, media facts and working sizes."""
    ses.opts = opts
    ses.work = Path(opts.workdir).resolve()
    ses.video = ses.work / "video.mp4"
    if not ses.video.exists():
        raise SystemExit(f"no video.mp4 in {ses.work}: run grab.py first")
    ses.cache, ses.boards, ses.stills_dir = ses.work / "cache", ses.work / "boards", ses.work / "frames"
    for folder in (ses.cache, ses.boards, ses.stills_dir):
        folder.mkdir(parents=True, exist_ok=True)
    ses.media = inspect_media(ses.video)
    ses.meta = read_json(ses.work / "meta.json", {}) or {}
    ses.fps = ses.media["fps"] if 10 <= ses.media["fps"] <= 120 else 30.0
    ses.length = ses.media["duration"]
    w, h = ses.media["width"], ses.media["height"]
    ses.vertical = h > w
    ses.still_rate = 4 if ses.length <= 90 else 2 if ses.length <= 300 else 1
    ses.still_w, ses.still_h = (540, to_even(540 * h / w)) if ses.vertical else (to_even(540 * w / h), 540)
    ses.tiny_w, ses.tiny_h = 160, to_even(160 * h / w)


def find_structure():
    """Frame differences first, then the true rate, then cuts and shots: each needs the one before."""
    ses.diff, ses.hist, ses.luma, ses.count = motion.scan_every_frame()
    ses.tiny = np.load(ses.cache / "gray160.npy", mmap_mode="r")
    ses.true_fps = motion.find_true_fps()
    ses.repeats = ses.true_fps < 0.8 * ses.fps
    if ses.repeats:
        ses.notes.append(
            f"repeated frames: about {ses.true_fps} new frames a second in a {ses.fps:g} fps file. "
            "Jump cuts inside one talking shot may be missed; shot and layout changes are counted."
        )
    ses.cut_data = motion.find_cuts()
    ses.cut_times = [c["t"] for c in ses.cut_data["cuts"]]
    ses.shots = motion.build_shots()


if __name__ == "__main__":
    open_video(options())
    find_structure()
    report.measure_all()
