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

## When the user says "finalize": make the export package

When the user asks to finalize a reel ("finalize", "finalize Nobody part 2", "export it"), make its upload package on the Desktop, without asking them to do anything:

1. **Pick the final version:** the one the user approved last, not simply the newest file. If that isn't clear, or they only said "finalize" and more than one reel could be meant, ask which one.
2. **Check it** against the final checks in the five reel skills. If something is wrong, tell the user before exporting.
3. **Thumbnail:** every package has one, 1080 x 1920, with the series title and a part tag. If there is none, make it first, in the style of the series' other thumbnails, and show it to the user. It must not give away the ending or a secret. `finalize/thumbnail.py` puts the title on a picture.
4. **Add or update the reel** in `finalize/reels.json`: series, part, final video, thumbnail and the pinned comment from its script.
5. **Run** `python finalize/finalize.py ID`. It checks the files and copies them to `Desktop/Reels to upload/SERIES/PART/`. Running it again replaces that package with the new version.
6. **Update the status** in `reel-ideas/README.md` and the reel's own file with the path of the final video.
7. **Tell the user** where the package is and what is in it. Never upload or post it yourself.

Originals stay in this folder: only copy, never move, rename or delete them.

## For every reel: all five reel skills

Writing a script and producing a film both need **all five**, every time, not only the one that seems to fit. They load with this file:

- Writing: @.claude/skills/reel-writing/SKILL.md
- Fight scenes and animation: @.claude/skills/reel-fights-and-animation/SKILL.md
- Camera, pacing and look: @.claude/skills/reel-camera-and-look/SKILL.md
- Voice and sound: @.claude/skills/reel-voice-and-sound/SKILL.md
- Video specs and captions: @.claude/skills/reel-video-specs/SKILL.md
- Narrator voices and music: @AUDIO-SPECS.md
- Character voices (Inworld): the table in section 13 of `reel-voice-and-sound`. The narrator stays Adam or Andrew

If the full text of any of these is not in front of you, read the file before going on. This includes subagents that write or build part of a reel: tell them to read all of these files.

1. **Before writing or changing a script:** use all five. The story loop in `reel-writing` is the base every reel must follow.
2. **Before planning shots:** the script passes the script check in `reel-writing`.
3. **Before the final render:** go through the final check in each of the five.

Also read `reel-ideas/README.md` when the reel is one of the saved ideas. `REEL-STYLE-GUIDE.md` is the front page: which section is where, and which reels the rules come from.
