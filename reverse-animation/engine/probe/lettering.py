"""On-screen text and captions."""

import cv2
import math
import numpy as np
import re
from .picture import still_time
from .session import recall, ses, stage
from .toolbox import percentile, shell, stream_frames, to_even, to_hex, write_json

NON_ALNUM = re.compile("[^A-Z0-9]")


def read_text(frames):
    """OCR over at most 400 stills."""
    c = recall("ocr.json")
    if c is not None:
        return c
    if ses.opts.ocr == "off":
        return None
    try:
        from rapidocr_onnxruntime import RapidOCR
    except Exception as e:
        ses.notes.append(f"ocr: rapidocr not installed ({e})")
        return None
    every = max(1, math.ceil(len(frames) / 400))
    pick = list(range(0, len(frames), every))
    stage(f"on-screen text (OCR on {len(pick)} frames)")
    eng = RapidOCR()
    per = []
    for i in pick:
        im = cv2.imread(str(frames[i]))
        try:
            res, _ = eng(im, use_cls=False)
        except Exception as e:
            ses.notes.append(f"ocr frame {i}: {e}")
            res = None
        boxes = []
        for box, text, score in res or []:
            score = float(score)
            text = str(text).strip()
            if score < 0.6 or not text:
                continue
            xs = [pt[0] for pt in box]
            ys = [pt[1] for pt in box]
            boxes.append(
                {
                    "text": text,
                    "score": round(score, 2),
                    "x0": round(min(xs) / im.shape[1], 4),
                    "x1": round(max(xs) / im.shape[1], 4),
                    "y0": round(min(ys) / im.shape[0], 4),
                    "y1": round(max(ys) / im.shape[0], 4),
                }
            )
        per.append({"t": round(still_time(i), 2), "i": i, "boxes": boxes})
    c = {"frames": per, "step_s": every / ses.still_rate}
    write_json(ses.cache / "ocr.json", c)
    return c


def plain(s):
    """Upper-case letters and digits only."""
    return re.sub("[^A-Z0-9]+", " ", s.upper()).strip()


def group_text(oc):
    """Join OCR boxes that repeat across stills into timed pieces and find the caption band."""
    if not oc:
        return ([], None)
    capbox = []
    for fr in oc["frames"]:
        for b in fr["boxes"]:
            h = b["y1"] - b["y0"]
            cx = (b["x0"] + b["x1"]) / 2
            if h >= 0.022 and len(b["text"].split()) <= 7 and (abs(cx - 0.5) < 0.2):
                capbox.append((b["y0"] + b["y1"]) / 2)
    band = None
    if len(capbox) >= max(3, len(oc["frames"]) * 0.15):
        hist, edges = np.histogram(capbox, bins=20, range=(0, 1))
        k = int(hist.argmax())
        band = (max(0.0, edges[k] - 0.05), min(1.0, edges[k + 1] + 0.05))
    open_ev, events = ({}, [])
    dt = oc.get("step_s", 1 / ses.still_rate)
    for fi, fr in enumerate(oc["frames"]):
        seen = set()
        rows = {}
        for b in fr["boxes"]:
            cy = (b["y0"] + b["y1"]) / 2
            in_band = band is not None and band[0] <= cy <= band[1]
            key = ("CAP" if in_band else f"{round(cy * 10)}") + "|" + plain(b["text"])
            if in_band:
                rows.setdefault("CAP", []).append(b)
                continue
            rows[key] = [b]
        for key, bs in rows.items():
            bs = sorted(bs, key=lambda b: (round(b["y0"], 2), b["x0"]))
            text = " ".join((b["text"] for b in bs))
            k2 = key if key != "CAP" else "CAP|" + plain(text)
            if not plain(text):
                continue
            seen.add(k2)
            box = {
                "x0": min((b["x0"] for b in bs)),
                "x1": max((b["x1"] for b in bs)),
                "y0": min((b["y0"] for b in bs)),
                "y1": max((b["y1"] for b in bs)),
                "h": float(np.median([b["y1"] - b["y0"] for b in bs])),
                "lines": len({round(b["y0"], 2) for b in bs}),
            }
            if k2 in open_ev:
                open_ev[k2]["end"] = fr["t"] + dt
                open_ev[k2]["last"] = fi
            else:
                open_ev[k2] = {
                    "start": fr["t"],
                    "end": fr["t"] + dt,
                    "text": text,
                    "caption": key == "CAP",
                    "box": box,
                    "last": fi,
                    "frame": fr.get("i", fi),
                }
        for k2 in list(open_ev):
            if k2 not in seen and fi - open_ev[k2]["last"] > 1:
                events.append(open_ev.pop(k2))
    events += open_ev.values()
    for e in events:
        h = e["box"]["h"]
        e["kind"] = (
            "caption"
            if e["caption"]
            else "title" if h >= 0.035 and len(e["text"]) <= 40 else "ui/small" if h < 0.018 else "text"
        )
        e["start"], e["end"] = (round(e["start"], 2), round(e["end"], 2))
        for k in ("x0", "x1", "y0", "y1", "h"):
            e["box"][k] = round(e["box"][k], 4)
        e.pop("last", None)
    events.sort(key=lambda e: e["start"])
    return (events, band)


def glyph_sample(im, b, out):
    """Collect pixels that stand out from the edge of a text box."""
    H, W = im.shape[:2]
    x0, x1 = (int(b["x0"] * W), int(math.ceil(b["x1"] * W)))
    y0, y1 = (int(b["y0"] * H), int(math.ceil(b["y1"] * H)))
    cr = im[max(0, y0 - 3) : y1 + 3, max(0, x0 - 3) : x1 + 3].astype(np.float32)
    if cr.shape[0] < 6 or cr.shape[1] < 6:
        return
    flat = cr.reshape(-1, 3)
    bg = np.median(np.concatenate([cr[0], cr[-1], cr[:, 0], cr[:, -1]]), 0)
    fg = flat[np.linalg.norm(flat - bg, axis=1) > 70]
    if len(fg) > 20:
        out.append(fg[np.random.default_rng(1).choice(len(fg), size=min(400, len(fg)), replace=False)])


def measure_letters(crops):
    """Median letter height at 1080 px width, from rows with many sharp edges; ignores loose OCR boxes."""
    hs = []
    for im, b in crops[:120]:
        H, W = im.shape[:2]
        x0, x1 = (int(b["x0"] * W), int(math.ceil(b["x1"] * W)))
        y0, y1 = (int(b["y0"] * H), int(math.ceil(b["y1"] * H)))
        cr = im[max(0, y0 - 3) : y1 + 3, max(0, x0 - 3) : x1 + 3].astype(np.float32)
        if cr.shape[0] < 8 or cr.shape[1] < 8:
            continue
        g = cr.mean(2) if cr.ndim == 3 else cr
        cnt = (np.abs(np.diff(g, axis=1)) > 60).sum(1)
        if cnt.max() < 6:
            continue
        rows = np.where(cnt >= 0.3 * cnt.max())[0]
        runs = np.split(rows, np.where(np.diff(rows) > 2)[0] + 1)
        r = max(runs, key=len)
        hs.append((r[-1] - r[0] + 1) * 1080 / W)
    return round(float(np.median(hs))) if len(hs) >= 3 else None


def letter_colours(events, frames, crops=None):
    """Main colours of the caption letters: fill, outline, highlight."""
    pix = []
    if crops:
        for im, b in crops[:120]:
            glyph_sample(im, b, pix)
    else:
        for e in [e for e in events if e["kind"] == "caption"][:80]:
            im = cv2.imread(str(frames[min(len(frames) - 1, e["frame"])]))
            if im is not None:
                glyph_sample(im, e["box"], pix)
    if not pix:
        return None
    X = np.concatenate(pix).astype(np.float32)
    k = 4 if len(X) > 2000 else 3 if len(X) > 300 else 2
    _, lab, cen = cv2.kmeans(
        X, k, None, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 30, 1.0), 3, cv2.KMEANS_PP_CENTERS
    )
    sh = np.bincount(lab.ravel(), minlength=k) / len(lab)
    return [{"hex": to_hex(cen[i][::-1]), "share": round(float(sh[i]), 3)} for i in np.argsort(-sh)]


def match_to_voice(text, t0, t1, sp_words):
    """Spoken words inside a caption and when the first is said. OCR drops spaces, so letters are matched instead."""
    letters = NON_ALNUM.sub("", text.upper())
    if not letters:
        return (0, None)
    cand = [w for w in sp_words if t0 - 1.5 <= w["s"] <= t1 + 1.0]
    best = None
    for i in range(len(cand)):
        acc = ""
        for j in range(i, len(cand)):
            acc += NON_ALNUM.sub("", cand[j]["w"].upper())
            if acc == letters:
                cnt = (j - i + 1, cand[i]["s"])
                if best is None or abs(cand[i]["s"] - t0) < abs(best[1] - t0):
                    best = cnt
                break
            if len(acc) >= len(letters) or not letters.startswith(acc):
                break
    if best:
        return best
    n = len(text.split())
    return (n if n > 1 or len(letters) <= 8 else max(1, round(len(letters) / 4.7)), None)


def track_captions(band, sp_words):
    """Caption timing to the frame: watch the band on every frame, read it a few times a second, place each edge
    at the biggest change between two readings. Off-size and off-centre text is ignored."""
    c = recall("captions.json")
    if c is not None:
        return (c["events"], c["metrics"], None)
    try:
        from rapidocr_onnxruntime import RapidOCR
    except Exception:
        return (None, None, None)
    from difflib import SequenceMatcher

    rate_c = 8 if ses.length <= 180 else 4 if ses.length <= 600 else 2
    k = max(1, int(round(ses.fps / rate_c)))
    stage(f"caption track: band read {rate_c}x a second, edges found to the frame")
    Hf, Wf = (ses.media["height"], ses.media["width"])
    y0 = int(band[0] * Hf) // 2 * 2
    hb = min(to_even((band[1] - band[0]) * Hf), (Hf - y0) // 2 * 2)
    Wc = 240
    Hc = to_even(Wc * hb / Wf)
    d, prev = ([], None)
    for g in stream_frames(
        ses.video, f"fps={ses.fps},crop={Wf}:{hb}:0:{y0},scale={Wc}:{Hc}:flags=area", Wc, Hc, "gray"
    ):
        gi = g.astype(np.int16)
        d.append(0.0 if prev is None else float(np.abs(gi - prev).mean() / 255))
        prev = gi
    d = np.array(d)
    n = len(d)
    if n < 4:
        return (None, None, None)
    out = ses.cache / "capband"
    out.mkdir(exist_ok=True)
    for p_ in out.glob("*.jpg"):
        p_.unlink()
    Hs = to_even(720 * hb / Wf)
    flt = out / "_filter.txt"
    flt.write_text(
        f"fps={ses.fps},select='not(mod(n,{k}))',crop={Wf}:{hb}:0:{y0},scale=720:{Hs}:flags=area",
        encoding="utf-8",
    )
    shell(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            ses.video,
            "-/filter:v",
            flt,
            "-fps_mode",
            "passthrough",
            "-q:v",
            "2",
            out / "%05d.jpg",
        ]
    )
    files = sorted(out.glob("*.jpg"))
    eng = RapidOCR(det_limit_side_len=736, det_limit_type="max", det_model_path=None)
    samples, crops = ([], [])
    for i, f in enumerate(files):
        im = cv2.imread(str(f))
        if im is None:
            continue
        res, _ = eng(im, use_cls=False)
        bs = []
        for box, text, score in res or []:
            text = str(text).strip()
            if float(score) < 0.6 or not text:
                continue
            xs = [p_[0] for p_ in box]
            ys = [p_[1] for p_ in box]
            bb = {
                "text": text,
                "x0": min(xs) / im.shape[1],
                "x1": max(xs) / im.shape[1],
                "y0": min(ys) / im.shape[0],
                "y1": max(ys) / im.shape[0],
            }
            if (bb["y1"] - bb["y0"]) * hb / Hf >= 0.015:
                bs.append(bb)
        samples.append({"f": min(n - 1, i * k), "raw": bs, "im": im if i % 3 == 0 else None})
    cent = [b for s_ in samples for b in s_["raw"] if abs((b["x0"] + b["x1"]) / 2 - 0.5) < 0.12]
    capH = float(np.median([b["y1"] - b["y0"] for b in cent])) if cent else None
    lettered = [b["text"] for b in cent if re.search("[A-Za-z]", b["text"])]
    upper_style = bool(lettered) and sum((1 for t in lettered if t == t.upper())) / len(lettered) >= 0.8
    for s_ in samples:
        bs = [
            b
            for b in s_["raw"]
            if capH is None
            or (
                abs(b["y1"] - b["y0"] - capH) <= 0.4 * capH
                and abs((b["x0"] + b["x1"]) / 2 - 0.5) < 0.25
                and (not (upper_style and b["text"] != b["text"].upper()))
            )
        ]
        bs.sort(key=lambda x: (round(x["y0"], 1), x["x0"]))
        text = " ".join((x["text"] for x in bs))
        s_.update(key=NON_ALNUM.sub("", text.upper()), text=text, boxes=bs)
        if bs and s_["im"] is not None and (len(crops) < 80):
            crops += [(s_["im"], x) for x in bs]
        s_.pop("im")
    same = lambda a, b: a == b or (a and b and (SequenceMatcher(None, a, b).ratio() >= 0.88))
    for i in range(1, len(samples) - 1):
        if samples[i - 1]["key"] == samples[i + 1]["key"] and samples[i]["key"] != samples[i - 1]["key"]:
            samples[i].update(
                key=samples[i - 1]["key"], text=samples[i - 1]["text"], boxes=samples[i - 1]["boxes"]
            )
    runs = []
    for s_ in samples:
        if runs and same(runs[-1]["key"], s_["key"]):
            runs[-1]["last"] = s_["f"]
            runs[-1]["all"].append(s_)
            continue
        runs.append({"key": s_["key"], "first": s_["f"], "last": s_["f"], "all": [s_]})
    for i, r in enumerate(runs):
        if i == 0:
            r["a"] = 0 if r["first"] < k else r["first"]
        else:
            lo, hi = (runs[i - 1]["last"] + 1, r["first"])
            r["a"] = lo + int(np.argmax(d[lo : hi + 1])) if hi >= lo else r["first"]
            runs[i - 1]["b"] = r["a"]
    if runs:
        runs[-1]["b"] = min(n, runs[-1]["last"] + k)
    events, prev_key, prev_end = ([], "", -9.0)
    for r in runs:
        if not r["key"]:
            prev_key = ""
            continue
        best = max(r["all"], key=lambda s_: len(s_["key"]))
        bx = best["boxes"]
        st, en = (r["a"] / ses.fps, r["b"] / ses.fps)
        nw, said = match_to_voice(best["text"], st, en, sp_words)
        build = bool(prev_key and r["key"].startswith(prev_key) and (st - prev_end < 0.1))
        prev_key, prev_end = (r["key"], en)
        events.append(
            {
                "start": round(st, 3),
                "end": round(en, 3),
                "text": best["text"],
                "kind": "caption",
                "words": nw,
                "spoken_at": round(said, 3) if said is not None else None,
                "builds_on_previous": build,
                "box": {
                    "x0": round(min((b["x0"] for b in bx)), 4),
                    "x1": round(max((b["x1"] for b in bx)), 4),
                    "y0": round((y0 + min((b["y0"] for b in bx)) * hb) / Hf, 4),
                    "y1": round((y0 + max((b["y1"] for b in bx)) * hb) / Hf, 4),
                    "h": round(float(np.median([(b["y1"] - b["y0"]) * hb / Hf for b in bx])), 4),
                    "lines": len({round(b["y0"], 1) for b in bx}),
                },
            }
        )
    caps = [e for e in events if e["end"] - e["start"] <= 6]
    met = None
    if caps:
        holds = [e["end"] - e["start"] for e in caps]
        wpc = [e["words"] for e in caps if e["words"]]
        gaps = [b["start"] - a["end"] for a, b in zip(caps, caps[1:]) if b["start"] - a["end"] > 0.04]
        offs = [e["start"] - e["spoken_at"] for e in caps if e["spoken_at"] is not None]
        up = sum((1 for e in caps if e["text"].upper() == e["text"] and re.search("[A-Z]", e["text"])))
        met = {
            "method": "band diff at every frame + OCR per change",
            "count": len(caps),
            "per_min": round(len(caps) / (ses.length / 60), 1),
            "on_screen_pct": round(sum(holds) / ses.length * 100, 1),
            "words_per_caption_median": float(np.median(wpc)) if wpc else None,
            "words_per_caption_max": int(max(wpc)) if wpc else None,
            "single_word_pct": round(sum((1 for x in wpc if x == 1)) / len(wpc) * 100, 1) if wpc else None,
            "hold_median_s": round(float(np.median(holds)), 2),
            "hold_p10_s": percentile(holds, 10),
            "hold_p90_s": percentile(holds, 90),
            "gap_median_s": round(float(np.median(gaps)), 2) if gaps else 0,
            "y_centre_pct": round(
                float(np.median([(e["box"]["y0"] + e["box"]["y1"]) / 2 for e in caps])) * 100, 1
            ),
            "text_height_pct_of_frame": round(float(np.median([e["box"]["h"] for e in caps])) * 100, 2),
            "approx_cap_height_px_at_1080w": round(
                float(np.median([e["box"]["h"] for e in caps])) * 1080 * Hf / Wf * 0.72
            ),
            "width_pct_median": round(
                float(np.median([e["box"]["x1"] - e["box"]["x0"] for e in caps])) * 100, 1
            ),
            "centre_x_pct": round(
                float(np.median([(e["box"]["x0"] + e["box"]["x1"]) / 2 for e in caps])) * 100, 1
            ),
            "lines_median": float(np.median([e["box"]["lines"] for e in caps])),
            "all_caps_pct": round(up / len(caps) * 100, 1),
            "builds_word_by_word_pct": round(
                sum((1 for e in caps if e.get("builds_on_previous"))) / len(caps) * 100, 1
            ),
            "matched_to_speech_pct": round(len(offs) / len(caps) * 100, 1),
        }
        if len(offs) >= 3:
            met["vs_speech_median_s"] = round(float(np.median(offs)), 3)
            met["appears_before_word_pct"] = round(sum((1 for o in offs if o < -0.02)) / len(offs) * 100, 1)
        met["static_text_in_band"] = [e["text"] for e in events if e["end"] - e["start"] > 6][:5]
        try:
            lh = measure_letters(crops)
            if lh:
                met["letter_height_px_at_1080w"] = lh
                if met["all_caps_pct"] >= 80:
                    met["approx_cap_height_px_at_1080w"] = lh
        except Exception as e:
            ses.notes.append(f"caption letter height: {e!r}")
        try:
            met["colours"] = letter_colours(None, None, crops)
        except Exception as e:
            ses.notes.append(f"caption colours: {e!r}")
    write_json(ses.cache / "captions.json", {"events": events, "metrics": met})
    return (events, met, crops)
