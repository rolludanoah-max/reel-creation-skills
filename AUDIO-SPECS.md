# Audio specifications: male narrator + "Mysterious" music

**This sheet is about the narrator.** Characters who speak use Inworld voices: see section 13 of the [voice and sound rules](.claude/skills/reel-voice-and-sound/SKILL.md).

**The narrator is a MAN, on every line, including "Hi!".** Use one of these two and nothing else:

- **Adam:** Kokoro voice `am_adam`
- **Andrew:** Microsoft voice `en-US-AndrewMultilingualNeural`

In Kokoro, voice names starting with `af_` or `bf_` are female. **Never use those here.** Many apps start on a female voice, so check that the name says `am_adam` before recording.

If you are Claude reading this: ask the user "Adam or Andrew?" before recording. Do not pick a different voice.

## 1. Finished audio

| Setting | Value |
|---|---|
| Format | 48,000 Hz, stereo; AAC at 192 kbps inside a video |
| Overall loudness | -14 LUFS |
| Limiter | -1.5 dBFS |
| Length | Adam 9.9 seconds, Andrew 8.6 seconds |

## 2. The voice

> **Adam's standard for new reels (since 1 January 2027):** `voice-match/adam-even/narrate.py`. Flat and steady: about 172 Hz and 5.2 syllables a second in every sentence, no emotion. It uses the tone settings below, but fixes the pitch and speed of each line and cleans the endings. The speed steps in the table are the old way, kept for Andrew and for films already made.

| | Adam | Andrew |
|---|---|---|
| Engine | Kokoro 82M v1.0, free, offline | Microsoft Edge voice, free, needs internet; the script goes to Microsoft |
| Voice name | `am_adam` | `en-US-AndrewMultilingualNeural` |
| Speaking speed | 0.80 | 1.00 |
| Then play faster by | 1.40 | 1.30 |
| Average pitch you should get | about 165 Hz | about 167 Hz |

**Do both speed steps.** First record at the speaking speed. Then change the playback rate, so pitch and speed rise together. Don't use a "keep pitch" option.

**Still too high or not manly enough?** Lower "play faster by" to 1.25, or 1.15 for a deeper voice. Raise the speaking speed a little to make up for the slower pace.

Tone change in dB, after the speed steps:

| Hz | 150 | 220 | 320 | 450 | 640 | 900 | 1300 | 1800 | 2500 | 3500 | 5000 | 7000 | 9500 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Adam | 0.1 | 2.5 | 0.3 | 0.5 | 0.4 | -0.1 | -0.5 | -1.3 | -1.8 | -2.0 | -1.9 | -3.6 | -2.0 |
| Andrew | -3.6 | -1.4 | 1.3 | 1.9 | 1.4 | -1.1 | 0.5 | -0.6 | 1.6 | -0.5 | -2.1 | -3.0 | -0.8 |

Lines and timing:

| Line | Silence before | Adam | Andrew |
|---|---|---|---|
| In this town, the longer nobody talks to you, the taller your chair gets. | 0.10 s | 0.10 to 3.69 s | 0.10 to 3.23 s |
| I can see the sea from mine. | 0.32 s | 4.01 to 5.39 s | 3.55 to 4.59 s |
| Then somebody brought a ladder. | 0.36 s | 5.75 to 7.18 s | 4.95 to 6.03 s |
| Hi! | 0.74 s | 7.92 to 8.41 s | 6.77 to 7.06 s |

Leave 1.5 s after "Hi!".

## 3. Music: "Mysterious", soft version

| Setting | Value |
|---|---|
| Speed | 108 beats per minute, 4 beats a bar, 8 notes a bar (one note every 0.278 s) |
| Tuning | 30 cents flat |
| Transpose | The notes below are played **5 semitones higher** than written |
| Accents | Groups of 3 + 3 + 2; first note of a group 100%, second 78%, third 88% |
| Sound | Sine waves added together: main 1.0, 2nd harmonic 0.02, 3rd 0.08, 5th 0.044, 7th 0.012 |
| Octave layer | The same note one octave up. Main: left 0.62, right 0.56. Octave: left 0.30, right 0.38 |
| Note shape | 0.006 s start, then fades with a 0.5 s decay (the octave layer fades faster) |
| Tape wobble | 5 cents at 4.3 Hz plus 4 cents at 0.7 Hz (octave layer: 7 and 5.6 cents) |
| Echo | Every 0.417 s, 36% each time, 4 repeats, swapping left and right |
| Filters | Soft cut below 110 Hz, steeper cut above 5,200 Hz |
| Signature wobble | 330 Hz moving 60 Hz up and down, 6 times a second, 1.3 s long |

Notes, one bar per line:

| Section A (the main tune) |
|---|
| D4 A4 F4 D4 A4 G#4 F4 A4 |
| D4 A#4 F4 D4 A#4 A4 F4 A#4 |
| D#4 A#4 G4 D#4 A#4 A4 G4 A#4 |
| C#4 A#4 G4 C#4 A4 G4 E4 C#5 |

Last chord: D4 F4 A4 D5, starting 0.03 s apart, at 80% volume, with a 1.1 s decay.

The full track's other sections, bass and clicks are in `music/full.py`.

## 4. Mixing the music under the voice

| Setting | Value |
|---|---|
| Music below the voice | 12 dB (use 17 for quieter music) |
| Music volume in gaps without speech | x1.45 |
| Start | The main tune, from the first moment |
| Ending | The last chord, just after "Hi!": 8.61 s for Adam, 7.22 s for Andrew |
| Last chord's place in `mysterious-full-soft.wav` | 62.22 s |
| Fades | 0.02 s in, last 0.7 s out |

## 5. Using it on the other device

**Only want the sound?** Copy these from `voice-match`. Nothing needs installing:

- `tall-chair-adam.wav` or `tall-chair-andrew.wav`: the voice alone
- `tall-chair-adam-music.wav` or `tall-chair-andrew-music.wav`: voice and music

The music versions are about 3 dB under the final loudness, so turn them up to -14 LUFS with the limiter on.

**Want to make it again or change the words?** Copy these three folders and this sheet, side by side in one folder:

- `music/`
- `voice-match/`
- `kokoro-voice/`, **without** its `env` folder, which only works on the first computer

Don't copy the `tall-chair` film for its sound: it still has the old female voices.

Install FFmpeg and Python 3.12, then run these inside `kokoro-voice`:

```powershell
python -m venv env
```

```powershell
env/Scripts/python -m pip install kokoro-onnx==0.7.0 onnxruntime==1.32.0 numpy==2.6.0 soundfile==0.14.0 phonemizer==3.6.0 espeakng-loader==0.2.4
```

For Andrew, also run:

```powershell
python -m pip install edge-tts==7.4.3
```

Then run one of these inside `voice-match`:

```powershell
../kokoro-voice/env/Scripts/python narrate.py adam
```

```powershell
../kokoro-voice/env/Scripts/python narrate.py andrew
```

For a deeper voice, add the "play faster by" number:

```powershell
../kokoro-voice/env/Scripts/python narrate.py adam 1.25
```

To speak different words, change the lines near the top of `narrate.py`.

**On a Mac or Linux:** use `env/bin/python` instead of `env/Scripts/python`. For Andrew, FFmpeg must also be on the PATH.

**On a phone or tablet:** the scripts won't run there. Copy the finished files.

**If the voice files need downloading again,** put both in `kokoro-voice`:

- `model.onnx` (325 MB): https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX-timestamped/resolve/main/onnx/model.onnx
- `voices.bin` (28 MB): https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
