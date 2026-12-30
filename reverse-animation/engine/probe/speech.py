"""Transcript, pace and voice tone."""

import math
import numpy as np
import os
import re
from collections import Counter
from .session import recall, ses, stage
from .toolbox import clock, level_db, read_audio, write_json

WORD = re.compile("[A-Za-z0-9']+")


def write_down_speech(a16):
    """Whisper transcript with word times. The voice filter stays off because it can drop speech under music;
    invented sign-offs are removed and noted."""
    c = recall("transcript.json")
    if c is not None:
        return c
    stage(f"transcribe (faster-whisper {ses.opts.model}, CPU int8)")
    from faster_whisper import WhisperModel

    model = WhisperModel(ses.opts.model, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 8)
    segs, info = model.transcribe(
        a16,
        language=ses.opts.lang,
        word_timestamps=True,
        vad_filter=ses.opts.vad,
        condition_on_previous_text=False,
        beam_size=5,
    )
    out, dropped = ([], [])
    halluc = re.compile(
        "^(thanks for watching|thank you for watching|please subscribe|subtitles by|like and subscribe)[.! ]*$",
        re.I,
    )
    for s in segs:
        text = s.text.strip()
        weak = s.no_speech_prob > 0.5 and s.avg_logprob < -0.6
        canned = bool(halluc.match(text)) and (
            s.no_speech_prob > 0.2 or s.avg_logprob < -0.5 or s.end > len(a16) / 16000 - 2
        )
        if weak or canned:
            dropped.append(
                {
                    "start": round(s.start, 2),
                    "text": text,
                    "no_speech": round(s.no_speech_prob, 2),
                    "logprob": round(s.avg_logprob, 2),
                }
            )
            continue
        out.append(
            {
                "start": round(s.start, 2),
                "end": round(s.end, 2),
                "text": text,
                "words": [
                    {
                        "w": w.word.strip(),
                        "s": round(w.start, 3),
                        "e": round(w.end, 3),
                        "p": round(w.probability, 2),
                    }
                    for w in s.words or []
                ],
            }
        )
    if dropped:
        ses.notes.append(
            f"transcript: dropped {len(dropped)} likely-invented segment(s): "
            + "; ".join((f'''{clock(d['start'])} "{d['text'][:40]}"''' for d in dropped))
        )
    c = {
        "language": info.language,
        "language_p": round(info.language_probability, 2),
        "segments": out,
        "dropped": dropped,
    }
    write_json(ses.cache / "transcript.json", c)
    return c


def speech_stats(tx):
    """Pace, pauses, sentences and forms of address."""
    words = [w for s in tx["segments"] for w in s["words"] if WORD.search(w["w"])]
    if not words:
        return ({"words": 0}, words)
    n = len(words)
    span = max(0.1, words[-1]["e"] - words[0]["s"])
    gaps = [(a["e"], b["s"]) for a, b in zip(words, words[1:]) if b["s"] - a["e"] >= 0.25]
    gl = [b - a for a, b in gaps]
    talk = 0.0
    cur_s, cur_e = (words[0]["s"], words[0]["e"])
    for w in words[1:]:
        if w["s"] - cur_e < 0.3:
            cur_e = max(cur_e, w["e"])
        else:
            talk += cur_e - cur_s
            cur_s, cur_e = (w["s"], w["e"])
    talk += cur_e - cur_s
    bins = 10
    edges = np.linspace(0, ses.length, bins + 1)
    curve = []
    for i in range(bins):
        k = sum((1 for w in words if edges[i] <= w["s"] < edges[i + 1]))
        curve.append(round(k / ((edges[i + 1] - edges[i]) / 60), 0))
    text = " ".join((s["text"] for s in tx["segments"]))
    sents = [s for s in re.split("(?<=[.!?])\\s+", text) if WORD.search(s)]
    low = [WORD.findall(w["w"].lower())[0] if WORD.findall(w["w"].lower()) else "" for w in words]
    cnt = Counter(low)
    per100 = lambda keys: round(sum((cnt[k] for k in keys)) / n * 100, 1)
    m = {
        "language": tx.get("language"),
        "words": n,
        "first_word_at": round(words[0]["s"], 2),
        "words_first_3s": sum((1 for w in words if w["s"] < 3.0)),
        "opening_words": " ".join((w["w"] for w in words[:25])),
        "wpm_while_talking": round(n / (talk / 60)) if talk else None,
        "wpm_overall": round(n / (ses.length / 60)),
        "wpm_span": round(n / (span / 60)),
        "talk_coverage_pct": round(talk / ses.length * 100, 1),
        "wpm_by_tenth": curve,
        "pauses_025": len(gl),
        "pauses_per_min": round(len(gl) / (ses.length / 60), 1),
        "pause_median": round(float(np.median(gl)), 2) if gl else 0,
        "pause_p90": round(float(np.percentile(gl, 90)), 2) if gl else 0,
        "pauses_over_07": sum((1 for g in gl if g >= 0.7)),
        "longest_pause": round(max(gl), 2) if gl else 0,
        "sentences": len(sents),
        "words_per_sentence": round(n / max(1, len(sents)), 1),
        "questions": text.count("?"),
        "you_per_100": per100(["you", "your", "you're", "yours", "yourself"]),
        "i_per_100": per100(["i", "i'm", "my", "me", "i've", "i'll", "mine"]),
        "we_per_100": per100(["we", "our", "we're", "us"]),
        "numbers": len(re.findall("\\b\\d[\\d,.%$]*\\b", text)),
        "low_confidence_words": sum((1 for w in words if w.get("p", 1) < 0.5)),
    }
    return (m, words)


def voice_tone(words, st):
    """Tone balance and compression of the voice."""
    sr = 16000
    src = st[0] if st else ses.video
    a = read_audio(src, sr)
    if not words:
        return None
    segs = [a[int(w["s"] * sr) : int(w["e"] * sr)] for w in words]
    x = np.concatenate([s for s in segs if len(s)]) if segs else np.array([])
    if len(x) < sr:
        return None
    from scipy.signal import welch

    f, pxx = welch(x, sr, nperseg=2048)

    def band(lo, hi):
        return float(pxx[(f >= lo) & (f < hi)].sum() + 1e-12)

    mid = band(800, 1250)
    r = level_db(x, 800)
    pk = np.array(
        [20 * np.log10(np.abs(x[i * 800 : (i + 1) * 800]).max() + 1e-09) for i in range(len(x) // 800)]
    )
    crest = float(np.median(pk - r[: len(pk)])) if len(pk) else None
    return {
        "low_63_200_vs_1k_db": round(10 * math.log10(band(63, 200) / mid), 1),
        "presence_2_5k_vs_1k_db": round(10 * math.log10(band(2000, 5000) / mid), 1),
        "air_5_8k_vs_1k_db": round(10 * math.log10(band(5000, 7900) / mid), 1),
        "centroid_hz": round(float((pxx * f).sum() / pxx.sum())),
        "crest_db": round(crest, 1) if crest else None,
        "note": "crest under ~10 dB = heavily compressed; low end above 0 dB = boomy/close mic",
    }
