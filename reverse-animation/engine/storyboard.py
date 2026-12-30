"""Draft film.json from a script and a learned style: word times, captions, cuts and camera moves.

Usage: python -I storyboard.py <script.txt> <style.json> <film.json> [--voice voice.wav]

One paragraph of the script is one scene. With --voice the recording sets the timing (Whisper word times);
without it words are spaced at the style's own pace, for a silent draft. The draft follows the measured
rhythm; sets, actors and actions are placeholders to direct by hand. An existing film.json is never overwritten."""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe.toolbox import read_audio, read_json, write_json  # noqa: E402

MOVES = {
    "push in": "push in",
    "pull out": "pull out",
    "snap zoom": "snap zoom",
    "pan/slide": "slide",
    "locked": "locked",
    "handheld": "handheld",
    "handheld push/pull": "handheld",
}
FRAMES = {"extreme close-up": "face", "close-up": "close", "medium close-up": "chest", "medium": "waist", "wide": "wide"}
ENTRIES = {"new": "cut", "jump": "cut", "punch": "punch", "transition": "whip"}


def spoken_words(voice):
    from faster_whisper import WhisperModel

    parts, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(
        read_audio(voice, 16000), language="en", word_timestamps=True, condition_on_previous_text=False
    )
    return [{"text": w.word.strip(), "start": w.start, "end": w.end} for p in parts for w in p.words or []]


def spaced_words(text, wpm):
    out, t = [], 0.15
    for token in text.split():
        long = 60 / wpm * (0.55 + 0.09 * min(len(token), 10))
        out.append({"text": token, "start": t, "end": t + long})
        t += long + (0.32 if token[-1] in ".!?" else 0.14 if token[-1] in ",;:" else 0)
    return out


def dealt(mix, names, count, fallback):
    """Deal names out in the measured proportions, spread evenly rather than in blocks."""
    table = {}
    for key, share in (mix or {}).items():
        if key in names:
            table[names[key]] = table.get(names[key], 0) + share
    if not table:
        return [fallback] * count
    total, given, out = sum(table.values()), dict.fromkeys(table, 0), []
    for i in range(count):
        pick = max(table, key=lambda k: table[k] / total * (i + 1) - given[k])
        given[pick] += 1
        out.append(pick)
    return out


def scene_starts(paragraphs, words):
    """Time of each paragraph's first word. Counts are scaled, since a transcript can split words differently."""
    sizes = [len(p.split()) for p in paragraphs]
    scale, seen, out = len(words) / sum(sizes), 0, []
    for s in sizes:
        out.append(words[min(len(words) - 1, round(seen * scale))]["start"])
        seen += s
    return [0.0] + out[1:]


def cut_points(words, scenes, length, style):
    """Cuts on word starts, as long apart as the style's shots; every scene start is a cut."""
    edit = style["edit"]
    middle = edit.get("shot_median_s") or 2.5
    low, high = edit.get("shot_p10_s") or middle * 0.6, edit.get("shot_p90_s") or middle * 1.6
    rate = edit.get("cuts_per_min")
    beat = [middle, low, middle, high, middle]
    if rate:  # shots must average what the cut rate says, whatever the shape of the spread
        k = (60 / rate) / (sum(beat) / len(beat))
        beat = [b * k for b in beat]
    beat = [max(0.35, b) for b in beat]
    opening = max(0.35, edit.get("first_cut_s") or beat[0])
    cuts, i = [0.0], 0
    for start, end in zip(scenes, scenes[1:] + [length]):
        if start > cuts[-1] + 0.2:
            cuts.append(start)
        while True:
            aim = opening if len(cuts) == 1 else cuts[-1] + beat[i % len(beat)]
            if aim > end - 0.3:
                break
            near = min(
                (w["start"] for w in words if cuts[-1] + 0.3 < w["start"] < end - 0.3), key=lambda s: abs(s - aim), default=None
            )
            if near is None:
                break
            cuts.append(near)
            i += 1
    return cuts


def make_captions(words, style, length):
    cap = style["captions"]
    size = max(1, round(cap.get("words") or 3))
    lead = max(-0.25, min(0.25, cap.get("lead_s") or 0))
    upper = (cap.get("all_caps_pct") or 0) >= 50
    groups, now = [], []
    for w in words:
        now.append(w)
        if len(now) == size or w["text"][-1] in ".!?":
            groups.append(now)
            now = []
    if now:
        groups.append(now)
    out = []
    for g in groups:
        text = re.sub(r"[.,;:]+$", "", " ".join(w["text"] for w in g))
        out.append({"start": max(0, g[0]["start"] + lead), "end": g[-1]["end"] + lead, "text": text.upper() if upper else text})
    for a, b in zip(out, out[1:]):
        if b["start"] - a["end"] < 0.35:
            a["end"] = b["start"]
    out[-1]["end"] = min(length, out[-1]["end"] + 0.3)
    return [{**c, "start": round(c["start"], 3), "end": round(c["end"], 3)} for c in out]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("style")
    ap.add_argument("film")
    ap.add_argument("--voice")
    a = ap.parse_args()
    if Path(a.film).exists():
        raise SystemExit(f"{a.film} exists: move it away first, it may hold directing work")
    text = Path(a.script).read_text(encoding="utf-8-sig")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paragraphs:
        raise SystemExit("the script is empty")
    style = read_json(a.style)
    if style is None:
        raise SystemExit(f"no style at {a.style}")
    words = spoken_words(a.voice) if a.voice else spaced_words(" ".join(paragraphs), style["voice"].get("wpm") or 170)
    if not words:
        raise SystemExit("no words were heard in the voice file")
    length = round(words[-1]["end"] + 0.8, 2)
    scenes = scene_starts(paragraphs, words)
    cuts = cut_points(words, scenes, length, style)
    moves = dealt(style["camera"].get("mix_pct"), MOVES, len(cuts), "push in")
    frames = dealt(style["face"].get("framing_pct"), FRAMES, len(cuts), "waist")
    entries = dealt(style["edit"].get("cut_mix_pct"), ENTRIES, len(cuts), "cut")
    shots = []
    for i, start in enumerate(cuts):
        end = cuts[i + 1] if i + 1 < len(cuts) else length
        scene = max(k for k, s in enumerate(scenes) if s <= start + 0.01)
        opening = any(abs(start - s) < 0.01 for s in scenes)
        shots.append(
            {
                "start": round(start, 3),
                "end": round(end, 3),
                "scene": scene + 1,
                "says": " ".join(w["text"] for w in words if start <= w["start"] < end),
                "in": "cut" if i == 0 else entries[i],
                "set": "field",
                "time": "day",
                "camera": {
                    "move": moves[i],
                    "frame": "wide" if opening else frames[i],
                    "side": [0, 28, -28][i % 3],
                    "focus": "hero",
                },
                "actors": [{"id": "hero", "action": "idle", "x": 0, "z": 0}],
                "props": [],
            }
        )
    fps = style["format"].get("fps") or 30
    ratio = style["format"]["width"] / style["format"]["height"]
    width, height = (1080, round(1080 / ratio / 2) * 2) if ratio <= 1 else (round(1080 * ratio / 2) * 2, 1080)
    cap = style["captions"]
    film = {
        "width": width,
        "height": height,
        "fps": 60 if fps > 45 else 24 if fps < 24.5 else 30,
        "length": length,
        "look": "toon",
        "palette": {
            "sky": "#8EC9E8",
            "far": "#6FA3A8",
            "ground": "#8DBB6A",
            "accent": "#E4572E",
            "line": "#1B1B22",
            "light": "#FFF3DC",
        },
        "cast": {"hero": {"skin": "#D9A07A", "hair": "#2B2230", "top": "#E4572E", "bottom": "#2F4858", "height": 1.7}},
        "captionStyle": {
            "y": cap.get("y_pct") or 75,
            "size": round((cap.get("cap_px_at_1080w") or 50) / 0.72),
            "fill": "#FFFFFF",
            "line": "#101014",
            "font": "Arial Black, Arial, sans-serif",
        },
        "punch": style["edit"].get("punch_scale") or 1.15,
        "push": abs(style["camera"].get("push_pct_s") or 3),
        "audio": None,
        "shots": shots,
        "captions": make_captions(words, style, length),
    }
    write_json(a.film, film)
    print(
        f"{a.film}: {length}s, {len(shots)} shots, {len(film['captions'])} captions, {(len(shots) - 1) / length * 60:.1f} cuts/min"
    )


if __name__ == "__main__":
    main()
