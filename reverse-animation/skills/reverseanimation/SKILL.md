---
name: reverseanimation
description: Learn an animation style from three video links and save it as a reusable style skill. Asks for three links (YouTube, Shorts, Instagram, TikTok, X, or local files), measures cuts, shots, camera, colour, captions, voice, music and effects, looks at the frames for character design, world and motion, and writes what it learned so new stories can be animated the same way. Use when the user types /reverseanimation, asks to learn or study an animation style, or wants to know how an animation is made. Making the film is /readyanimation.
---

# /reverseanimation: learn a style from three videos

Output: `ROOT/learned/<slug>/`, a style skill that `/readyanimation` builds from.

**Paths.** `ROOT` is the path in `root.txt` beside this file. If there is no `root.txt`, it is two folders above
this file. `PY` is `ROOT/.venv/Scripts/python.exe` (Windows) or `ROOT/.venv/bin/python`. Always call it with `-I`.

## 1. Ask for the links

If the message does not already hold three, ask for exactly this and stop until they arrive:

> Send me three links from the same channel or in the same style. Pick videos where the animation looks the way you
> want yours to look.

Three is the minimum that separates style from topic: what all three share is the style. Do not go ahead with
fewer. If the three clearly come from different styles, say so and ask which one to follow.

Then choose a short slug (`paper-racer`, `neon-diner`) that describes the look, not the channel's name.

## 2. Measure

First time on a computer: `$PY -I ROOT/engine/checkup.py`. It prints the fix for anything missing.

```bash
$PY -I ROOT/engine/study.py "<link 1>" "<link 2>" "<link 3>" --name <slug>
```

Run it in the background: a one-minute video takes a few minutes. It downloads, measures and listens to each video,
then writes `common.md` (three videos side by side) and `style.json`. Finished videos are skipped on a re-run.

If a site refuses without a signed-in session, ask the user for the file itself. Only with their clear yes, run
`grab.py` for that video with `--cookies-from-browser <name>` into `learned/<slug>/v<n>`, then `gauge.py` and `ear.py`
on that folder, `common_ground.py` across the three and `distil.py`.

## 3. Look

Numbers cannot see design. For every video open, in this order:

1. `boards/rhythm.png`: the whole video on one time axis
2. `boards/opening_5s.jpg`: the hook, frame by frame
3. all `boards/shotboard_*.jpg`: one frame per shot
4. `boards/lettering.jpg` and `boards/colours.jpg`
5. `report.md`, including its warnings, and `transcript.txt`

Then read the movement on 6 to 12 moments across the three videos: a character's walk, a gesture, a transition, a
caption arriving, a camera hit.

```bash
$PY -I ROOT/engine/filmstrip.py <video folder> 0:12.4 --dur 0.8 [--crop x,y,w,h]
```

`references/what-to-notice.md` lists the questions to answer. Skip none; write "not used" where that is the answer.

## 4. Write down what you learned

Fill `seen` in `learned/<slug>/style.json`. Keep every entry concrete enough to build from: "round heads, a third of
the body height, dot eyes, no nose, 4 px dark outline", not "cute characters".

Then write `learned/<slug>/SKILL.md` from `references/learned-skill.md`, and put the slug in
`ROOT/learned/current.txt`. That folder is now a skill of its own.

Mark each statement *measured*, *heard* or *seen* with a time. Where the three videos disagree (VARIES in
`common.md`), call it a free choice, not a rule.

## 5. Hand over

Tell the user, briefly: the style in two sentences, the five traits that carry it, and what the studio can and
cannot reproduce (it builds outlined 3D figures and sets in code; photoreal, hand-drawn or fluid simulation looks
only come close). Finish with:

> The style is saved. Tell me your story, then type /readyanimation and I will animate it.

## Ground rules

- Learn technique, never content. No footage, music, characters, logos or lines from the studied videos are reused.
- `learned/*/v1..v3` hold other people's videos: never publish them.
- When eyes and numbers disagree, make a filmstrip and say which one you trust.
- Everything here is local and free. Never sign in, read cookies or spend money without a clear yes.
