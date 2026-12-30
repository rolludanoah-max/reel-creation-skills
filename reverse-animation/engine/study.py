"""Learn a style from three videos in one go.

Usage: python -I study.py <link or file> <link or file> <link or file> --name <slug> [--root <dir>] [--no-ear]

For each video: grab, gauge, ear. Then common_ground and distil. The result is <root>/<slug>/ with
style.json, common.md and one work folder per video (v1, v2, v3). Finished videos are skipped on a re-run,
so after a failed download fix the link and run the same line again."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tool(name, *args):
    print(f"\n== {name}", flush=True)
    return subprocess.run([sys.executable, "-I", str(HERE / name), *map(str, args)]).returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--name", required=True)
    ap.add_argument("--root", default=str(HERE.parent / "learned"))
    ap.add_argument("--no-ear", action="store_true", help="skip the audio models")
    a = ap.parse_args()
    if len(a.videos) != 3:
        raise SystemExit(f"three videos are needed to tell style from topic; got {len(a.videos)}")
    if len(set(a.videos)) != 3:
        raise SystemExit("the three videos must be different")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", a.name):
        raise SystemExit("--name takes lower-case letters, digits and dashes")
    home = Path(a.root) / a.name
    home.mkdir(parents=True, exist_ok=True)
    failed, folders = [], []
    for i, video in enumerate(a.videos, 1):
        wd = home / f"v{i}"
        mark = wd / "source.txt"
        if mark.exists() and mark.read_text(encoding="utf-8").strip() != video:
            raise SystemExit(f"{wd} holds another video: use a new --name, or remove that folder")
        wd.mkdir(exist_ok=True)
        mark.write_text(video, encoding="utf-8")
        folders.append(wd)
        done = (wd / "numbers.json").exists() and (a.no_ear or (wd / "ear.json").exists())
        if done:
            print(f"v{i}: already measured")
            continue
        good = tool("grab.py", video, wd) and tool("gauge.py", wd)
        if good and not a.no_ear:
            good = tool("ear.py", wd)
        if not good:
            failed.append(video)
    if failed:
        raise SystemExit("not finished, no style written. Failed:\n  " + "\n  ".join(failed))
    ok = tool("common_ground.py", *folders, "--out", home / "common.md")
    ok = tool("distil.py", *folders, "--name", a.name, "--out", home / "style.json") and ok
    if not ok:
        raise SystemExit("measured, but the style could not be written")
    print(f"\nlearned: {home}")


if __name__ == "__main__":
    main()
