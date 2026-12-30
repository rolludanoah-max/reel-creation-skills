"""Stills, colour and faces."""

import cv2
import math
import numpy as np
import urllib.request
from collections import Counter
from .session import FACE_MODEL, FACE_MODEL_URL, recall, ses, stage
from .toolbox import shell, to_even, to_hex, write_json


def save_stills():
    """Write low-rate stills and the first five seconds at 10 fps."""
    have = sorted(ses.stills_dir.glob("*.jpg"))
    expect = int(ses.length * ses.still_rate)
    if have and abs(len(have) - expect) <= 2 and (not ses.opts.force):
        return have
    stage(f"frames at {ses.still_rate} fps, {ses.still_w}x{ses.still_h}")
    for p in have:
        p.unlink()
    shell(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            ses.video,
            "-vf",
            f"fps={ses.still_rate},scale={ses.still_w}:{ses.still_h}:flags=lanczos",
            "-q:v",
            "3",
            ses.stills_dir / "%05d.jpg",
        ]
    )
    hk = ses.work / "hook"
    hk.mkdir(exist_ok=True)
    for p in hk.glob("*.jpg"):
        p.unlink()
    shell(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            ses.video,
            "-t",
            f"{min(5.0, ses.length):.2f}",
            "-vf",
            f"fps=10,scale={to_even(ses.still_w * 0.6)}:{to_even(ses.still_h * 0.6)}",
            "-q:v",
            "3",
            hk / "%03d.jpg",
        ]
    )
    return sorted(ses.stills_dir.glob("*.jpg"))


def still_time(i):
    """Time of still number i."""
    return i / ses.still_rate


def read_colour(frames):
    """Palette (k-means in Lab), brightness, black and white points, saturation and warmth."""
    c = recall("colour.json")
    if c is not None:
        return c
    stage("colour and palette")
    rng = np.random.default_rng(7)
    per, samples, owners = ([], [], [])
    for i, p in enumerate(frames):
        im = cv2.imread(str(p))
        if im is None:
            continue
        sm = cv2.resize(im, (64, max(2, int(64 * im.shape[0] / im.shape[1]))), interpolation=cv2.INTER_AREA)
        rgb = sm[..., ::-1].astype(np.float32)
        y = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
        hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
        border = np.concatenate(
            [
                rgb[:3].reshape(-1, 3),
                rgb[-3:].reshape(-1, 3),
                rgb[:, :3].reshape(-1, 3),
                rgb[:, -3:].reshape(-1, 3),
            ]
        )
        per.append(
            {
                "t": round(still_time(i), 2),
                "mean": to_hex(rgb.reshape(-1, 3).mean(0)),
                "ground": to_hex(np.median(border, 0)),
                "luma": round(float(y.mean() / 255), 3),
                "black": round(float(np.percentile(y, 3) / 255), 3),
                "white": round(float(np.percentile(y, 97) / 255), 3),
                "sat": round(float(hsv[..., 1].mean() / 255), 3),
                "warmth": round(float((rgb[..., 0] - rgb[..., 2]).mean() / 255), 3),
            }
        )
        flat = sm.reshape(-1, 3).astype(np.float32) / 255
        pick = rng.choice(len(flat), size=min(300, len(flat)), replace=False)
        samples.append(flat[pick])
        owners += [len(per) - 1] * len(pick)
    S = np.concatenate(samples)
    lab = cv2.cvtColor(S.reshape(-1, 1, 3), cv2.COLOR_BGR2Lab).reshape(-1, 3)
    K = 8
    _, labels, centers = cv2.kmeans(
        lab.astype(np.float32),
        K,
        None,
        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5),
        3,
        cv2.KMEANS_PP_CENTERS,
    )
    labels = labels.ravel()
    bgr = cv2.cvtColor(centers.reshape(-1, 1, 3).astype(np.float32), cv2.COLOR_Lab2BGR).reshape(-1, 3)
    shares = np.bincount(labels, minlength=K) / len(labels)
    pal = []
    for k in np.argsort(-shares):
        L, a, b = centers[k]
        chroma = float(math.hypot(a, b))
        pal.append(
            {
                "hex": to_hex(bgr[k][::-1] * 255),
                "share": round(float(shares[k]), 3),
                "lightness": round(float(L), 1),
                "chroma": round(chroma, 1),
                "role": (
                    "accent" if chroma > 35 and shares[k] < 0.15 else "neutral" if chroma < 12 else "colour"
                ),
            }
        )
    own = np.array(owners)
    for i in range(len(per)):
        lb = labels[own == i]
        if len(lb):
            per[i]["cluster"] = int(np.bincount(lb, minlength=K).argmax())
    lum = np.array([x["luma"] for x in per])
    c = {
        "palette": pal,
        "frames": per,
        "luma_mean": round(float(lum.mean()), 3),
        "luma_sd_between_frames": round(float(lum.std()), 3),
        "black_level": round(float(np.median([x["black"] for x in per])), 3),
        "white_level": round(float(np.median([x["white"] for x in per])), 3),
        "saturation": round(float(np.median([x["sat"] for x in per])), 3),
        "warmth": round(float(np.median([x["warmth"] for x in per])), 3),
        "dark_frames_pct": round(float((lum < 0.25).mean() * 100), 1),
        "light_frames_pct": round(float((lum > 0.65).mean() * 100), 1),
    }
    grounds = Counter((x["ground"] for x in per))
    c["common_grounds"] = [g for g, _ in grounds.most_common(6)]
    write_json(ses.cache / "colour.json", c)
    return c


def find_faces(frames):
    """Largest face per still: size, place and eye line."""
    c = recall("faces.json")
    if c is not None:
        return c
    stage("faces (YuNet)")
    if not FACE_MODEL.exists():
        try:
            FACE_MODEL.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(FACE_MODEL_URL, FACE_MODEL)
        except Exception as e:
            ses.notes.append(f"faces: no YuNet model ({e})")
            return None
    det = cv2.FaceDetectorYN.create(str(FACE_MODEL), "", (ses.still_w, ses.still_h), 0.7, 0.3, 5000)
    short = min(ses.still_w, ses.still_h)
    per = []
    for i, p in enumerate(frames):
        im = cv2.imread(str(p))
        if im is None:
            continue
        det.setInputSize((im.shape[1], im.shape[0]))
        _, f = det.detect(im)
        if f is None or not len(f):
            per.append({"t": round(still_time(i), 2), "n": 0})
            continue
        big = max(f, key=lambda r: r[2] * r[3])
        x, y, w, h = [float(v) for v in big[:4]]
        eye_y = float((big[5] + big[7]) / 2)
        per.append(
            {
                "t": round(still_time(i), 2),
                "n": int(len(f)),
                "cx": round((x + w / 2) / im.shape[1], 3),
                "cy": round((y + h / 2) / im.shape[0], 3),
                "eye_y": round(eye_y / im.shape[0], 3),
                "h_short": round(h / short, 3),
                "w": round(w / im.shape[1], 3),
            }
        )
    c = {"frames": per}
    write_json(ses.cache / "faces.json", c)
    return c


def framing_name(hs):
    """Shot size from face height."""
    if hs is None:
        return None
    return (
        "extreme close-up"
        if hs >= 0.6
        else (
            "close-up"
            if hs >= 0.38
            else "medium close-up" if hs >= 0.22 else "medium" if hs >= 0.12 else "wide"
        )
    )
