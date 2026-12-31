# Quality guide: make a reel look like "The Walls Have Ears"

For Claude on any computer that makes these reels in Blender. Read it before building a scene.

- **The target:** `reference/walls_have_ears.jpg`
- **What to improve on:** `reference/other_device.jpg`
- **Proof that it works on another story:** `reference/before_after.jpg`. The right half is `stills/harbour.jpg`, built only with this folder and the Town Story Engine.

Copy the way things are built, not the places and people of "The Walls Have Ears". A new story gets its own cast, town and colours.

## Set up

1. Put this folder next to `town-story-engine` (from https://github.com/CocajolaOffical/town-story-engine). The tools look for it there.
2. For a new reel, copy this whole folder and give the copy the reel's name.
3. From inside that folder, make the faces once: `python tools/faces.py`
4. Test it: `blender -b -P tools/demo_harbour.py`, then `python tools/finish_still.py stills/harbour_raw.jpg stills/harbour.jpg`. The picture must look like the right half of `reference/before_after.jpg`.

Tested with Blender 5.3. Needs Python with Pillow, numpy and scipy, plus FFmpeg.

## The seven things that make the difference

### 1. No big plain surfaces
The other reel uses one flat colour per wall, roof and pier. Here every large surface has something on it.

| Surface | Use |
|---|---|
| Walls, wood, roofs, stone | `plaster(...)`: the colour with soft darker patches |
| Brick, cobbles, paving, tiles | `bricks(...)`: two close colours and a darker line between |
| Pier, floor, fence | separate planks in 3 or 4 browns, each slightly turned |
| Sea | `grid(...)` with real waves, low roughness so it shines |

### 2. Soft edges
Give boxes a small `bevel`: about 0.03 to 0.06 for furniture and trim, 0.1 to 0.25 for snow, cushions and stones. Skip it on glass and paper.

### 3. Finish every building
A box with a roof and stuck-on windows looks unfinished. Each building near the camera gets:
- windows with a frame, middle bars, sill and shutters, some of them lit
- a door with a frame, knob, step and lamp
- a stone or brick base, corner boards and a band between floors
- a roof with overlapping rows, a ridge and a chimney
- one lived-in detail: flower box, snow on the sill, sign, washing line

Behind them, add a row of simple houses that fades into the haze.

### 4. Dress people in layers
The engine's characters wear clothes that are only painted on. Add real shapes over them:
- **Main characters:** at least two added pieces, such as a coat (`coat`), scarf (`scarf`), hat, bag, belt, apron or glasses.
- **Coats:** collar, buttons, a front line, and tails that swing when they walk (`pose` does the swing).
- **Colour:** each main character has one colour or object that shows who they are, even from far away.
- **Background people:** a coat or hat each, and never two the same side by side.

### 5. Big faces that change
- Use the large round-eyed faces made by `faces.py`, not the tiny dot-eyed ones.
- Change the face when the feeling changes, and add a blink or a sideways look (`_blink`, `_l`, `_r`).
- Hair must not cover an eye in a close-up. Move the camera or pick another hairstyle.
- Look at each face picture before using it.

### 6. Light it like a film
- **Sun:** warm and low, about 3.5 strong by day. At night use a blue moon, about 1.3 to 1.5.
- **Fill:** a weak light of the opposite colour, about 0.5, without shadows.
- **Key:** a soft warm area light near the main character's face.
- **Lamps in the picture:** lit windows, lanterns, bulbs. Use them in every night or indoor scene.
- **Sky:** changes colour from the horizon up. Add clouds, stars or falling snow.
- **Haze:** `fog(...)` on the materials, in the colour of the sky near the horizon.
- **Finish:** `finish_still.py` holds the glow, contrast, colour and darker corners. Put the same filter on every frame of the film.

### 7. Three layers in every shot
- **Front:** something close to the camera at an edge, such as a post, rope or shoulder.
- **Middle:** the character, large, with the face clear.
- **Back:** buildings or people doing something, then haze.

Plain white, sky or sea may fill a shot only when the story needs emptiness. Then give the ground some texture, keep the shadows, and dress people in colours that stand out. A white coat on white disappears.

## Do better than "The Walls Have Ears" here

- **Brightness:** many of its scenes are too dark on a phone. Faces must be easy to see at thumbnail size, at night too.
- **Captions:** the other reel's are bigger and easier to read. Use that size.
- **Clear action:** the other reel has one big event at a time. Keep that.

## Check before rendering the film

Render one still per place and put it beside `reference/walls_have_ears.jpg`.

- [ ] No large surface is one flat colour
- [ ] Buildings near the camera have everything in section 3
- [ ] Each main character has two or more added pieces and one colour of their own
- [ ] Faces are large, clear and not covered by hair or props
- [ ] There is a front, middle and back
- [ ] There is warm and cool light, and the sky is not one flat colour
- [ ] Nothing floats, sinks or passes through anything else
- [ ] The face is easy to see when the picture is shrunk to 200 pixels wide

If a box is empty, fix the scene before building more shots.

## What is in `tools/`

| File | For |
|---|---|
| `kit.py` | shapes, materials, haze, people, coats, scarves, posing, lights, camera |
| `props.py` | textured walls and bricks, windows, doors, lamps, snow, dust, debris |
| `cast.py` | examples of dressed characters; run it in Blender to make `stills/cast.jpg` |
| `faces.py` | blinks and sideways looks for every face |
| `demo_harbour.py` | the example scene; copy its house, pier, crate and sky |
| `finish_still.py` | the final colour and glow |

The `Film` and `Clock` parts are for full films. They need the voice timings in `audio/words.json` and `build/timing.json`.
