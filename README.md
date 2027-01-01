# Reel creation skills

Skills and guides for making vertical "In this town..." Roblox-style story reels with [Claude Code](https://claude.com/claude-code), in Roblox Studio or Blender.

## Set up

```
git clone https://github.com/rolludanoah-max/reel-creation-skills.git
```

Open the folder in Claude Code. It loads `CLAUDE.md` and everything in `.claude/skills/` by itself.

To use the skills in every project, copy the folders from `.claude/skills/` into `~/.claude/skills/` (on Windows, `%USERPROFILE%\.claude\skills\`).

Three parts need one more step:

- **Town Story Engine:** the skill here only points to the toolkit. Download it into this folder: `git clone https://github.com/CocajolaOffical/town-story-engine`
- **Quality kit:** needs the Town Story Engine in place first, then follow "Set up" in [its guide](quality-kit/QUALITY-GUIDE.md). Ask Claude to read that guide before it builds a Blender reel.
- **Reverse Animation:** `/reverseanimation` and `/readyanimation` need installing. Follow [reverse-animation/README.md](reverse-animation/README.md).

You also need Blender or Roblox Studio connected to Claude, depending on which one makes the reel.

## Guides

| File | What it covers |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Rules Claude follows for every reel, and which skills to load |
| [REEL-STYLE-GUIDE.md](REEL-STYLE-GUIDE.md) | Front page for the five reel skills: which rule is where |
| [AUDIO-SPECS.md](AUDIO-SPECS.md) | Narrator voices, music and loudness |
| [quality-kit/QUALITY-GUIDE.md](quality-kit/QUALITY-GUIDE.md) | Making Blender reels look as good on any computer: faces, buildings, clothes, light. Includes the tools and reference pictures |

## Skills

The five reel skills hold our own rules. Claude reads all five for every reel:

| Skill | Use |
|---|---|
| `reel-writing` | Story loop, the first 15 seconds, twists, endings, script check |
| `reel-fights-and-animation` | Reactions, strikes, hits and impact frames |
| `reel-camera-and-look` | Pacing, colour, and building a rich world |
| `reel-voice-and-sound` | Narrator, character voices, pauses, deep sounds |
| `reel-video-specs` | File settings, motion blur, captions |

These help with building:

| Skill | Use | Licence |
|---|---|---|
| `roblox-in-this-town` | Story shorts in Roblox Studio | MIT |
| `snx-style`, `snx-style-camera-movement`, `snx-style-3d-bugs-check` | Snx style shorts in Blender, from [Stupi9/snx-style-skills](https://github.com/Stupi9/snx-style-skills) | MIT |
| `town-story-engine` | Pointer to the [Town Story Engine](https://github.com/CocajolaOffical/town-story-engine) | MIT toolkit |
| `blender-character-workflow`, `model-characters` | New characters | MIT |
| `environment-artist` | New places | MIT |
| `lowpoly-tree-generation` | Trees | **Noncommercial**, see its `LICENSE.md` |
| `vehicle` | Vehicles | MIT |
| `game-asset-modeling` | Props | MIT |
| `reverseanimation`, `readyanimation` (in `reverse-animation/`) | Learn a style from three videos, then animate a story in it | MIT |

The building skills were made by different people. Each one keeps its own licence file, which applies to that folder.

## Not included

The guides mention some things that are not in this repo:

- the skills `video-to-roblox-mocap` and `roblox-short`
- the reel scripts (`reel-ideas/`) and the finished films with their `tools/` folders
- the voice and music files (`voice-match/`, `kokoro-voice/`, `music/`)
- the test and export tools (`animation-tests/`, `look-tests/`, `finalize/`)
