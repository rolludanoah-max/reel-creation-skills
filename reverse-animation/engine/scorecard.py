"""Compare a finished render with the learned style, measured with the same tools.

Usage: python -I scorecard.py <workdir of the render> <style.json> [--out scorecard.md]

Run grab.py and gauge.py on the render first, in a new folder. Rows are listed from the biggest miss down."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from distil import NUMBERS, dig  # noqa: E402
from probe.toolbox import read_json  # noqa: E402

# trait: (name, how far off still counts as a match, unit)
CHECKS = {
    "edit.cuts_per_min": ("Cuts a minute", 0.2, "share"),
    "edit.shot_median_s": ("Median shot", 0.25, "share"),
    "edit.first_cut_s": ("First cut", 0.5, "s"),
    "captions.words": ("Words a caption", 0.5, "words"),
    "captions.hold_s": ("Caption hold", 0.25, "share"),
    "captions.y_pct": ("Caption height on screen", 5, "points"),
    "captions.cap_px_at_1080w": ("Caption size", 0.25, "share"),
    "voice.wpm": ("Words a minute", 0.12, "share"),
    "voice.talking_pct": ("Time talking", 12, "points"),
    "colour.brightness": ("Brightness", 0.08, "of 1"),
    "colour.saturation": ("Saturation", 0.1, "of 1"),
    "colour.black": ("Black level", 0.05, "of 1"),
    "sound.lufs": ("Loudness", 1.5, "LU"),
    "sound.bed_under_voice_db": ("Bed under the voice", 4, "dB"),
    "sound.bpm": ("Tempo", 0.1, "share"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir")
    ap.add_argument("style")
    ap.add_argument("--out")
    a = ap.parse_args()
    ours, style = read_json(Path(a.workdir) / "numbers.json"), read_json(a.style)
    if ours is None or style is None:
        raise SystemExit("numbers.json or style.json is missing")
    rows, skipped = [], []
    for trait, (name, room, unit) in CHECKS.items():
        want, have = dig(style, trait), dig(ours, NUMBERS[trait])
        if want is None or have is None:
            skipped.append(f"{name} ({'not in the style' if want is None else 'not measured in the render'})")
            continue
        gap = abs(have - want) / (abs(want) or 1) if unit == "share" else abs(have - want)
        rows.append((gap / room, name, want, have, style["spread"].get(trait, "")))
    rows.sort(reverse=True)
    hits = sum(1 for r in rows if r[0] <= 1)
    lines = [
        f"# Scorecard: {hits} of {len(rows)} traits match",
        "",
        "| Trait | Style | Render | Verdict | In the style |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {n} | {w:g} | {h:g} | {'match' if g <= 1 else f'off, {g:.1f}x the allowance'} | {s} |" for g, n, w, h, s in rows
    ]
    if skipped:
        lines += ["", "Not compared: " + "; ".join(skipped) + "."]
    lines += ["", "Numbers only. Character design, staging and story still need eyes."]
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
