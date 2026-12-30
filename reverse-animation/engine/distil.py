"""Turn measured videos into one style.json that the studio can build from.

Usage: python -I distil.py <workdir> [...] --name <slug> --out style.json

Each number is the middle value across the videos. "spread" says whether a trait was steady (style) or
varied (topic). "seen" is left for whoever looks at the boards; a re-run keeps what was written there."""

import argparse
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common_ground import agreement  # noqa: E402
from probe.toolbox import read_json, write_json  # noqa: E402

NUMBERS = {
    "format.fps": "format.fps",
    "format.length_s": "format.duration",
    "edit.cuts_per_min": "shots.cuts_per_min",
    "edit.shot_median_s": "shots.median",
    "edit.shot_p10_s": "shots.p10",
    "edit.shot_p90_s": "shots.p90",
    "edit.first_cut_s": "shots.first_cut_at",
    "edit.cuts_on_word_pct": "shots.cuts_at_word_start_pct",
    "camera.push_pct_s": "camera.push_rate_median_pct_s",
    "camera.snap_zooms": "camera.snap_zooms",
    "face.on_screen_pct": "faces.on_screen_pct",
    "face.height_of_short_side": "faces.face_height_of_short_side",
    "face.eyeline_y": "faces.eyeline_y_median",
    "captions.words": "text.captions.words_per_caption_median",
    "captions.hold_s": "text.captions.hold_median_s",
    "captions.y_pct": "text.captions.y_centre_pct",
    "captions.cap_px_at_1080w": "text.captions.approx_cap_height_px_at_1080w",
    "captions.all_caps_pct": "text.captions.all_caps_pct",
    "captions.lead_s": "text.captions.vs_speech_median_s",
    "voice.wpm": "speech.wpm_while_talking",
    "voice.talking_pct": "speech.talk_coverage_pct",
    "voice.first_word_s": "speech.first_word_at",
    "voice.words_first_3s": "speech.words_first_3s",
    "voice.words_per_sentence": "speech.words_per_sentence",
    "colour.brightness": "colour.luma_mean",
    "colour.black": "colour.black_level",
    "colour.white": "colour.white_level",
    "colour.saturation": "colour.saturation",
    "colour.warmth": "colour.warmth",
    "sound.lufs": "loudness.lufs",
    "sound.bed_under_voice_db": "audio.bed.under_voice_db",
    "sound.bpm": "audio.tempo.bpm",
    "sound.music_pct": "listen.music.present_pct",
}
SEEN = {
    "look": None,
    "characters": None,
    "world": None,
    "light": None,
    "line": None,
    "story_shape": [],
    "hook": None,
    "ending": None,
    "camera_habits": [],
    "transitions": [],
    "motion": [],
    "caption_font_match": None,
    "load_bearing": [],
}
NOT_EFFECTS = ("part of the music", "a voice", "no clear effect", "unsure")


def dig(data, path):
    for key in path.split("."):
        data = data.get(key) if isinstance(data, dict) else None
    return data


def put(data, path, value):
    *parents, last = path.split(".")
    for key in parents:
        data = data.setdefault(key, {})
    data[last] = value


def shares(rows):
    """Average several {name: amount} tables as percentages."""
    total = Counter()
    rows = [r for r in rows if r and sum(r.values())]
    for r in rows:
        s = sum(r.values())
        for k, v in r.items():
            total[k] += v / s * 100 / len(rows)
    return {k: round(v, 1) for k, v in total.most_common()}


def heard(videos, *path):
    total = Counter()
    for v in videos:
        for x in dig(v, "listen.music." + path[0]) or []:
            total[x["label"]] += x.get("score", x.get("p", 0))
    return [k for k, _ in total.most_common(3)]


def effects(videos):
    names, rates = Counter(), []
    for v in videos:
        if not v.get("listen"):
            continue
        sure = [e for e in dig(v, "listen.sfx") or [] if e.get("sure") and not e["call"].startswith(NOT_EFFECTS)]
        names.update(e["call"] for e in sure)
        rates.append(len(sure) / (v["format"]["duration"] / 60))
    return round(statistics.median(rates), 1) if rates else None, [k for k, _ in names.most_common(6)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdirs", nargs="+")
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    videos = []
    for w in a.workdirs:
        v = read_json(Path(w) / "numbers.json")
        if v is None:
            raise SystemExit(f"{w} has no numbers.json: run gauge.py first")
        videos.append(v)
    style = {
        "name": a.name,
        "videos": [{k: v["source"].get(k) for k in ("source", "title", "channel", "view_count")} for v in videos],
    }
    spread = {}
    for target, path in NUMBERS.items():
        values = [dig(v, path) for v in videos]
        known = [x for x in values if x is not None]
        put(style, target, round(statistics.median(known), 3) if known else None)
        if known:
            spread[target] = agreement(values)[1] or "mixed" if len(known) > 1 else "one video"
    shapes = Counter((v["format"]["width"], v["format"]["height"], v["format"]["aspect"]) for v in videos)
    (w, h, ratio), _ = shapes.most_common(1)[0]
    style["format"].update(width=w, height=h, aspect=ratio)
    style["edit"]["cut_mix_pct"] = shares([dig(v, "shots.cut_types") for v in videos])
    punches = [z for v in videos for z in dig(v, "shots.punch_zooms") or [] if z and z > 1]
    style["edit"]["punch_scale"] = round(statistics.median(punches), 2) if punches else None
    style["camera"]["mix_pct"] = shares([dig(v, "camera.time_share_pct") for v in videos])
    style["face"]["framing_pct"] = shares([dig(v, "faces.sizes") for v in videos])
    palette = [p for v in videos for p in (dig(v, "colour.palette") or [])[:4]]
    style["colour"]["palette"] = [p["hex"] for p in sorted(palette, key=lambda p: -p["share"])][:8]
    style["captions"]["colours"] = [c["hex"] for v in videos for c in (dig(v, "text.captions.colours") or [])[:2]]
    style["sound"]["genre"], style["sound"]["mood"] = heard(videos, "clap_style"), heard(videos, "clap_mood")
    style["sound"]["effects_per_min"], style["sound"]["effects"] = effects(videos)
    style["spread"] = spread
    old = read_json(a.out, {}) or {}
    style["seen"] = {**SEEN, **(old.get("seen") or {})}
    write_json(a.out, style)
    steady = sum(1 for x in spread.values() if x == "STEADY")
    print(f"wrote {a.out}: {steady} steady traits of {len(spread)}")


if __name__ == "__main__":
    main()
