---
name: reel-video-specs
description: Video specs for "In this town" reels - size, frame rate, file type, length, loudness, captions, readability on a phone and the last checks before sending. Use for every reel, when writing the script and when producing the film, together with the other four reel skills.
---

# Video specs and captions

**One of five reel skills. They work together: read all five before writing a script or producing a film,** then follow this one for its own topic. Section numbers are the same everywhere; [REEL-STYLE-GUIDE.md](../../../REEL-STYLE-GUIDE.md) shows which skill holds which section.

## Specs for the finished file

| Setting | Value |
|---|---|
| Shape and size | vertical 9:16, 1080 x 1920 |
| File | MP4, H.264 video |
| Frame rate | **30 fps with motion blur.** The user chose this on 31 December 2026 after comparing it with plain 30 and with 60. It also replaces the 60 fps in the Snx style tools. Use the 30 fps frame counts for impact frames (section 3) |
| Sound | AAC, 192 kbps, 48,000 Hz, stereo |
| Loudness | -14 LUFS overall, limiter at -1.5 dBFS, as in [AUDIO-SPECS.md](../../../AUDIO-SPECS.md) |
| Length | about 80 seconds is a good aim for a full story. Question any script well over 90 seconds, and let the user decide |

## Motion blur

Fast limbs, flying people and camera swings smear. Slow moments stay sharp by themselves.

- **Blender:** `scene.render.use_motion_blur = True` and `scene.render.motion_blur_shutter = 0.5`. It is off unless you turn it on, and our earlier film tools leave it off.
- **Keep starbursts and rings sharp.** Blender blurs everything at once, so draw them separately: render the film with blur and without them, then render only them without blur on a see-through background, with everything else set to `is_holdout`, and lay them on top. `fx_pass` in `animation-tests/dummies.py` does this.
- **Impact frames, captions and pop-up words** are never blurred. Add them after the blurred film.
- **At a cut,** nothing may smear from one shot into the next. Look at the first and last frame of each fast shot.
- **Time:** allow roughly a third more for rendering.
- **Roblox Studio** has no setting like this for moving characters. When Studio draws the pictures, tell the user and agree on what to do before rendering.

Films already made stay as they are.

## Easy to see on a phone

- Shrink a frame to 200 pixels wide. The main face must still be easy to see, at night too.
- Nothing important behind the captions.
- Watch the whole film once with the sound off and once with the sound on.
- Send a short preview before the full render of a long film.

## 4. Captions with one coloured word

Choose one style per film and keep it from start to end.

| | Short capitals (our current style) | Phrases |
|---|---|---|
| **Suits** | action, comedy, fast narration | mystery, dialogue, longer sentences |
| Words at a time | 1 to 3 | about 4, 8 at most |
| Letters | all capitals | sentence case, capitals only for shouting |
| Time on screen | about 0.5 s | about 1.3 s |
| Timing | on the word | up to 0.1 s before the voice |
| Height in frame | about 70% of the way down | about 75% of the way down |

- White with a dark outline in both styles.
- One key word at a time gets a colour: **yellow** for emphasis, **cyan** for magic or creatures, or a side's own colour when its name is said (see section 7).
- **Keep our pop-up sound words** ("TOK", "SQUAAAWK"). They are separate from the captions and part of our look.

## Check before the final render: video

- [ ] Size, frame rate, sound and loudness match the table above
- [ ] Fast movement has motion blur, and starbursts, rings, impact frames and captions are sharp
- [ ] The main face is easy to see at 200 pixels wide
- [ ] One caption style all the way through, with at most one coloured word at a time
