---
name: town-story-engine
description: Make finished vertical "In this town..." Roblox-style story Shorts with the Town Story Engine (CocajolaOffical), a Python + Blender toolkit with 33 ready-made characters, sets, voices, captions and checks. Also its script writing, new characters and first-time setup. Use when the user names town-story-engine or the Town Story Engine, or asks to make a video, script or character with it.
---

# Town Story Engine

The toolkit is a folder, not just this file. It is expected at `town-story-engine/` in the root of this project.

If it is not there, ask the user where it is, or offer to download it into the project root:
`git clone https://github.com/CocajolaOffical/town-story-engine`

1. Read `CLAUDE.md` in that folder. Its rules apply only to work done with this toolkit.
2. Then read the skill that fits, in that folder's `.claude/skills/`:
   - `setup/SKILL.md`: first use, or something is missing (`python setup_check.py` must say ALL READY; `settings.json` existing does not prove it)
   - `make-town-video/SKILL.md`: make a video from an idea or a script
   - `town-story-scripts/SKILL.md`: ideas, scripts, hooks, titles
   - `new-character/SKILL.md`: make or change a character
3. Run every command from inside that folder: all their paths are relative to it.
