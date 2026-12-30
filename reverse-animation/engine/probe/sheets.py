"""Boards and charts to look at."""

import numpy as np
from PIL import Image
from PIL import ImageDraw
from .lettering import plain
from .motion import shot_for_time
from .picture import still_time
from .session import ses
from .toolbox import clock, get_font, shell, to_even

CUT_COLOURS = {
    "new": (235, 235, 235),
    "jump": (240, 180, 60),
    "punch": (80, 200, 230),
    "transition": (220, 90, 200),
    "start": (120, 120, 120),
}

PAPER = (20, 19, 18)

INK = (236, 232, 224)

MUTED = (150, 145, 138)


def contact_sheet(items, cols, path, cell_w, label_h=44, pad=8, title=None):
    """Lay images out with two caption lines each."""
    if not items:
        return None
    ims = []
    for im, a, b, col in items:
        if im.width != cell_w:
            im = im.resize((cell_w, max(1, int(im.height * cell_w / im.width))), Image.LANCZOS)
        ims.append((im, a, b, col))
    ch = max((i[0].height for i in ims))
    rows = (len(ims) + cols - 1) // cols
    th = 40 if title else 0
    W = cols * (cell_w + pad) + pad
    H = th + rows * (ch + label_h + pad) + pad
    sheet = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(sheet)
    f1, f2 = (get_font(17, True), get_font(14))
    if title:
        d.text((pad + 2, 10), title, fill=INK, font=get_font(20, True))
    for i, (im, a, b, col) in enumerate(ims):
        x = pad + i % cols * (cell_w + pad)
        y = th + pad + i // cols * (ch + label_h + pad)
        sheet.paste(im, (x, y))
        if col:
            d.rectangle([x, y, x + cell_w - 1, y + 5], fill=col)
        d.text((x + 2, y + ch + 4), a, fill=INK, font=f1)
        d.text((x + 2, y + ch + 24), b, fill=MUTED, font=f2)
    sheet.save(path, quality=85)
    return str(path)


def frames_by_number(idx, tail, out):
    """Exact frames by number in one ffmpeg pass."""
    idx = sorted(set((int(i) for i in idx)))
    out.mkdir(parents=True, exist_ok=True)
    for p in out.glob("*.jpg"):
        p.unlink()
    if not idx:
        return {}
    expr = "+".join((f"eq(n,{i})" for i in idx))
    flt = out / "_filter.txt"
    flt.write_text(f"fps={ses.fps},select='{expr}'" + (f",{tail}" if tail else ""), encoding="utf-8")
    r = shell(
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
    if len(files) != len(idx):
        ses.notes.append(f"grab: wanted {len(idx)} frames, got {len(files)} ({(r.stderr or '')[-200:]})")
    return dict(zip(idx, files))


def frames_at(times, short=360):
    """Exact frames at given times as images."""
    if not times:
        return []
    idx = sorted({min(ses.count - 1, max(0, int(round(t * ses.fps)))) for t in times})
    if ses.vertical:
        w, h = (short, to_even(short * ses.media["height"] / ses.media["width"]))
    else:
        w, h = (to_even(short * ses.media["width"] / ses.media["height"]), short)
    files = frames_by_number(idx, f"scale={w}:{h}:flags=lanczos", ses.cache / "grab")
    by = {i: Image.open(f).convert("RGB") for i, f in files.items()}
    res = []
    for t in times:
        i = min(ses.count - 1, max(0, int(round(t * ses.fps))))
        res.append(by.get(i) or (by[min(by, key=lambda k: abs(k - i))] if by else Image.new("RGB", (w, h))))
    return res


def draw_boards(cam, facesd, colr):
    """Shot boards, contact sheets, overview, opening and colour strip."""
    files = {}
    for old in list(ses.boards.glob("shotboard_*.jpg")) + list(ses.boards.glob("contact_*.jpg")):
        old.unlink()
    mids = [s["start"] + s["dur"] / 2 for s in ses.shots]
    ims = frames_at(mids, short=300 if ses.vertical else 220)
    cm = {x["n"]: x for x in (cam or {}).get("shots", [])}
    items = []
    for s, im in zip(ses.shots, ims):
        mv = cm.get(s["n"], {}).get("move", "")
        z = f" x{s['zoom_in']:.2f}" if s["cut_in"] == "punch" and s["zoom_in"] else ""
        items.append(
            (
                im,
                f"#{s['n']}  {clock(s['start'])}  {s['dur']:.2f}s",
                f"{s['cut_in']}{z} · {mv}",
                CUT_COLOURS.get(s["cut_in"]),
            )
        )
    per = 40 if ses.vertical else 36
    cols = 8 if ses.vertical else 6
    cw = 190 if ses.vertical else 300
    files["shot_boards"] = []
    for k in range(0, len(items), per):
        p = ses.boards / f"shotboard_{k // per + 1:02d}.jpg"
        contact_sheet(
            items[k : k + per],
            cols,
            p,
            cw,
            title=f"Shots {k + 1}-{min(len(items), k + per)} of {len(items)}   (bar: white new shot, amber jump cut, blue punch in/out, pink transition)",
        )
        files["shot_boards"].append(str(p))
    fr = sorted(ses.stills_dir.glob("*.jpg"))
    sel = list(range(len(fr))) if ses.length <= 180 else list(range(min(len(fr), int(90 * ses.still_rate))))
    files["contact_sheets"] = []
    per = 48 if ses.vertical else 36
    for k in range(0, len(sel), per):
        it = []
        for i in sel[k : k + per]:
            t = still_time(i)
            s = shot_for_time(t)
            newcut = any((t - 1 / ses.still_rate < c <= t for c in ses.cut_times))
            it.append(
                (
                    Image.open(fr[i]).convert("RGB"),
                    clock(t),
                    f"shot #{s['n']}",
                    (220, 60, 50) if newcut else None,
                )
            )
        p = ses.boards / f"contact_{k // per + 1:02d}.jpg"
        contact_sheet(
            it,
            8 if ses.vertical else 6,
            p,
            160 if ses.vertical else 260,
            label_h=38,
            title=f"Every {1 / ses.still_rate:.2f}s from {clock(still_time(sel[k]))} (red bar: a cut just before this frame)",
        )
        files["contact_sheets"].append(str(p))
    if ses.length > 180 and fr:
        picks = np.linspace(0, len(fr) - 1, 60).astype(int)
        it = [
            (
                Image.open(fr[i]).convert("RGB"),
                clock(still_time(i)),
                f"shot #{shot_for_time(still_time(i))['n']}",
                None,
            )
            for i in picks
        ]
        p = ses.boards / "overview.jpg"
        contact_sheet(it, 10, p, 200, label_h=38, title="The whole video, 60 evenly spaced frames")
        files["spine"] = str(p)
    hk = sorted((ses.work / "hook").glob("*.jpg"))
    if hk:
        it = [
            (
                Image.open(p).convert("RGB"),
                f"{i / 10:.1f}s",
                "",
                (220, 60, 50) if any((i / 10 - 0.1 < c <= i / 10 for c in ses.cut_times)) else None,
            )
            for i, p in enumerate(hk)
        ]
        p = ses.boards / "opening_5s.jpg"
        contact_sheet(it, 10, p, 150 if ses.vertical else 230, label_h=26, title="First 5 seconds at 10 fps")
        files["hook_sheet"] = str(p)
    if colr:
        W, Hh = (1400, 150)
        im = Image.new("RGB", (W, Hh + 40), PAPER)
        d = ImageDraw.Draw(im)
        x = 0
        for c_ in colr["palette"]:
            if x >= W:
                break
            w = max(60, int(c_["share"] * W))
            rgb = tuple((int(c_["hex"][i : i + 2], 16) for i in (1, 3, 5)))
            d.rectangle([x, 0, min(W, x + w), Hh], fill=rgb)
            d.text(
                (x + 6, Hh + 6), f"{c_['hex']} {c_['share'] * 100:.0f}%", fill=INK, font=get_font(14, True)
            )
            d.text((x + 6, Hh + 22), c_["role"], fill=MUTED, font=get_font(12))
            x += w
        p = ses.boards / "colours.jpg"
        im.save(p, quality=90)
        files["palette"] = str(p)
    return files


def draw_text_crops(events):
    """Largest pieces of text at full resolution."""
    if not events:
        return None
    pick = []
    for kind, k in (("title", 6), ("caption", 4), ("text", 4)):
        evs = sorted([e for e in events if e["kind"] == kind], key=lambda e: -e["box"]["h"])
        seen = set()
        for e in evs:
            key = plain(e["text"])[:20]
            if key in seen:
                continue
            seen.add(key)
            pick.append(e)
            if len([p for p in pick if p["kind"] == kind]) >= k:
                break
    if not pick:
        return None
    ims = frames_at([(e["start"] + e["end"]) / 2 for e in pick], short=1080)
    items = []
    for e, im in zip(pick, ims):
        b = e["box"]
        W, H = im.size
        mx, my = ((b["x1"] - b["x0"]) * 0.12 * W + 8, (b["y1"] - b["y0"]) * 0.5 * H + 8)
        crop = im.crop(
            (
                max(0, int(b["x0"] * W - mx)),
                max(0, int(b["y0"] * H - my)),
                min(W, int(b["x1"] * W + mx)),
                min(H, int(b["y1"] * H + my)),
            )
        )
        scale = min(560 / crop.width, 200 / crop.height)
        crop = crop.resize((max(1, int(crop.width * scale)), max(1, int(crop.height * scale))), Image.LANCZOS)
        canvas = Image.new("RGB", (560, 200), (40, 40, 40))
        canvas.paste(crop, ((560 - crop.width) // 2, (200 - crop.height) // 2))
        items.append(
            (
                canvas,
                f"{e['kind']} {clock(e['start'])}",
                f"h {b['h'] * 100:.1f}% of frame · y {(b['y0'] + b['y1']) / 2 * 100:.0f}%",
                None,
            )
        )
    p = ses.boards / "lettering.jpg"
    contact_sheet(items, 3, p, 560, title="On-screen text at full resolution (for naming the fonts)")
    return str(p)


def draw_rhythm(cam, facesd, colr, events, sp_words, curves, sfx, heat):
    """Shots, cuts, speech, camera, face, text, sound and colour on one time axis."""
    W = 1900
    L = 150
    plot = W - L - 20
    lanes = [
        ("Shots", 80),
        ("Cuts / 10 s", 50),
        ("Words / min", 50),
        ("Camera", 34),
        ("Face", 30),
        ("Text", 34),
        ("Voice / bed", 70),
        ("SFX", 22),
        ("Colour", 40),
        ("Brightness", 34),
    ]
    if heat:
        lanes.append(("Replays", 44))
    H = sum((h + 10 for _, h in lanes)) + 70
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    f = get_font(15, True)
    fs = get_font(12)
    X = lambda t: L + int(t / ses.length * plot)
    y = 40
    d.text(
        (L, 10),
        f"Rhythm map · {ses.length:.1f}s · {len(ses.shots)} shots · {len(ses.cut_times) / (ses.length / 60):.1f} cuts/min",
        fill=INK,
        font=get_font(18, True),
    )
    pos = {}
    for name, h in lanes:
        pos[name] = (y, h)
        d.text((10, y + h // 2 - 8), name, fill=MUTED, font=f)
        d.rectangle([L, y, L + plot, y + h], outline=(45, 43, 40))
        y += h + 10
    y0, h = pos["Shots"]
    for i, s in enumerate(ses.shots):
        bh = int(min(s["dur"], 6) / 6 * (h - 4))
        col = (90, 88, 84) if i % 2 else (120, 117, 112)
        d.rectangle([X(s["start"]), y0 + h - bh, max(X(s["start"]) + 1, X(s["end"]) - 1), y0 + h], fill=col)
        d.rectangle([X(s["start"]), y0, X(s["start"]) + 1, y0 + 8], fill=CUT_COLOURS.get(s["cut_in"]))
    d.text((L + plot - 130, y0 + 2), "bar height = shot length", fill=MUTED, font=fs)

    def line(name, xs, ys, lo, hi, col, width=2):
        y0, h = pos[name]
        pts = [
            (X(x), y0 + h - int((min(max(v, lo), hi) - lo) / (hi - lo + 1e-09) * (h - 4)) - 2)
            for x, v in zip(xs, ys)
        ]
        if len(pts) > 1:
            d.line(pts, fill=col, width=width)

    ts = np.linspace(0, ses.length, 200)
    rate = [sum((1 for c in ses.cut_times if t - 5 <= c < t + 5)) for t in ts]
    line("Cuts / 10 s", ts, rate, 0, max(rate + [4]), (240, 180, 60))
    d.text((L + 4, pos["Cuts / 10 s"][0] + 2), f"max {max(rate + [0])}", fill=MUTED, font=fs)
    if sp_words:
        wpm = [sum((1 for w in sp_words if t - 3 <= w["s"] < t + 3)) * 10 for t in ts]
        line("Words / min", ts, wpm, 0, max(wpm + [200]), (120, 210, 140))
        d.text((L + 4, pos["Words / min"][0] + 2), f"max {max(wpm)}", fill=MUTED, font=fs)
    if cam:
        y0, h = pos["Camera"]
        for s in cam["shots"]:
            sh = ses.shots[s["n"] - 1]
            col = {
                "push in": (80, 200, 230),
                "pull out": (60, 120, 200),
                "snap zoom": (230, 90, 90),
                "pan/slide": (200, 160, 80),
                "handheld": (170, 110, 210),
                "locked": (70, 68, 64),
            }.get(s["move"])
            if col:
                d.rectangle(
                    [X(sh["start"]), y0 + 6, max(X(sh["start"]) + 1, X(sh["end"]) - 1), y0 + h - 6], fill=col
                )
            for t in s.get("snaps", []):
                d.polygon([(X(t), y0 + 2), (X(t) - 4, y0 + 10), (X(t) + 4, y0 + 10)], fill=(255, 120, 120))
    if facesd:
        y0, h = pos["Face"]
        for fr in facesd["frames"]:
            if fr["n"]:
                v = min(1.0, fr["h_short"] / 0.6)
                c = tuple((int(60 + 180 * v) for _ in range(3)))
                d.rectangle([X(fr["t"]), y0 + 4, X(fr["t"] + 1 / ses.still_rate), y0 + h - 4], fill=c)
    if events:
        y0, h = pos["Text"]
        for e in events:
            col = {"caption": (240, 220, 120), "title": (230, 110, 90), "text": (150, 190, 230)}.get(
                e["kind"], (90, 90, 90)
            )
            off = {"caption": 0, "title": 1, "text": 2}.get(e["kind"], 2)
            yy = y0 + 3 + off * 10
            d.rectangle([X(e["start"]), yy, max(X(e["start"]) + 1, X(e["end"])), yy + 8], fill=col)
    if curves:
        hop = curves["hop"]
        n = len(curves["voice_db"])
        idx = np.linspace(0, n - 1, min(n, 900)).astype(int)
        xs = [i * hop for i in idx]
        line("Voice / bed", xs, [curves["bed_db"][i] for i in idx], -60, 0, (230, 120, 80), 1)
        line("Voice / bed", xs, [curves["voice_db"][i] for i in idx], -60, 0, (200, 200, 200), 1)
        d.text(
            (L + 4, pos["Voice / bed"][0] + 2), "white voice · orange music/bed (dBFS)", fill=MUTED, font=fs
        )
    if sfx:
        y0, h = pos["SFX"]
        for e in sfx["events"]:
            d.line([(X(e["t"]), y0 + 2), (X(e["t"]), y0 + h - 2)], fill=(255, 200, 90), width=2)
    if colr:
        y0, h = pos["Colour"]
        frs = colr["frames"]
        for fr in frs:
            rgb = tuple((int(fr["mean"][i : i + 2], 16) for i in (1, 3, 5)))
            d.rectangle([X(fr["t"]), y0 + 1, X(fr["t"] + 1 / ses.still_rate) + 1, y0 + h - 1], fill=rgb)
        line("Brightness", [x["t"] for x in frs], [x["luma"] for x in frs], 0, 1, (220, 220, 220), 1)
    if heat:
        xs = [(hh["start_time"] + hh["end_time"]) / 2 for hh in heat]
        line("Replays", xs, [hh["value"] for hh in heat], 0, 1, (240, 80, 120), 2)
    step_s = next((s for s in (1, 2, 5, 10, 15, 30, 60, 120, 300, 600) if ses.length / s <= 24))
    for t in np.arange(0, ses.length + 0.01, step_s):
        d.line([(X(t), 32), (X(t), y)], fill=(38, 36, 34))
        d.text((X(t) + 2, y + 2), clock(t), fill=MUTED, font=fs)
    p = ses.boards / "rhythm.png"
    im.save(p)
    return str(p)
