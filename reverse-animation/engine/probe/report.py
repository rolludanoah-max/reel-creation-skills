"""Put the measurements together and write them out."""

import numpy as np
import re
from bisect import bisect_left
from collections import Counter
from pathlib import Path
from .lettering import group_text, letter_colours, plain, read_text, track_captions
from .motion import track_camera
from .picture import find_faces, framing_name, read_colour, save_stills
from .session import ses, stage
from .sheets import draw_boards, draw_rhythm, draw_text_crops
from .sound import read_loudness, read_sound, split_stems
from .speech import speech_stats, voice_tone, write_down_speech
from .toolbox import clock, percentile, read_audio, read_json, say, write_json


def save_transcript(tx, events):
    """Write the transcript with shot marks, and the on-screen text."""
    lines = []
    if tx:
        marks = [(s["start"], s["n"]) for s in ses.shots[1:]]
        mi = 0
        for seg in tx["segments"]:
            out = f"[{clock(seg['start'])}] "
            for w in seg["words"]:
                while mi < len(marks) and marks[mi][0] <= w["s"]:
                    out += f"[#{marks[mi][1]}] "
                    mi += 1
                out += w["w"] + " "
            lines.append(out.rstrip())
    (ses.work / "transcript.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    small = sum((1 for e in events if e["kind"] == "ui/small"))
    ev = [
        f"[{clock(e['start'])}-{clock(e['end'])}] {e['kind']:<8} y{(e['box']['y0'] + e['box']['y1']) / 2 * 100:3.0f}% h{e['box']['h'] * 100:4.1f}%"
        + (f" {e['words']}w" if e.get("words") else "")
        + f"  {e['text']}"
        for e in events
        if e["kind"] != "ui/small"
    ]
    head = [
        f"# On-screen text. kind, vertical centre (% from top), text height (% of frame). {small} small UI/screen-text pieces left out (in numbers.json)."
    ]
    (ses.work / "screen_text.txt").write_text("\n".join(head + ev) + "\n", encoding="utf-8")


def save_report(M):
    """Write report.md."""
    f, s, sp = (M["format"], M["shots"], M["speech"])
    src = M["source"]
    L = [f"# Report: {src.get('title') or src.get('id') or ses.work.name}", ""]
    L.append(
        f"{src.get('platform', '')} · {src.get('channel') or src.get('uploader') or ''} · views {src.get('view_count')} · likes {src.get('like_count')} · comments {src.get('comment_count')}"
    )
    L += ["", "## Numbers", "", "| What | Value |", "|---|---|"]
    row = lambda k, v: L.append(f"| {k} | {v} |")
    row(
        "Format",
        f"{f['width']}x{f['height']} ({f['aspect']}), {f['fps']} fps (real ~{f['real_fps']}), {f['duration']:.1f}s",
    )
    row("Shots / cuts", f"{s['count']} shots, {s['cuts']} cuts, **{s['cuts_per_min']} cuts/min**")
    row(
        "Shot length",
        f"mean **{s['mean']}s**, median {s['median']}s, p10 {s['p10']}s, p90 {s['p90']}s, range {s['min']}-{s['max']}s",
    )
    row("Short / long shots", f"{s['under_1s_pct']}% under 1s, {s['over_4s_pct']}% over 4s")
    row(
        "Shot length by quarter",
        ", ".join((f"Q{i + 1} {q['mean_len']}s ({q['shots']})" for i, q in enumerate(s["by_quarter"]))),
    )
    row("Opening", f"first cut at {s['first_cut_at']}s, {s['cuts_in_first_5s']} cuts in the first 5s")
    row(
        "Cut types",
        ", ".join((f"{k} {v}" for k, v in s["cut_types"].items()))
        + (f", {s['flashes']} flash frames" if s["flashes"] else ""),
    )
    if s["punch_zooms"]:
        row("Punch-in scales", ", ".join((f"x{z:.2f}" for z in s["punch_zooms"][:12])))
    if "cuts_at_word_start_pct" in s:
        row(
            "Cuts vs speech",
            f"{s['cuts_at_word_start_pct']}% on a word start (±0.12s), {s['cuts_mid_word_pct']}% mid-word, {s['cuts_in_pause_pct']}% in a pause or with no speech",
        )
    rc = s["region_changes"]
    if rc["top_only"] + rc["bottom_only"] > 2:
        row(
            "Split-layout changes",
            f"top half alone {rc['top_only']}x, bottom half alone {rc['bottom_only']}x",
        )
    if M["camera"]:
        c = M["camera"]
        row("Camera (share of time)", ", ".join((f"{k} {v}%" for k, v in c["time_share_pct"].items())))
        row(
            "Zooms",
            f"push rate median {c['push_rate_median_pct_s']}%/s, {c['snap_zooms']} snap zooms inside shots",
        )
    if M["faces"]:
        fa = M["faces"]
        row(
            "Face",
            f"on screen {fa['on_screen_pct']}%, typical {fa.get('size_median')}, centre x {fa.get('centre_x_median')}, eyeline y {fa.get('eyeline_y_median')} (0 top, 1 bottom)",
        )
    if M["colour"]:
        co = M["colour"]
        row("Palette", " ".join((f"`{p['hex']}` {p['share'] * 100:.0f}%" for p in co["palette"][:6])))
        row(
            "Look",
            f"brightness {co['luma_mean']}, black {co['black_level']}, white {co['white_level']}, saturation {co['saturation']}, warmth {co['warmth']:+}, dark frames {co['dark_frames_pct']}%, light frames {co['light_frames_pct']}%",
        )
    if M["text"]:
        t = M["text"]
        row(
            "On-screen text",
            f"{t['frames_with_text_pct']}% of frames, {t['events']} pieces ({', '.join((f'{k} {v}' for k, v in t['kinds'].items()))})",
        )
        cp = t.get("captions")
        if cp:
            bits = []
            if cp.get("count"):
                bits.append(
                    f"{cp['count']} captions ({cp['per_min']}/min), on screen {cp['on_screen_pct']}% of the time"
                )
            if cp.get("words_per_caption_median") is not None:
                bits.append(
                    f"**{cp['words_per_caption_median']:g} words each** (max {cp['words_per_caption_max']}"
                    + (
                        f", single word {cp['single_word_pct']}%"
                        if cp.get("single_word_pct") is not None
                        else ""
                    )
                    + ")"
                )
            bits.append(
                f"held **{cp['hold_median_s']}s**"
                + (
                    f" (p10 {cp['hold_p10_s']}s, p90 {cp['hold_p90_s']}s)"
                    if cp.get("hold_p10_s") is not None
                    else ""
                )
            )
            bits.append(
                f"{cp['lines_median']:g} line(s), centre y {cp['y_centre_pct']}%, text height {cp['text_height_pct_of_frame']}% of frame (~{cp['approx_cap_height_px_at_1080w']} px caps at 1080 wide)"
            )
            bits.append(f"all caps {cp['all_caps_pct']}%")
            if "vs_speech_median_s" in cp:
                bits.append(
                    f"vs the voice {cp['vs_speech_median_s']:+}s"
                    + (
                        f", {cp['appears_before_word_pct']}% appear before the word"
                        if "appears_before_word_pct" in cp
                        else ""
                    )
                )
            row("Captions", "; ".join(bits))
            if cp.get("colours"):
                row(
                    "Caption colours",
                    " ".join((f"`{c['hex']}` {c['share'] * 100:.0f}%" for c in cp["colours"])),
                )
    if sp.get("words"):
        row(
            "Speech",
            f"{sp['words']} words, **{sp['wpm_while_talking']} wpm while talking** ({sp['wpm_overall']} overall), talking {sp['talk_coverage_pct']}% of the time, first word at {sp['first_word_at']}s, {sp['words_first_3s']} words in 3s",
        )
        row("Pace by tenth (wpm)", " ".join((f"{int(x)}" for x in sp["wpm_by_tenth"])))
        row(
            "Pauses",
            f"{sp['pauses_per_min']}/min over 0.25s, median {sp['pause_median']}s, {sp['pauses_over_07']} over 0.7s, longest {sp['longest_pause']}s",
        )
        row(
            "Sentences",
            f"{sp['sentences']} sentences, {sp['words_per_sentence']} words each, {sp['questions']} questions",
        )
        row(
            "Address",
            f"you {sp['you_per_100']} / I {sp['i_per_100']} / we {sp['we_per_100']} per 100 words, {sp['numbers']} numbers",
        )
    if M["loudness"]:
        lo = M["loudness"]
        row("Loudness", f"{lo['lufs']} LUFS integrated, LRA {lo['lra']} LU, true peak {lo['true_peak']} dBFS")
    a = M["audio"] or {}
    if a.get("bed"):
        b = a["bed"]
        bits = [b["verdict"]]
        if "under_voice_db" in b:
            bits.append(f"{b['under_voice_db']} dB vs voice")
        if "ducking_db" in b:
            bits.append(f"{b['ducking_db']:+} dB in pauses")
        if "coverage_pct" in b:
            bits.append(f"present {b['coverage_pct']}% of the time")
        row("Under the voice", ", ".join(bits))
    if a.get("tempo"):
        tp = a["tempo"]
        row(
            "Tempo",
            f"~{tp['bpm']} BPM (confidence {tp['confidence']})"
            + (
                f", cuts on beat {tp['cuts_on_beat_pct']}% vs chance {tp['chance_pct']}%"
                if "cuts_on_beat_pct" in tp
                else ""
            ),
        )
    if M["sfx"]:
        x = M["sfx"]
        row(
            "Effect candidates",
            f"{x['count']} ({x['per_min']}/min, before ear.py sorts music notes and room sounds out), {x['near_cut_pct']}% just after a cut, {x['near_text_pct']}% with text, kinds {x['kinds']}, by quarter {x['by_quarter']}, median {x['median_vs_voice_db']} dB vs voice",
        )
    if M["voice"]:
        v = M["voice"]
        row(
            "Voice tone",
            f"low {v['low_63_200_vs_1k_db']:+} dB, presence {v['presence_2_5k_vs_1k_db']:+} dB, air {v['air_5_8k_vs_1k_db']:+} dB re 1 kHz, crest {v['crest_db']} dB",
        )
    if M["retention"]:
        r = M["retention"]
        row("Most replayed", ", ".join((f"{clock(p['t'])} ({p['value']})" for p in r["peaks"])))
    L += [
        "",
        "## Shots, one by one",
        "",
        "| # | In | Length | Cut | Camera | Face | Text | Words |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for sh in ses.shots[:400]:
        z = f" x{sh['zoom_in']:.2f}" if sh.get("zoom_in") and sh["cut_in"] == "punch" else ""
        face = f"{sh.get('face_size') or '-'} {sh.get('face_pct', '')}%" if sh.get("face_pct") else "-"
        L.append(
            f"| {sh['n']} | {clock(sh['start'])} | {sh['dur']:.2f}s | {sh['cut_in']}{z} | {sh.get('camera') or '-'} | {face} | {','.join(sh.get('text') or []) or '-'} | {sh.get('words', '-')} |"
        )
    if M["sfx"] and M["sfx"]["events"]:
        L += [
            "",
            "## Possible sound effects",
            "",
            "| t | kind | dur | vs voice | after cut | after text | on beat |",
            "|---|---|---|---|---|---|---|",
        ]
        for e in M["sfx"]["events"][:150]:
            L.append(
                f"| {clock(e['t'])} | {e['kind']} | {e['dur']}s | {e['vs_voice_db']} dB | {e['after_cut']} | {e['after_text']} | {('yes' if e['on_beat'] else '')} |"
            )
    L += ["", "## Files", ""]
    for k, v in M["files"].items():
        if isinstance(v, list):
            for x in v:
                L.append(f"- {k}: `{Path(x).relative_to(ses.work)}`")
        elif v:
            L.append(f"- {k}: `{Path(v).relative_to(ses.work)}`")
    if M["errors"]:
        L += ["", "## Warnings", ""] + [f"- {e}" for e in M["errors"]]
    L += [
        "",
        "Written by engine/gauge.py. Hard cuts and fast transitions are detected; look at the boards for dissolves and slow wipes. Treat face sizes, screen text and sound effects as leads to check.",
    ]
    (ses.work / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def measure_all():
    """Run every measurement and write numbers.json, report.md and the boards."""
    stage(
        f"{ses.media['width']}x{ses.media['height']} {ses.media['fps']}fps {ses.length:.1f}s, {ses.count} frames read"
    )
    cam = track_camera()
    frames = save_stills()
    colr = facesd = oc = None
    try:
        colr = read_colour(frames)
    except Exception as e:
        ses.notes.append(f"colour: {e!r}")
    try:
        facesd = find_faces(frames)
    except Exception as e:
        ses.notes.append(f"faces: {e!r}")
    try:
        oc = read_text(frames)
    except Exception as e:
        ses.notes.append(f"ocr: {e!r}")
    events, band = group_text(oc)
    loud = tx = None
    sp, sp_words = ({"words": 0}, [])
    st = curves = None
    audio = {}
    voice = None
    if ses.media["audio"]:
        loud = read_loudness()
        try:
            tx = write_down_speech(read_audio(ses.video, 16000))
            sp, sp_words = speech_stats(tx)
        except Exception as e:
            ses.notes.append(f"transcribe: {e!r}")
    capm = None
    if band is not None:
        try:
            cev, capm, _ = track_captions(band, sp_words)
            if cev:
                events = sorted([e for e in events if e["kind"] != "caption"] + cev, key=lambda e: e["start"])
        except Exception as e:
            ses.notes.append(f"captions: {e!r}")
    tcols = letter_colours(events, frames) if events and capm is None else None
    if ses.media["audio"]:
        try:
            st = split_stems()
        except Exception as e:
            ses.notes.append(f"stems: {e!r}")
        try:
            audio, curves = read_sound(sp_words, st, [e for e in events if e["kind"] in ("title", "text")])
        except Exception as e:
            ses.notes.append(f"music/sfx: {e!r}")
        try:
            voice = voice_tone(sp_words, st)
        except Exception as e:
            ses.notes.append(f"voice: {e!r}")
    cm = {x["n"]: x for x in (cam or {}).get("shots", [])}
    for s in ses.shots:
        s["camera"] = cm.get(s["n"], {}).get("move")
        if facesd:
            fs_ = [f for f in facesd["frames"] if s["start"] <= f["t"] < s["end"]]
            withf = [f for f in fs_ if f["n"]]
            s["face_pct"] = round(len(withf) / len(fs_) * 100) if fs_ else None
            if withf:
                hs = float(np.median([f["h_short"] for f in withf]))
                s["face_size"] = framing_name(hs)
                s["face_cx"] = round(float(np.median([f["cx"] for f in withf])), 2)
        if colr:
            cf = [f for f in colr["frames"] if s["start"] <= f["t"] < s["end"]]
            if cf:
                s["ground"] = Counter((f["ground"] for f in cf)).most_common(1)[0][0]
        if events:
            s["text"] = sorted({e["kind"] for e in events if e["start"] < s["end"] and e["end"] > s["start"]})
        if sp_words:
            s["words"] = sum((1 for w in sp_words if s["start"] <= w["s"] < s["end"]))
    durs = np.array([s["dur"] for s in ses.shots])
    q4 = []
    for k in range(4):
        a, b = (ses.length * k / 4, ses.length * (k + 1) / 4)
        sh = [s for s in ses.shots if a <= s["start"] < b]
        q4.append(
            {"shots": len(sh), "mean_len": round(float(np.mean([s["dur"] for s in sh])), 2) if sh else None}
        )
    types = Counter((c["type"] for c in ses.cut_data["cuts"]))
    shots_m = {
        "count": len(ses.shots),
        "cuts": len(ses.cut_times),
        "cuts_per_min": round(len(ses.cut_times) / (ses.length / 60), 1),
        "mean": round(float(durs.mean()), 2),
        "median": round(float(np.median(durs)), 2),
        "p10": percentile(durs, 10),
        "p90": percentile(durs, 90),
        "min": round(float(durs.min()), 2),
        "max": round(float(durs.max()), 2),
        "under_1s_pct": round(float((durs < 1).mean() * 100), 1),
        "over_4s_pct": round(float((durs > 4).mean() * 100), 1),
        "by_quarter": q4,
        "first_cut_at": ses.cut_times[0] if ses.cut_times else None,
        "cuts_in_first_5s": sum((1 for c in ses.cut_times if c < 5)),
        "cut_types": dict(types),
        "flashes": sum((1 for c in ses.cut_data["cuts"] if c["flash"])),
        "punch_zooms": [c["zoom"] for c in ses.cut_data["cuts"] if c["type"] == "punch"],
        "region_changes": ses.cut_data["region"],
        "histogram": {
            k: int(v)
            for k, v in zip(
                ["<0.5", "0.5-1", "1-2", "2-3", "3-5", "5-10", "10+"],
                np.histogram(durs, bins=[0, 0.5, 1, 2, 3, 5, 10, 1000000000.0])[0],
            )
        },
    }
    if ses.cut_times and sp_words:
        starts = [w["s"] for w in sp_words]
        on_word = mid = 0
        for c in ses.cut_times:
            j = bisect_left(starts, c)
            near = min([abs(c - s_) for s_ in starts[max(0, j - 1) : j + 1]] or [9])
            if near <= 0.12:
                on_word += 1
            elif 0 < j <= len(sp_words) and sp_words[j - 1]["e"] > c + 0.05:
                mid += 1
        shots_m["cuts_at_word_start_pct"] = round(on_word / len(ses.cut_times) * 100, 1)
        shots_m["cuts_mid_word_pct"] = round(mid / len(ses.cut_times) * 100, 1)
        shots_m["cuts_in_pause_pct"] = round(
            (len(ses.cut_times) - on_word - mid) / len(ses.cut_times) * 100, 1
        )
    camm = None
    if cam:
        mv = Counter()
        for s in ses.shots:
            if s.get("camera"):
                mv[s["camera"]] += s["dur"]
        pushes = [x["zoom_pct_s"] for x in cam["shots"] if x.get("move") == "push in"]
        camm = {
            "time_share_pct": {k: round(v / ses.length * 100, 1) for k, v in mv.most_common()},
            "push_rate_median_pct_s": round(float(np.median(pushes)), 2) if pushes else None,
            "snap_zooms": sum((len(x.get("snaps", [])) for x in cam["shots"])),
            "element_motion_median": round(
                float(np.median([x["element_motion"] for x in cam["shots"] if "element_motion" in x] or [0])),
                4,
            ),
        }
    facem = None
    if facesd:
        fr = facesd["frames"]
        withf = [f for f in fr if f["n"]]
        facem = {"on_screen_pct": round(len(withf) / max(1, len(fr)) * 100, 1)}
        if withf:
            hs = [f["h_short"] for f in withf]
            facem.update(
                {
                    "size_median": framing_name(float(np.median(hs))),
                    "face_height_of_short_side": round(float(np.median(hs)), 3),
                    "sizes": dict(Counter((framing_name(h) for h in hs))),
                    "centre_x_median": round(float(np.median([f["cx"] for f in withf])), 3),
                    "eyeline_y_median": round(float(np.median([f["eye_y"] for f in withf])), 3),
                    "two_plus_faces_pct": round(sum((1 for f in withf if f["n"] >= 2)) / len(fr) * 100, 1),
                    "position": dict(
                        Counter(
                            (
                                "left" if f["cx"] < 0.4 else "right" if f["cx"] > 0.6 else "centre"
                                for f in withf
                            )
                        )
                    ),
                }
            )
    textm = None
    if oc:
        fr = oc["frames"]
        textm = {
            "frames_with_text_pct": round(sum((1 for f in fr if f["boxes"])) / max(1, len(fr)) * 100, 1),
            "events": len(events),
            "kinds": dict(Counter((e["kind"] for e in events))),
        }
        caps = [e for e in events if e["kind"] == "caption"]
        if capm:
            textm["captions"] = capm
        elif caps:
            wpc = [len(e["text"].split()) for e in caps]
            durc = [e["end"] - e["start"] for e in caps]
            hh = [e["box"]["h"] for e in caps]
            up = sum((1 for e in caps if e["text"].upper() == e["text"] and re.search("[A-Z]", e["text"])))
            cap_frames = sum(
                (
                    1
                    for f in fr
                    if any((band and band[0] <= (b["y0"] + b["y1"]) / 2 <= band[1] for b in f["boxes"]))
                )
            )
            textm["captions"] = {
                "band_y_pct": [round(band[0] * 100), round(band[1] * 100)] if band else None,
                "y_centre_pct": round(
                    float(np.median([(e["box"]["y0"] + e["box"]["y1"]) / 2 for e in caps])) * 100, 1
                ),
                "on_screen_pct": round(cap_frames / max(1, len(fr)) * 100, 1),
                "words_per_caption_median": float(np.median(wpc)),
                "words_per_caption_max": int(max(wpc)),
                "single_word_pct": round(sum((1 for w in wpc if w == 1)) / len(wpc) * 100, 1),
                "hold_median_s": round(float(np.median(durc)), 2),
                "sample_step_s": round(1 / ses.still_rate, 2),
                "text_height_pct_of_frame": round(float(np.median(hh)) * 100, 2),
                "approx_cap_height_px_at_1080w": round(
                    float(np.median(hh)) * 1080 * ses.media["height"] / ses.media["width"] * 0.72
                ),
                "lines_median": float(np.median([e["box"]["lines"] for e in caps])),
                "all_caps_pct": round(up / len(caps) * 100, 1),
                "colours": tcols,
                "width_pct_median": round(
                    float(np.median([e["box"]["x1"] - e["box"]["x0"] for e in caps])) * 100, 1
                ),
            }
            if sp_words:
                offs = []
                for e in caps:
                    first = plain(e["text"]).split()[:1]
                    if not first:
                        continue
                    for w in sp_words:
                        if abs(w["s"] - e["start"]) <= 1.5 and plain(w["w"]) == first[0]:
                            offs.append(e["start"] - w["s"])
                            break
                if len(offs) >= 3:
                    textm["captions"]["vs_speech_median_s"] = round(float(np.median(offs)), 2)
                    textm["captions"][
                        "vs_speech_note"
                    ] = "negative = caption appears before the word is spoken (sampling step limits precision)"
    heat = ses.meta.get("heatmap")
    ret = None
    if heat:
        vals = [hh["value"] for hh in heat]
        top = sorted(heat, key=lambda hh: -hh["value"])
        ret = {
            "peaks": [
                {"t": round((hh["start_time"] + hh["end_time"]) / 2, 1), "value": round(hh["value"], 2)}
                for hh in top[:5]
            ],
            "dip": {"t": round(min(heat, key=lambda hh: hh["value"])["start_time"], 1)},
            "mean": round(float(np.mean(vals)), 3),
        }
    stage("boards and charts")
    files = {}
    try:
        files.update(draw_boards(cam, facesd, colr))
    except Exception as e:
        ses.notes.append(f"boards: {e!r}")
    try:
        files["text_crops"] = draw_text_crops(events)
    except Exception as e:
        ses.notes.append(f"text crops: {e!r}")
    try:
        files["pacing_map"] = draw_rhythm(cam, facesd, colr, events, sp_words, curves, audio.get("sfx"), heat)
    except Exception as e:
        ses.notes.append(f"pacing map: {e!r}")
    fmt = dict(ses.media)
    fmt["real_fps"] = ses.true_fps
    M = {
        "source": {
            k: ses.meta.get(k)
            for k in (
                "source",
                "platform",
                "id",
                "title",
                "channel",
                "uploader",
                "upload_date",
                "view_count",
                "like_count",
                "comment_count",
                "channel_follower_count",
                "channel_followers",
                "chapters",
                "via",
            )
            if ses.meta.get(k) is not None
        },
        "format": fmt,
        "shots": shots_m,
        "shot_list": ses.shots,
        "cuts": ses.cut_data["cuts"],
        "camera": camm,
        "faces": facem,
        "colour": {k: v for k, v in (colr or {}).items() if k != "frames"} or None,
        "text": textm,
        "speech": sp,
        "loudness": loud,
        "audio": {k: v for k, v in audio.items() if k != "sfx"},
        "sfx": {k: v for k, v in (audio.get("sfx") or {}).items()} or None,
        "voice": voice,
        "retention": ret,
        "text_events": events,
        "files": files,
        "errors": ses.notes,
        "settings": {
            "frames_fps": ses.still_rate,
            "analysis": f"{ses.tiny_w}px every frame; {ses.still_w}x{ses.still_h} frames",
            "whisper": ses.opts.model,
            "stems": bool(st),
        },
    }
    Lj = read_json(ses.work / "ear.json")
    if Lj:
        M["listen"] = {k: v for k, v in Lj.items() if k != "timeline"}
    write_json(ses.work / "numbers.json", M)
    save_report(M)
    if Lj:
        from ear import save_hearing as listen_summary

        listen_summary(ses.work, Lj)
    save_transcript(tx, events)
    stage("done" + (f" with {len(ses.notes)} warnings" if ses.notes else ""))
    for e in ses.notes:
        say("  !", e)
