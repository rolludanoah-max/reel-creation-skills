"""Loudness, stems, music bed, tempo and effects."""

import math
import numpy as np
import re
from bisect import bisect_left
from collections import Counter
from .session import ses, stage
from .toolbox import demucs_python, level_db, read_audio, shell


def read_loudness():
    """EBU R128 loudness of the mix."""
    r = shell(
        [
            "ffmpeg",
            "-nostats",
            "-i",
            ses.video,
            "-vn",
            "-filter_complex",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ]
    )
    e = r.stderr

    def last(pat):
        m = re.findall(pat, e)
        return float(m[-1]) if m else None

    return {
        "lufs": last("I:\\s+(-?[\\d.]+) LUFS"),
        "lra": last("LRA:\\s+([\\d.]+) LU"),
        "true_peak": last("Peak:\\s+(-?[\\d.]+) dBFS"),
    }


def talking_mask(words, n, hop_s):
    """True where a word is spoken."""
    m = np.zeros(n, bool)
    for w in words:
        m[int(w["s"] / hop_s) : int(math.ceil(w["e"] / hop_s))] = True
    return m


def gap_mask(words, n, hop_s, min_gap=0.4, trim=0.1):
    """True inside pauses between words."""
    m = np.zeros(n, bool)
    for a, b in zip(words, words[1:]):
        if b["s"] - a["e"] >= min_gap:
            m[int((a["e"] + trim) / hop_s) : int((b["s"] - trim) / hop_s)] = True
    return m


def split_stems():
    """Voice and everything else as two files (Demucs). Seeded, so a re-run gives the same stems."""
    want = ses.opts.stems == "on" or (ses.opts.stems == "auto" and ses.length <= 400)
    if not want or not ses.media["audio"]:
        return None
    voc = ses.cache / "stems" / "htdemucs" / "audio44" / "vocals.wav"
    acc = voc.with_name("no_vocals.wav")
    if voc.exists() and acc.exists() and (not ses.opts.force):
        return (voc, acc)
    py = demucs_python()
    if not py:
        ses.notes.append(
            "stems: Demucs isn't installed (pip install demucs in this venv); music and SFX measured on the mix"
        )
        return None
    stage("separating voice from music (Demucs htdemucs)")
    wav = ses.cache / "audio44.wav"
    shell(["ffmpeg", "-y", "-v", "error", "-i", ses.video, "-vn", "-ac", "2", "-ar", "44100", wav])
    r = shell(
        [
            py,
            "-c",
            "import random, sys; random.seed(0); from demucs.separate import main; main(sys.argv[1:])",
            "--two-stems=vocals",
            "-n",
            "htdemucs",
            "-o",
            ses.cache / "stems",
            wav,
        ],
        timeout=7200,
    )
    if not voc.exists():
        ses.notes.append("stems: demucs failed: " + (r.stderr or "")[-300:])
        return None
    return (voc, acc)


def onset_curve(x, sr=16000, n_fft=1024, hop=256):
    """Spectral flux over time."""
    n = 1 + (len(x) - n_fft) // hop
    if n < 8:
        return (np.zeros(1), sr / hop)
    win = np.hanning(n_fft).astype(np.float32)
    out = np.empty(n, np.float32)
    prev = None
    for i0 in range(0, n, 2048):
        i1 = min(n, i0 + 2048)
        idx = np.arange(n_fft)[None, :] + hop * np.arange(i0, i1)[:, None]
        mag = np.log1p(100 * np.abs(np.fft.rfft(x[idx] * win, axis=1)))
        if prev is not None:
            mag_full = np.vstack([prev[None, :], mag])
        else:
            mag_full = np.vstack([mag[:1], mag])
        out[i0:i1] = np.maximum(0, np.diff(mag_full, axis=0)).sum(1)
        prev = mag[-1]
    return (out, sr / hop)


def find_tempo(env, rate):
    """Beats per minute by autocorrelation, with beat times."""
    e = env - env.mean()
    if len(e) < rate * 8:
        return None
    ac = np.correlate(e, e, "full")[len(e) - 1 :]
    if ac[0] <= 0:
        return None
    lags = np.arange(int(rate * 60 / 200), int(rate * 60 / 60) + 1)
    bpms = 60 * rate / lags
    prior = np.exp(-0.5 * (np.log2(bpms / 120) / 0.9) ** 2)
    score = ac[lags] * prior
    k = int(score.argmax())
    lag = lags[k]
    if 0 < k < len(lags) - 1:
        y0, y1, y2 = (ac[lag - 1], ac[lag], ac[lag + 1])
        den = y0 - 2 * y1 + y2
        lag = lag + (0.5 * (y0 - y2) / den if den else 0)
    period = lag / rate
    phases = np.arange(0, int(lag))
    best = max(
        phases,
        key=lambda ph: env[np.round(np.arange(ph, len(env), lag)).astype(int).clip(0, len(env) - 1)].sum(),
    )
    beats = [round(float(b / rate), 3) for b in np.arange(best, len(env), lag)]
    return {
        "bpm": round(60 / period, 1),
        "confidence": round(float(ac[int(round(lag))] / ac[0]), 3),
        "beats": beats,
    }


def read_sound(words, st, events):
    """Bed level, ducking, tempo and possible effects. An effect must rise above the median and above recent peaks,
    or every drum hit would count."""
    res = {}
    sr = 16000
    if st is None:
        a = read_audio(ses.video, sr)
        hop = 800
        r = level_db(a, hop)
        sm = talking_mask(words, len(r), hop / sr)
        pm = gap_mask(words, len(r), hop / sr)
        if sm.any() and pm.sum() > 10:
            sp, gp = (float(np.median(r[sm])), float(np.median(r[pm])))
            res["bed"] = {
                "method": "mix, word gaps",
                "speech_db": round(sp, 1),
                "gaps_db": round(gp, 1),
                "verdict": (
                    "something plays under the pauses (bed or room tone)"
                    if gp > -50 and sp - gp < 28
                    else "near-silent pauses: no bed, or a very low one"
                ),
            }
        res["sfx"] = None
        return (res, None)
    voc, acc = st
    v = read_audio(voc, sr)
    m = read_audio(acc, sr)
    hop = 800
    rv, rm = (level_db(v, hop), level_db(m, hop))
    n = min(len(rv), len(rm))
    rv, rm = (rv[:n], rm[:n])
    sm = talking_mask(words, n, hop / sr)
    pm = gap_mask(words, n, hop / sr)
    cov = float((rm > -45).mean())
    bed = {
        "method": "demucs stems",
        "coverage_pct": round(cov * 100, 1),
        "bed_db_median": round(float(np.median(rm)), 1),
        "voice_db_median": round(float(np.median(rv[sm])), 1) if sm.any() else None,
    }
    if sm.any():
        bed["under_voice_db"] = round(float(np.median(rm[sm]) - np.median(rv[sm])), 1)
    if pm.sum() > 5 and sm.any():
        bed["ducking_db"] = round(float(np.median(rm[pm]) - np.median(rm[sm])), 1)
    bed["verdict"] = (
        "continuous non-voice layer (music or room tone: ear.py says which)"
        if cov >= 0.6
        else "intermittent non-voice sound" if cov >= 0.2 else "near-silent under the voice"
    )
    res["bed"] = bed
    env, rate = onset_curve(m, sr)
    tp = find_tempo(env, rate) if cov >= 0.3 else None
    if tp:
        per = 60 / tp["bpm"]
        if ses.cut_times:
            dist = [
                min(
                    (
                        abs(c - b)
                        for b in tp["beats"][
                            max(0, bisect_left(tp["beats"], c) - 1) : bisect_left(tp["beats"], c) + 1
                        ]
                    )
                )
                for c in ses.cut_times
                if tp["beats"]
            ]
            on = sum((1 for d_ in dist if d_ <= 0.05)) / len(dist)
            chance = min(1.0, 0.1 / per)
            tp["cuts_on_beat_pct"] = round(on * 100, 1)
            tp["chance_pct"] = round(chance * 100, 1)
            tp["cuts_follow_beat"] = bool(on > 1.8 * chance and tp["confidence"] > 0.15)
        beats = tp.pop("beats")
        res["tempo"] = tp
    else:
        beats = None
    h2 = 160
    r10 = level_db(m, h2)
    from scipy.ndimage import median_filter

    floor = median_filter(r10, size=101, mode="nearest")
    rise = r10 - floor
    prev_peak = np.full(len(r10), -120.0)
    w3 = int(3.0 * sr / h2)
    for t0 in range(0, len(r10), 10):
        lo, hi = (max(0, t0 - w3), max(0, t0 - int(0.2 * sr / h2)))
        if hi > lo:
            prev_peak[t0 : t0 + 10] = np.percentile(r10[lo:hi], 90)
    ev = []
    last_t = -1
    for t in range(1, len(r10) - 1):
        over = r10[t] - prev_peak[t]
        if r10[t] < -42 or not (rise[t] >= 10 and over >= 3 or (rise[t] >= 4 and over >= 6)):
            continue
        if r10[t] < r10[max(0, t - 8) : t + 9].max():
            continue
        if (t - last_t) * h2 / sr < 0.15:
            continue
        on_ = t
        while on_ > 0 and r10[on_ - 1] > floor[on_ - 1] + 3 and (t - on_ < 80):
            on_ -= 1
        off = t
        while off + 1 < len(r10) and r10[off + 1] > r10[t] - 12 and (off - t < 200):
            off += 1
        seg = m[on_ * h2 : max(on_ * h2 + 1024, off * h2)]
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        fq = np.fft.rfftfreq(len(seg), 1 / sr)
        cent = float((spec * fq).sum() / (spec.sum() + 1e-09))
        dur = (off - on_) * h2 / sr
        attack = (t - on_) * h2 / sr
        kind = (
            "whoosh/riser"
            if dur >= 0.3 and attack >= 0.12
            else "low hit/boom" if cent < 350 else "click/tick" if cent > 3000 else "hit/pop"
        )
        tt = t * h2 / sr
        j = bisect_left(ses.cut_times, tt - 0.5)
        near_cut = None
        for c in ses.cut_times[j : j + 3]:
            if -0.15 <= tt - c <= 0.4:
                near_cut = round(tt - c, 2)
                break
        near_txt = None
        for e in events or []:
            if -0.15 <= tt - e["start"] <= 0.4:
                near_txt = round(tt - e["start"], 2)
                break
        on_beat = bool(
            beats
            and min(
                (abs(tt - b) for b in beats[max(0, bisect_left(beats, tt) - 1) : bisect_left(beats, tt) + 1]),
                default=9,
            )
            <= 0.035
        )
        ev.append(
            {
                "t": round(tt, 2),
                "kind": kind,
                "peak_db": round(float(r10[t]), 1),
                "rise_db": round(float(rise[t]), 1),
                "dur": round(dur, 2),
                "centroid_hz": round(cent),
                "after_cut": near_cut,
                "after_text": near_txt,
                "on_beat": on_beat,
                "vs_voice_db": round(float(r10[t] - np.median(rv[sm])), 1) if sm.any() else None,
            }
        )
        last_t = t
    q = [0, 0, 0, 0]
    for e in ev:
        q[min(3, int(e["t"] / ses.length * 4))] += 1
    res["sfx"] = {
        "count": len(ev),
        "per_min": round(len(ev) / (ses.length / 60), 1),
        "near_cut_pct": round(sum((1 for e in ev if e["after_cut"] is not None)) / max(1, len(ev)) * 100, 1),
        "near_text_pct": round(
            sum((1 for e in ev if e["after_text"] is not None)) / max(1, len(ev)) * 100, 1
        ),
        "on_beat_pct": round(sum((1 for e in ev if e["on_beat"])) / max(1, len(ev)) * 100, 1),
        "kinds": dict(Counter((e["kind"] for e in ev))),
        "by_quarter": q,
        "median_vs_voice_db": (
            round(float(np.median([e["vs_voice_db"] for e in ev if e["vs_voice_db"] is not None])), 1)
            if ev and sm.any()
            else None
        ),
        "cuts_with_sfx_pct": round(
            sum((1 for c in ses.cut_times if any((-0.15 <= e["t"] - c <= 0.4 for e in ev))))
            / max(1, len(ses.cut_times))
            * 100,
            1,
        ),
        "events": ev,
    }
    curves = {
        "hop": hop / sr,
        "voice_db": [round(float(x), 1) for x in rv],
        "bed_db": [round(float(x), 1) for x in rm],
    }
    return (res, curves)
