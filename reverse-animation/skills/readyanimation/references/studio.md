# The studio

A Remotion project that draws one three.js scene per shot. `film.json` is the film; `src/stage/` is what can appear in it.

## film.json

| Field | Meaning |
|---|---|
| `width height fps length` | frame size, rate, seconds |
| `look` | `toon` stepped shading and outline, `flat` no shading, `ink` pale fills and heavy line, `soft` soft light, no line |
| `palette` | `sky far ground accent line light` |
| `cast.<id>` | `skin hair top bottom` colours, `height` in metres |
| `captionStyle` | `y` percent from the top, `size` px on a 1080 short side, `fill line font` |
| `punch` / `push` | scale of a punch-in / push speed in percent a second |
| `audio` | file name in `public/`, or `null` |
| `captions[]` | `start end text` |
| `shots[]` | see below; shots must follow each other without gaps |

## A shot

- `start end`, `in`: `cut whip flash punch fade`
- `set`: `field street room desert empty`; `time`: `day dusk night`
- `camera.move`: `locked`, `push in`, `pull out`, `slide`, `handheld`, `snap zoom`, `orbit`
- `camera.frame`: `face close chest waist full wide`; `side` degrees around the subject; `lift` metres up; `focus` a cast id
- `actors[]`: `id action x z turn toX toZ mood`
  - actions: `idle talk walk run jump wave point shock sit fall`; moods: `calm happy angry scared sad`
  - `toX`/`toZ` move the actor across the shot, and it faces that way. Walk about 1.4 m/s, run about 4 m/s.
- `props[]`: `kind x z y size turn colour toX toZ`; kinds: `box ball tree lamp car`

The camera looks from +z towards the subject. +x is to the right. `turn: 90` faces right. `room` is 9 m wide with its
back wall at z = -3; keep `side` within about 60 there.

`scene` and `says` are notes for directing and are ignored by the renderer.

## Extending

- An action is a function of time in `ACTIONS` (`people.ts`) that returns joint angles; negative arm swing is forward and up.
- A place is a function in `PLACES` (`places.ts`) that returns objects. Use `k.rng()`, never `Math.random()`: frames are
  rendered separately and must agree.
- A prop is a function in `THINGS`.
- Everything must be a function of time. No state carried from frame to frame.

## Rendering

`make.mjs` uses an installed Chrome, else downloads Remotion's browser once. Black frames: try `GL=swangle` (slow, no GPU).

Remotion is free for individuals and small companies; larger companies need a licence (remotion.dev/license).
