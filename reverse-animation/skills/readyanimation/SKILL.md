---
name: readyanimation
description: Turn the user's story into a finished animated video in a style learned with /reverseanimation. Writes the script, plans shots at the learned rhythm, builds characters, sets, camera and captions in code, makes the sound, renders an MP4 and checks it against the style's numbers. Use when the user types /readyanimation, or gives a story and wants it animated in a learned style.
---

# /readyanimation: animate a story in a learned style

**Paths.** `ROOT` is the path in `root.txt` beside this file, or two folders above it if there is none. `PY` is
`ROOT/.venv/Scripts/python.exe` (Windows) or `ROOT/.venv/bin/python`, always with `-I`.

## 1. Style and story

- **Style:** the one the user names, else the slug in `ROOT/learned/current.txt`. None learned yet? Say that
  `/reverseanimation` comes first, and stop. Read its `SKILL.md` and `style.json` whole, and look at two shotboards.
- **Story:** the one already in the conversation or after the command. None? Ask for it: "What is the story? One or
  two sentences are enough." Also ask once, together, for anything they care about: heroes, colours, voice.
  Choose the rest yourself and say what you chose.

## 2. Script

Write a new script in the learned beats and pace: length near `format.length_s`, words = `voice.wpm` x minutes x
`voice.talking_pct`. One paragraph per scene. Show it with the cast and the palette, and wait for a yes: changes
are cheap now and slow later.

**Voice**, the user's choice: their own recording, a generated voice they pay for (state the cost and wait for a yes),
or none. Without a voice the film runs on captions at the learned pace.

## 3. Project

Work in a new folder outside `ROOT`, `<project>`:

```bash
cp -r ROOT/studio/. <project>          # without node_modules and out
cd <project> && npm install
$PY -I ROOT/engine/storyboard.py script.txt ROOT/learned/<slug>/style.json film.json [--voice voice.wav]
```

If rendering says "Cannot find native binding", a download was dropped: run `npm install` again, and if it stays,
install the package it names (`npm install --no-save <package>@<version>`).

`storyboard.py` cuts on word starts at the learned rhythm and deals out camera moves and framings in the learned
proportions. Everything on stage in that draft is a placeholder.

## 4. Direct

Edit `film.json` shot by shot; `says` shows the words under each shot. `references/studio.md` lists every field.

- Every shot shows what its words mean. No shot is left with the placeholder pose.
- Then make the look match `seen`: proportions and faces in `people.ts`, places and props in `places.ts`, line and
  shading in `materials.ts`, caption style in `Caption.tsx`. **The stock figure is a starting point, not the style.**
  Expect to write new sets, props and actions for each film.
- Screen direction, places and clothes stay consistent across cuts.

Check early and often; look at every picture:

```bash
npm run check
node make.mjs stills 0.5,2.1,4.0
```

Put your stills beside the studied shotboards. Fix the biggest difference first: silhouette, then colour, then
detail. Show the user a few stills before the first full render.

## 5. Sound and render

```bash
$PY -I ROOT/engine/soundtrack.py film.json ROOT/learned/<slug>/style.json public/track.wav [--voice voice.wav] [--music bed.wav]
```

Set `"audio": "track.wav"` in `film.json`, then `node make.mjs render`. The built-in bed is a simple synth; a music file
the user has the rights to will sound better.

## 6. Check and improve

```bash
$PY -I ROOT/engine/grab.py out/film.mp4 check/r1
$PY -I ROOT/engine/gauge.py check/r1
$PY -I ROOT/engine/scorecard.py check/r1 ROOT/learned/<slug>/style.json --out check/r1/scorecard.md
```

Use a new folder per render (`r2`, `r3`). Look at `check/r1/boards/` too: numbers can match while the picture does not.
Fix the largest miss, render again. Do at least two rounds; stop when no load-bearing trait is off, or say plainly
which one is and why.

## 7. Deliver

Give the MP4 path, length, scorecard result, and what still differs from the style. Say what you could not judge,
such as how the sound feels to a listener.

## Ground rules

- The story, figures, names, lines and music are new. Nothing is lifted from the studied videos, and no figure
  should be mistakable for one of theirs.
- Fonts and music only with the right to use them.
- No paid service without the price and a yes.
