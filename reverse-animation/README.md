# Reverse Animation

by Shiro Nimo

Show Claude three videos. It learns how they are animated. Then give it your story.

| Command | What happens |
|---|---|
| `/reverseanimation` | asks for three links, studies them, saves the style as a skill |
| `/readyanimation` | takes your story and renders it as an MP4 in that style |

## Set up

Needs Claude Code, [uv](https://docs.astral.sh/uv/), ffmpeg and Node 18 or newer. In this folder:

```
uv venv --python 3.12 .venv
uv pip install -r engine/requirements.txt --torch-backend cpu
uv pip install --no-deps rapidocr_onnxruntime
```

Check it with `.venv\Scripts\python.exe -I engine\checkup.py` (Mac: `.venv/bin/python -I engine/checkup.py`).
The first study downloads about 3 GB of models.

Add the two commands to Claude Code, then start a new session:

```
powershell -ExecutionPolicy Bypass -File install.ps1
```

`install.ps1 -Remove` takes them out again. On a Mac, copy both folders from `skills/` to `~/.claude/skills/` and put
this folder's path in a `root.txt` inside each. If you move this folder, install again.

## What is inside

```
skills/    the two commands
engine/    study.py       three videos to one style
           storyboard.py  script to shots and captions at the learned rhythm
           soundtrack.py  bed, effects and voice at the learned levels
           scorecard.py   render against style
studio/    the animation project: figures, places, camera, captions
learned/   the styles you have taught it
```

It measures cuts, camera, framing, colour, captions, speech, music and effects on your own computer, without accounts
or keys. Design and movement are read from the frames by Claude.

## Limits

- English speech and captions only.
- Figures and sets are built in code: outlined 3D suits it, photoreal or hand-drawn styles only come close.
- Dissolves are not counted as cuts. Sound labels are a model's opinion.
- The synthesised music is basic. Bring your own for a release.

## Fair use of a style

Rhythm, camera and technique are free to learn. Footage, characters, music, logos and lines are not, and this project
does not copy them. Videos in `learned/` stay on your computer.

## Licence

MIT, Copyright (c) 2026 Shiro Nimo.

It downloads and runs, but does not include: yt-dlp (Unlicense), FFmpeg (LGPL/GPL), faster-whisper and Whisper (MIT),
RapidOCR (Apache 2.0), OpenCV (Apache 2.0), YuNet (MIT), AST (BSD 3-Clause), CLAP (Apache 2.0), Demucs (MIT code; the terms
of its weights are unclear), PyTorch, Transformers, NumPy, SciPy, Pillow, three.js (MIT), React (MIT) and Remotion
(its own licence: free for individuals and small companies).
