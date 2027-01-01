---
name: reel-fights-and-animation
description: Animation rules for "In this town" reels - reactions, wind-up, action and settle, strikes on the action word, the recipe for small and big hits, trails, impact frames, hang time and living faces. Use for every reel, when writing the script and when producing the film, together with the other four reel skills.
---

# Fight scenes and animation

**One of five reel skills. They work together: read all five before writing a script or producing a film,** then follow this one for its own topic. Section numbers are the same everywhere; [REEL-STYLE-GUIDE.md](../../../REEL-STYLE-GUIDE.md) shows which skill holds which section.

## 2. Add a reaction shot

- After every joke, impact or reveal, show someone reacting: a laugh, a blink, a stare, a glance sideways.
- About 1 to 1.5 s is enough.
- In a long shot, swing to the reaction instead of cutting to it.
- **Reaction before the reveal:** on the main twist, show a face change first, then what it saw. In Anime Town the villain's grin drops about 3.5 s before we see the army. Aim for 1 to 3 s.
- **Mood reversal:** show a crowd laughing, then the same crowd staring with wide eyes and open mouths.

## 3. Animate in steps: wind-up, strike, hold, settle

1. **Wind-up:** move the opposite way first, for about half a second on a big action.
2. **Strike:** 1 to 3 frames at 30 fps. The whole body goes, not only the arm: the chest leans in and the legs split into a lunge.
3. **Hold:** stay in the end pose for about half a second. Let it drift a little, so nobody looks frozen.
4. **Settle:** something keeps moving during the hold and afterwards, such as debris, dust, sparks or a blink.

- **Land the strike on the action word.** "Sent", "dodged", "smashed": the moment of contact falls on the start of the word, within about 0.1 s. Start the wind-up about half a second before it. In Necromancer, six of the seven hits checked did this.
- **Dodge early:** start about 6 frames before the blow lands, so we can see they got away.
- **Bigger means slower.** A giant or a huge creature takes about a second to rear up and is slow to recover. Only the blow itself stays fast.
- **Landings:** legs fold, rocks jump, dust rises, then show a close-up.
- **Hang time:** on the biggest move of the film, let the character float longer than is real, up to about two seconds. Once per film.
- **Faces stay alive:** even one-second shots get a blink, an eye movement or a new mouth shape.

### Recipe for a hit

How much a hit gets depends on how big it is:

| | Small hit | Big hit | The film's biggest, three at most |
|---|---|---|---|
| Curved trail behind the swing | if it is a real swing | yes | yes |
| Starburst | small, or only a little dust | yes | yes |
| Cubes, debris and dust | a few | yes, some in the power's colour | yes, some fly close to the camera |
| Coloured light on people and ground | no | yes | yes |
| Double ring | **no** | yes | yes |
| Glowing cracks that stay | **no** | yes | yes |
| Impact frame | no | no | yes |

**Order at 30 fps, counted from the moment of contact:**

1. **Frame 0, trail:** a curved shape along the path the hand or weapon really took. It is there during the strike and up to 3 frames after. Make it thinner when the film has motion blur.
2. **Frame 0 to 1, starburst, cubes and light:** a white, spiky flash for a few frames. White and coloured cubes fly off. The light of the hit falls on the people and the ground and fades within half a second.
3. **Frame 2 to 4, double ring:** a thick ring with a thin one inside, growing outwards for about 10 frames, then gone.
4. **From frame 0, cracks:** they shoot out in about 4 frames and stay for the rest of the scene.
5. **Hold:** keep the result on screen for about half a second or more before moving on.

- **One colour per power.** Trail, cubes, light, ring and cracks all match, and it is the same colour as that side in section 7. The starburst stays white.
- **Damage stays.** Cracks, burnt floor and broken things are still there in later shots of the same place.
- **Don't stack big hits.** Let one clear before the next, so the picture stays easy to read.

**For the film's biggest hits, add an impact frame before the starburst.** The whole picture turns into a stark comic drawing for about 0.1 s:

| | At 30 fps | At 60 fps |
|---|---|---|
| Black shapes on white, with black speed lines | 2 frames | 4 frames |
| Flipped: white shapes on black, with red speed lines | 1 frame | 2 frames |

- At most three per film, never close together. Flashing pictures can bother or harm some viewers.
- It also works on a decisive small action, such as a finger snap.

The starburst and rings stay sharp while the people and camera have motion blur: see "Motion blur" in `reel-video-specs`.

Our pop-up sound words can go on top.

## Fight scenes: where the other rules are

- **Long moving shots that connect the action:** section 1, in `reel-camera-and-look`
- **A climax without narration:** section 9, in `reel-voice-and-sound`
- **Deep sounds, and stopping the music before the danger:** section 12, in `reel-voice-and-sound`
- **Each threat bigger than the last:** section 10, in `reel-writing`

## Testing an animation rule

When the user wants to try out or see an animation rule, show it fast with two blank dummies, moving, cut and filmed as it would be in a full reel. This is not a reel: don't ask about Studio, Blender or the narrator.

1. Copy `animation-tests/tests/fight.py`, or `strikes.py` for trails, double rings, cracks and words, to a new file there and change the moves, cameras and hits.
2. In `animation-tests/`, check poses first: `python preview.py tests/NAME.py --stills 0.5,2,5` (a few seconds).
3. Make the clip: `python preview.py tests/NAME.py` (25 to 60 s for 10 s of film). Look at it, fix it, then send the MP4.

`--good` gives the real film look, with soft light, motion blur and sharp hits, but takes minutes. `python compare.py tests/NAME.py` shows 30 fps, 30 fps with blur and 60 fps side by side. The dummies have the same joints and pose words as the real characters in `quality-kit/tools/kit.py`, so good moves can be copied into a film.

## Check before the final render: animation

- [ ] Every joke, impact and reveal has a reaction
- [ ] Every big action has a wind-up, a strike of 1 to 3 frames, a hold and a settle
- [ ] Hits land on their action word, within about 0.1 s
- [ ] Dodges start before the blow, and big creatures move slowly
- [ ] Every big hit has the trail, starburst, debris, light, double ring, cracks and hold, all in one colour except the white starburst
- [ ] Small hits have no rings and no cracks
- [ ] No more than three impact frames, never close together
- [ ] The main twist shows a reaction before the reveal
