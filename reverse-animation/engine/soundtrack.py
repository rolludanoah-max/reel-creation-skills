"""Make track.wav for a film: a synthesised music bed and effects, plus the voice if there is one.

Usage: python -I soundtrack.py <film.json> <style.json> <track.wav> [--voice voice.wav] [--music bed.wav] [--no-effects]

Tempo, bed level, effect rate and loudness come from the style. Everything is synthesised here, so nothing
is borrowed from the studied videos. --music replaces the bed with a file the user has the rights to."""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe.toolbox import read_audio, read_json  # noqa: E402

SR = 48000
DARK = {"dark music", "tense music", "sad music", "aggressive music"}


def tone(freq, secs, attack=0.01, release=0.3, shape="soft"):
    t = np.arange(int(secs * SR)) / SR
    harmonics = {"soft": (1, 0.25, 0.08), "bass": (1, 0.5, 0.2), "bright": (1, 0.6, 0.4, 0.25)}[shape]
    wave = sum(a * np.sin(2 * np.pi * freq * (n + 1) * t) for n, a in enumerate(harmonics))
    gate = np.minimum(1, t / attack) * np.minimum(1, (secs - t) / release).clip(0)
    return wave * gate


def drop(track, sound, at, gain=1.0):
    i = int(at * SR)
    if i < len(track):
        n = min(len(sound), len(track) - i)
        track[i : i + n] += sound[:n] * gain


def make_bed(length, bpm, dark, rng):
    beat, out = 60 / bpm, np.zeros(int(length * SR))
    minor, major = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)], [
        (60, 64, 67),
        (55, 59, 62),
        (57, 60, 64),
        (53, 57, 60),
    ]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731
    noise = rng.normal(size=int(0.05 * SR)) * np.exp(-np.linspace(0, 8, int(0.05 * SR)))
    t = np.arange(int(0.22 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * t + 6 * (1 - np.exp(-t * 28)))) * np.exp(-t * 16)
    for b in range(int(length / beat) + 1):
        chord = (minor if dark else major)[(b // 4) % 4]
        if b % 4 == 0:
            for note in chord:
                drop(out, tone(hz(note), beat * 4, 0.15, 0.6), b * beat, 0.12)
        drop(out, tone(hz(chord[0] - 24), beat * 0.9, 0.01, 0.15, "bass"), b * beat, 0.2)
        drop(out, kick, b * beat, 0.5 if b % 2 == 0 else 0.25)
        drop(out, noise, (b + 0.5) * beat, 0.05)
        drop(out, tone(hz(chord[b % 3] + 12), beat * 0.45, 0.005, 0.2, "bright"), (b + 0.5) * beat, 0.05)
    return out


def effect(kind, rng):
    if kind == "whoosh":
        n = int(0.4 * SR)
        x = np.cumsum(rng.normal(size=n))
        x = np.diff(x - np.convolve(x, np.ones(400) / 400, "same"), prepend=0)
        return x / np.abs(x).max() * np.sin(np.linspace(0, np.pi, n)) ** 2
    if kind == "hit":
        t = np.arange(int(0.5 * SR)) / SR
        return np.sin(2 * np.pi * (55 * t + 4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 8)
    t = np.arange(int(0.12 * SR)) / SR
    return np.sin(2 * np.pi * (500 * t + 1800 * t * t)) * np.exp(-t * 35)


def level(x):
    loud = np.abs(x) > 1e-4
    return float(np.sqrt((x[loud] ** 2).mean())) if loud.any() else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("style")
    ap.add_argument("out")
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--no-effects", action="store_true")
    a = ap.parse_args()
    film, style = read_json(a.film), read_json(a.style)
    if film is None or style is None:
        raise SystemExit("film.json or style.json is missing")
    sound, rng = style["sound"], np.random.default_rng(3)
    n = int(film["length"] * SR)
    fit = lambda x: np.pad(x[:n], (0, max(0, n - len(x))))  # noqa: E731
    voice = fit(read_audio(a.voice, SR)) if a.voice else np.zeros(n)
    want_bed = a.music or sound.get("music_pct") is None or sound["music_pct"] >= 10
    if a.music:
        bed = read_audio(a.music, SR)
        bed = fit(np.tile(bed, n // max(1, len(bed)) + 1))
    elif want_bed:
        bed = fit(
            make_bed(film["length"], min(180, max(60, sound.get("bpm") or 110)), bool(DARK & set(sound.get("mood") or [])), rng)
        )
    else:
        bed = np.zeros(n)
    base = level(voice) or 0.1
    if level(bed):
        under = max(-35, min(0, sound.get("bed_under_voice_db") or -18)) if a.voice else 0
        bed = bed / level(bed) * base * 10 ** (under / 20)
        fade = min(n, int(0.6 * SR))
        bed[-fade:] *= np.linspace(1, 0, fade)
    fx = np.zeros(n)
    count = 0
    if not a.no_effects:
        rate = sound.get("effects_per_min")
        budget = round((8 if rate is None else rate) * film["length"] / 60)
        moments = sorted(film["shots"][1:], key=lambda s: {"whip": 0, "flash": 1, "punch": 2}.get(s["in"], 3))[:budget]
        for s in moments:
            kind = {"whip": "whoosh", "flash": "hit", "punch": "pop"}.get(s["in"], "whoosh")
            drop(fx, effect(kind, rng), max(0, s["start"] - (0.2 if kind == "whoosh" else 0)), base * 0.9)
            count += 1
    mix = voice + bed + fx
    peak = np.abs(mix).max()
    if peak == 0:
        raise SystemExit("nothing to write: no voice, bed or effects")
    pcm = (mix / peak * 0.8 * 32767).astype("<i2").tobytes()

    target = max(-24, min(-9, sound.get("lufs") or -14))
    r = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "s16le",
            "-ar",
            str(SR),
            "-ac",
            "1",
            "-i",
            "-",
            "-af",
            f"loudnorm=I={target}:TP=-1:LRA=7",
            "-ar",
            str(SR),
            "-ac",
            "2",
            a.out,
        ],
        input=pcm,
        capture_output=True,
    )
    if r.returncode:
        raise SystemExit(r.stderr.decode(errors="replace"))
    print(
        f"{a.out}: {film['length']}s at {target} LUFS, voice {'yes' if a.voice else 'no'}, bed {'yes' if level(bed) else 'no'}, {count} effects"
    )


if __name__ == "__main__":
    main()
