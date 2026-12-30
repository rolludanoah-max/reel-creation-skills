"""Frame differences, cuts, shots and camera moves."""

import cv2
import math
import numpy as np
from bisect import bisect_left
from bisect import bisect_right
from .session import recall, ses, stage
from .toolbox import stream_frames, write_json


def scan_every_frame():
    """Read the whole video at 160 px and store how much each frame differs from the last."""
    p1 = ses.cache / "pass1.npz"
    if p1.exists() and (ses.cache / "gray160.npy").exists() and (not ses.opts.force):
        z = np.load(p1)
        return (z["d"], z["hd"], z["luma"], int(z["n"]))
    stage("pass 1: every frame at 160 px (cuts, motion)")
    n_est = int(math.ceil(ses.length * ses.fps)) + 30
    mm = np.lib.format.open_memmap(
        ses.cache / "gray160.npy", mode="w+", dtype=np.uint8, shape=(n_est, ses.tiny_h, ses.tiny_w)
    )
    d, hd, luma = ([], [], [])
    prev = prevh = None
    n = 0
    for fr in stream_frames(
        ses.video,
        f"fps={ses.fps},scale={ses.tiny_w}:{ses.tiny_h}:flags=area",
        ses.tiny_w,
        ses.tiny_h,
        "rgb24",
    ):
        if n >= n_est:
            break
        g = (fr[..., 0] * 0.2126 + fr[..., 1] * 0.7152 + fr[..., 2] * 0.0722).astype(np.uint8)
        mm[n] = g
        q = (fr >> 5).astype(np.int32)
        h = np.bincount((q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]).ravel(), minlength=512).astype(
            np.float32
        )
        h /= h.sum()
        gi = g.astype(np.int16)
        if prev is None:
            d.append(0.0)
            hd.append(0.0)
        else:
            d.append(float(np.abs(gi - prev).mean() / 255))
            hd.append(float(0.5 * np.abs(h - prevh).sum()))
        luma.append(float(g.mean() / 255))
        prev, prevh = (gi, h)
        n += 1
    mm.flush()
    del mm
    d, hd, luma = (np.array(d), np.array(hd), np.array(luma))
    np.savez(p1, d=d, hd=hd, luma=luma, n=n)
    return (d, hd, luma, n)


def find_true_fps():
    """Frames per second that carry new content. Footage shot at 25 and exported at 60 repeats frames;
    only moving stretches are judged, so a still shot does not count as repetition."""
    if ses.count < 20:
        return ses.fps
    w = max(5, int(ses.fps / 2))
    act = np.convolve(ses.diff, np.ones(2 * w + 1) / (2 * w + 1), mode="same")
    moving = act > 0.004
    if moving.sum() < ses.fps:
        return ses.fps
    dup = (ses.diff < 0.002) & moving
    return round(ses.fps * (1 - dup.sum() / moving.sum()), 1)


def align(a, b, inits=(1.0,), iters=50):
    """Affine alignment of two frames: (correlation, scale, shift x, shift y, matrix). Scale above 1 means the second is tighter."""
    A = np.asarray(a, np.float32) / 255
    B = np.asarray(b, np.float32) / 255
    h, w = A.shape
    cx, cy = (w / 2, h / 2)
    best = None
    for s0 in inits:
        warp = np.array([[s0, 0, (1 - s0) * cx], [0, s0, (1 - s0) * cy]], np.float32)
        try:
            cc, warp = cv2.findTransformECC(
                A,
                B,
                warp,
                cv2.MOTION_AFFINE,
                (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, iters, 1e-05),
                None,
                5,
            )
        except cv2.error:
            continue
        if best is None or cc > best[0]:
            best = (cc, warp)
    if best is None:
        return None
    cc, warp = best
    s = math.sqrt(abs(np.linalg.det(warp[:, :2])))
    x2, y2 = warp @ np.array([cx, cy, 1.0])
    return (float(cc), float(s), float((x2 - cx) / w), float((y2 - cy) / h), warp)


def find_cuts():
    """Every cut with its kind: new, jump, punch or transition. When the file repeats frames, new frames are
    compared only with other new frames, otherwise plain movement would read as cuts."""
    c = recall("cuts.json")
    if c is not None:
        return c
    stage("cuts and transitions")
    s = ses.diff * 2.0 + ses.hist
    from numpy.lib.stride_tricks import sliding_window_view

    k = 3.5
    if ses.repeats:
        idx = np.where(ses.diff >= 0.002)[0]
        wd = max(5, int(round(ses.true_fps * 0.4)))
        bd = np.median(sliding_window_view(np.pad(s[idx], (wd, wd), mode="edge"), 2 * wd + 1), axis=1)
        base = np.interp(np.arange(ses.count), idx, bd)
        k = 2.5
    else:
        win = max(5, int(round(ses.fps * 0.4)))
        base = np.median(sliding_window_view(np.pad(s, (win, win), mode="edge"), 2 * win + 1), axis=1)
    cand = []
    for t in range(1, ses.count):
        if s[t] < 0.06:
            continue
        hard = s[t] >= 0.5 and ses.hist[t] >= 0.25
        rel = s[t] > k * base[t] + 0.03 and ses.diff[t] > 0.02
        if not (hard or rel):
            continue
        if s[t] < s[max(1, t - 2) : min(ses.count, t + 3)].max():
            continue
        cand.append(t)
    cuts = []
    for t in cand:
        lim = max(0.5 * s[t], 3 * base[t] + 0.02)
        a = t
        while a - 1 > 0 and s[a - 1] > lim:
            a -= 1
        b = t
        while b + 1 < ses.count and s[b + 1] > lim:
            b += 1
        if cuts and a <= cuts[-1]["f_end"] + 1:
            if s[t] > s[cuts[-1]["f"]]:
                cuts[-1]["f"] = t
            cuts[-1]["f_end"] = max(cuts[-1]["f_end"], b)
            continue
        cuts.append({"f": t, "f_start": a, "f_end": b})
    out = []
    for c_ in cuts:
        t, a, b = (c_["f"], c_["f_start"], c_["f_end"])
        span = b - a + 1
        before, after = (ses.tiny[max(0, a - 1)], ses.tiny[min(ses.count - 1, b + 1)])
        kind, zoom, cc = ("new", None, None)
        if span >= 3:
            kind = "transition"
        if ses.hist[t] < 0.6 or span >= 3:
            r = align(before, after, inits=(1.0, 1.12, 1.25, 1 / 1.12, 1 / 1.25), iters=60)
            if r is not None:
                cc = r[0]
                if cc >= 0.78:
                    zoom = r[1]
                    if span < 3:
                        kind = "punch" if abs(math.log(r[1])) >= math.log(1.06) else "jump"
        flash = (
            bool(ses.luma[a : b + 1].max() > 0.85 and ses.luma[max(0, a - 1)] < 0.7) if span <= 6 else False
        )
        out.append(
            {
                "t": round(t / ses.fps, 3),
                "frame": t,
                "frames": span,
                "type": kind,
                "zoom": round(zoom, 3) if zoom else None,
                "match": round(cc, 3) if cc is not None else None,
                "score": round(float(s[t]), 3),
                "flash": flash,
            }
        )
    reg = {"top_only": 0, "bottom_only": 0}
    cut_frames = {c_["frame"] for c_ in out}
    half = ses.tiny_h // 2
    prev = None
    for t in range(0, ses.count, 1):
        g = np.asarray(ses.tiny[t], np.int16)
        if prev is not None and t not in cut_frames:
            dt = np.abs(g[:half] - prev[:half]).mean() / 255
            db_ = np.abs(g[half:] - prev[half:]).mean() / 255
            if dt > 0.12 and db_ < 0.02:
                reg["top_only"] += 1
            elif db_ > 0.12 and dt < 0.02:
                reg["bottom_only"] += 1
        prev = g
    c = {"cuts": out, "region": reg}
    write_json(ses.cache / "cuts.json", c)
    return c


def build_shots():
    """Turn cut times into a numbered shot list."""
    starts = [0.0] + [c["t"] for c in ses.cut_data["cuts"]]
    types = ["start"] + [c["type"] for c in ses.cut_data["cuts"]]
    zooms = [None] + [c["zoom"] for c in ses.cut_data["cuts"]]
    sh = []
    for i, st in enumerate(starts):
        en = starts[i + 1] if i + 1 < len(starts) else ses.length
        if en - st <= 0:
            continue
        sh.append(
            {
                "n": len(sh) + 1,
                "start": round(st, 3),
                "end": round(en, 3),
                "dur": round(en - st, 3),
                "cut_in": types[i],
                "zoom_in": zooms[i],
            }
        )
    return sh


def shot_for_time(t):
    """The shot on screen at time t."""
    i = bisect_right([s["start"] for s in ses.shots], t) - 1
    return ses.shots[max(0, i)]


def track_camera():
    """Name the camera move of each shot from frame alignment. Shaky footage is called handheld and its zooms
    are not counted as edit zooms."""
    c = recall("camera.json")
    if c is not None:
        return c
    rate = 10 if ses.length <= 180 else 5
    k = max(1, int(round(ses.fps / rate)))
    stage(f"camera moves (ECC every {k} frames)")
    cf = sorted((c_["frame"] for c_ in ses.cut_data["cuts"]))
    spans = [(c_["frame"] - c_["frames"], c_["frame"] + c_["frames"]) for c_ in ses.cut_data["cuts"]]
    steps = []
    m = int(0.08 * ses.tiny_w)
    for i in range(k, ses.count, k):
        j = bisect_left(cf, i - k + 1)
        if j < len(cf) and cf[j] <= i:
            continue
        if any((a <= i <= b for a, b in spans)):
            continue
        if ses.diff[i - k + 1 : i + 1].max() < 0.002:
            steps.append([round(i / ses.fps, 3), 1.0, 0.0, 0.0, 0.0, 1.0])
            continue
        r = align(ses.tiny[i - k], ses.tiny[i], iters=40)
        if r is None:
            continue
        cc, s, tx, ty, warp = r
        al = cv2.warpAffine(
            np.asarray(ses.tiny[i], np.float32),
            warp,
            (ses.tiny_w, ses.tiny_h),
            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        )
        res = float(np.abs(al[m:-m, m:-m] - np.asarray(ses.tiny[i - k], np.float32)[m:-m, m:-m]).mean() / 255)
        steps.append(
            [round(i / ses.fps, 3), round(s, 5), round(tx, 5), round(ty, 5), round(res, 5), round(cc, 4)]
        )
    dt = k / ses.fps
    per = []
    for sh in ses.shots:
        st = [x for x in steps if sh["start"] < x[0] <= sh["end"]]
        if len(st) < 3 or sh["dur"] < 0.6:
            per.append({"n": sh["n"], "move": "too short"})
            continue
        good = [x for x in st if x[5] >= 0.7]
        if len(good) < 3:
            per.append({"n": sh["n"], "move": "untracked"})
            continue
        ls = np.array([math.log(x[1]) for x in good])
        tx = np.array([x[2] for x in good])
        ty = np.array([x[3] for x in good])
        res = np.array([x[4] for x in good])
        span = len(good) * dt
        zoom_rate = (math.exp(ls.sum() / span) - 1) * 100
        pan = float(np.hypot(tx.sum(), ty.sum()) / span) * 100
        jit = float(np.hypot(np.diff(tx).std(), np.diff(ty).std())) * 100 if len(tx) > 3 else 0.0
        snaps = [x[0] for x in good if abs(math.log(x[1])) >= math.log(1.04) and x[5] >= 0.85]
        if jit > 0.35:
            move = "handheld" + (" push/pull" if abs(zoom_rate) > 2 or snaps else "")
            snaps = []
        elif snaps:
            move = "snap zoom"
        elif zoom_rate > 0.6:
            move = "push in"
        elif zoom_rate < -0.6:
            move = "pull out"
        elif pan > 2.0:
            move = "pan/slide"
        elif jit > 0.35:
            move = "handheld"
        else:
            move = "locked"
        per.append(
            {
                "n": sh["n"],
                "move": move,
                "zoom_pct_s": round(zoom_rate, 2),
                "pan_pct_s": round(pan, 2),
                "jitter": round(jit, 3),
                "element_motion": round(float(res.mean()), 4),
                "snaps": snaps,
            }
        )
    c = {"rate": rate, "steps": steps, "shots": per}
    write_json(ses.cache / "camera.json", c)
    return c
