---
name: reel-camera-and-look
description: Camera, pacing and colour rules for "In this town" reels - quick cuts or long moving shots, the fast pull-back opening, colours for each side, world colour changes, soft backgrounds, and how to build a rich world and characters from simple shapes. Use for every reel, when writing the script and when producing the film, together with the other four reel skills.
---

# Camera, pacing and look

**One of five reel skills. They work together: read all five before writing a script or producing a film,** then follow this one for its own topic. Section numbers are the same everywhere; [REEL-STYLE-GUIDE.md](../../../REEL-STYLE-GUIDE.md) shows which skill holds which section.

## 1. Match the pacing to the scene

| | Quick cuts | Long moving shot |
|---|---|---|
| **Use for** | jokes, mystery, dialogue, reveals | fights, chases, falls, one connected action |
| Example | Soul Crystal | Red and Blue |
| Cuts per minute (measured) | about 51 | about 18 |
| Typical shot (measured) | 1.1 s | 3.2 s, longest 10.1 s |
| Camera drift (measured) | about 8% a second | about 14% a second |
| Shot length (target) | about 1.4 s early, 1.0 s by the climax | 3 to 6 s, up to 10 s for the biggest action |

Most of our reels will mix both. Admiral's Little Table had about 35 cuts a minute (rough count).

**In quick-cut scenes**
- Give nearly every phrase its own picture that acts out the words.
- Cut on the start of a word or in the pause after it, rarely in the middle of a word.
- Cut faster as the story goes on.

**In long moving shots**
- Swing the camera quickly from one side to the other instead of cutting, so it stays clear who did what to whom.
- Something new must happen every second or so. If nothing does, cut.
- The Snx camera guide limits shots to about 3.4 s. Go past that only for a connected action like these, and only while the camera keeps moving.

## 5. Blur close-up backgrounds slightly (optional)

Soul Crystal does this. Most of Red and Blue looks sharp. Use it for moody or emotional films and skip it for bright, busy ones.

- Close-ups only. Wide shots stay sharp.
- Keep it light: the place must still be recognisable.
- Put warm light on the face and one bright or glowing object in the frame.
- The Snx camera guide bans *strong* blur. This is a light version, not a replacement for that rule.

## 7. Let colour tell the story

- Give each side, family or idea its own colour, and use it for clothes, buildings, signs and captions.
- Give the most important character a colour nobody else has.
- When the story changes someone, change their colour too: the hero takes off the red gloves to follow the stranger.
- Skip the side colours when the story has no sides or groups.

**Change the whole world's colour when the story turns.** Sky, light and shadows all shift together, not just one object. Anime Town goes from sunny blue, to red when danger arrives, to purple when the hero's power wakes.

- One colour for each part of the story, two or three changes at most.
- Make the change on a spoken word, in under a second.
- Faces and captions must stay easy to read.

## 11. Open with a fast pull-back

- Start with a face filling the screen, then pull back quickly to reveal where they are and what is around them.
- The whole move takes about one second, during "In this town".
- Something opens or bursts as the camera moves: wings, doors, dust, a crowd.
- It is one good opening, not the only one. Don't use it on every reel.

## 15. Build a rich world from simple shapes

Smooth, rounded people in a world of colour blocks. The eye goes to the people first. From Celestial Beast, then tried in our own style: [the approved test picture](../../../look-tests/sam-school.jpg).

**Which films:** the whole look belongs to the series **Nobody** ([its style sheet](../../../reel-ideas/general/nobody/LOOK.md)). For other films it is a choice, so ask the user first. A series keeps one look from start to end.

1. **Patchwork surfaces.** Each wall, floor, roof, door and lawn uses 4 or 5 close shades of one colour in random squares. Close shades only: from far away it must still read as one colour. Squares of about 0.3 to 0.6 studs near the camera, much bigger on mountains. Add brick or tile lines on top where they fit.
2. **Round edges.** People, clothes and things they hold have soft, wide edges. Buildings get only a small one, so the people look softer than the world.
3. **Raised clothes.** At least three real pieces on each main character, such as lapels, cuffs, a belt, a bag or shoulder armour, never only painted on. Give each one a **different outline**, one set of colours and one odd little detail. Nothing hides the legs. Crowds can be simple.
4. **One accent colour for the whole world,** on edges, trim, lamps, signs and badges. It ties every place together. Keep it different from the colour of anybody's power, or make it duller while that power is on screen.
5. **One oversized feature** on each important building or creature, easy to know from its outline alone. Make important doors and towers far too big for the people.
6. **Depth in layers:** person, street, big building, then pale mountains fading into haze. Warm windows and lamps against blue shade.

Keep our simple round eyes and our jokes. Don't copy that reel's anime eyes, beasts, characters or places.

**Tools (Blender):** `look-tests/look.py` has `patch()` for surfaces, `rb()` for round shapes, `student()` for a dressed person and `GOLD()` for the accent. `look-tests/sam_school.py` is a full example. Copy them into the film's own folder.
- **Anything that moves needs `patch(..., moves=True)`.** Otherwise the squares slide over it as it walks.
- In Roblox Studio these tools don't work. Follow the same rules with textures and parts.
- The [quality guide](../../../quality-kit/QUALITY-GUIDE.md) still applies. This adds to it.

## Check before the final render: camera and look

- [ ] Each scene uses the pacing that suits it, and quick-cut scenes speed up towards the climax
- [ ] If the world changes colour, it changes on a word and faces stay readable
- [ ] If the story has sides, each one keeps its own colour
- [ ] Any blurred background is still recognisable
- [ ] If the film uses the look in section 15: patchwork stays calm from far away and sticks to moving things, each main character has three raised pieces and their own outline, and there is one accent colour
