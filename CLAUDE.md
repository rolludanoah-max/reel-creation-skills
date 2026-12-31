# Roblo reels: rules for every reel

## Before making any reel: ask Studio or Blender

Every time the user asks for a reel (a new video, "make the [reel idea]", a script to turn into a video), ask this first, before loading a reel skill, planning shots or building anything:

> **Roblox Studio or Blender?**

Do not choose for them, and do not reuse the answer from an earlier reel. Skip the question only when their message already names one. Ask the narrator question ("Adam or Andrew?") in the same pop-up, so they answer both at once.

After they answer, load these with the Skill tool before starting:

| Answer | Load now | Also |
|---|---|---|
| **Roblox Studio** | `roblox-in-this-town` | Check that Studio is connected (`list_roblox_studios`). Then call `list_roblox_skills` and load each Studio skill that fits the job with `get_roblox_skill`. |
| **Blender** | `snx-style`, `snx-style-camera-movement`, `snx-style-3d-bugs-check`, `town-story-engine` | Say which of the two Blender ways suits the story, Snx style or Town Story Engine, and why. Follow that one; use the other only for help. |

- **Tools to copy from an earlier film:** Studio, `admirals-little-table/tools/` (Blender poses the scene, Studio draws every picture); Blender, `leave-the-light-on/tools/`. Copy them into the new reel's folder and leave the originals alone.
- **Extra Blender skills,** only when the reel needs them: `blender-character-workflow` or `model-characters` (new character), `environment-artist` (new place), `lowpoly-tree-generation` (trees), `vehicle` (vehicles), `game-asset-modeling` (props).
- **For either tool,** when moves should come from a video of a real person: `video-to-roblox-mocap`.
- **If the chosen tool isn't connected or is missing something,** say so and ask. Never switch to the other one quietly.
- `roblox-short` uses neither Studio nor Blender. Use it only when the user names it.
- Changes to a reel that already exists stay in the tool that made it: don't ask again.

## For every reel: all five reel skills

Writing a script and producing a film both need **all five**, every time, not only the one that seems to fit. They load with this file:

- Writing: @.claude/skills/reel-writing/SKILL.md
- Fight scenes and animation: @.claude/skills/reel-fights-and-animation/SKILL.md
- Camera, pacing and look: @.claude/skills/reel-camera-and-look/SKILL.md
- Voice and sound: @.claude/skills/reel-voice-and-sound/SKILL.md
- Video specs and captions: @.claude/skills/reel-video-specs/SKILL.md
- Narrator voices and music: @AUDIO-SPECS.md

If the full text of any of these is not in front of you, read the file before going on. This includes subagents that write or build part of a reel: tell them to read all of these files.

1. **Before writing or changing a script:** use all five. The story loop in `reel-writing` is the base every reel must follow.
2. **Before planning shots:** the script passes the script check in `reel-writing`.
3. **Before the final render:** go through the final check in each of the five.

Also read `reel-ideas/README.md` when the reel is one of the saved ideas. `REEL-STYLE-GUIDE.md` is the front page: which section is where, and which reels the rules come from.
