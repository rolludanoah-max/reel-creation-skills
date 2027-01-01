---
name: reel-voice-and-sound
description: Voice, dialogue, music and sound rules for "In this town" reels - narrator choice, character voices, pauses, silent climax, heartbeats and booms, music stops. Use for every reel, when writing the script and when producing the film, together with the other four reel skills.
---

# Voice and sound

**One of five reel skills. They work together: read all five before writing a script or producing a film,** then follow this one for its own topic. Section numbers are the same everywhere; [REEL-STYLE-GUIDE.md](../../../REEL-STYLE-GUIDE.md) shows which skill holds which section.

**Exact settings** for Adam, Andrew, the music, the mix and loudness are in [AUDIO-SPECS.md](../../../AUDIO-SPECS.md). Read that file too. Ask "Adam or Andrew?" for every new reel.

## 9. Stop talking on big moments

- Pause the narration for about a second while a big effect, reveal or change of expression plays.
- Archmage pauses for more than 0.7 s 28 times in 173 s, and its narration is slower overall: 129 words a minute, against about 178 in the other two.
- Plan the pauses in the script, so the recorded voice leaves room for them.
- Something must be happening on screen during every pause.

**Let the climax play without narration.** Once the story is told, the last fight or big payoff can run for up to 12 s on music, effects and at most one shouted word.

- The narrator must already have explained everything we need. If the action isn't clear with the sound off, shorten it.
- Bring the music and effects up, and cut faster than anywhere else in the film.
- Suits battles and big reveals. For a gentle story, use the quiet ending in section 8 instead.

## 12. Put deep sounds on story beats, not only on hits

| Sound | Use it for |
|---|---|
| **Slow heartbeat** | a warning, a countdown, a trap |
| **One deep boom** | a change of expression, a realisation, a threat arriving |
| **Swoosh, boom, swoosh** | a huge attack or arrival |

- Use a boom or heartbeat only a few times per film, so each one means something.
- Keep them under the voice, or place them in a pause (section 9).
- They come on top of our small jokes and character reaction sounds, which stay.

**Stop the music just before the danger arrives.** Cut it for 1 to 3 s while the narrator keeps talking, then bring it back harder as the danger appears. Anime Town does this on "until last night, the sky turned red".

- Once or twice per film.
- This is different from section 9: there the narrator goes quiet, here the music does.

The sounds in section 12 are what an audio tool most likely heard in Archmage, matched to the story. They are good guesses, not certain. The music stop comes from Anime Town. In Soul Crystal and Red and Blue, effects could not be cleanly separated from the music.

## 13. Make characters talk to each other

For new scripts with characters who speak. From Twelve Gods, where dialogue is only about 17% of the words but carries most of the jokes.

1. **Give characters their own voices.** 6 to 8 short lines in a two-minute film, fewer in a shorter one. Adam or Andrew stays the narrator. When the narrator is also the hero, ask whether the hero's spoken lines get their own voice (Nobody: yes, Sam has one; The Walls Have Ears: no, Wren keeps the narrator's voice, except for shouts in a fight).
2. **Powerful characters speak slowly, the hero answers fast and calmly.**
3. **Pair something huge with something ordinary.** The hero answers a huge question with small, everyday words. Example: a sea monster rises, and the boy asks if it has a parking ticket.
4. **Save one long silence,** 3 to 5 seconds, for the biggest moment. Something must be happening on screen. This is on top of the one-second pauses in section 9.
5. **Drop the hero's voice once,** when the joking stops. Put it on the same moment as the change of face in section 10. This is for a line the hero *says* in the scene, never for the narration.

| | Twelve Gods (measured) | Ours (target) |
|---|---|---|
| Words in a character's line | about 4, longest 8 | 1 to 8 |
| Time before a reply | 0.2 to 0.4 s, nobody talks over anyone | 0.2 to 0.4 s |
| Lines in one exchange | 2 to 4, then back to the narrator | 2 to 4 |
| Speaking speed | gods about 2.5 to 4 syllables a second, Eli about 5 to 6 | the same difference |
| Pitch when the hero turns serious | from about 200 Hz to 122 Hz | clearly lower, once |

- Let the characters with power ask the questions, and sound more worried each time.
- One word can be a whole line, if it shows how two characters know each other.
- **Voices:** characters use **Inworld's ready-made voices**: see the table below. Never use a female voice for the narrator.
- **Saved scripts:** the ones in `reel-ideas/` were written for the narrator to say everything. Keep them that way unless the user asks for character voices.

### The narrator stays flat

- **No emotion and no tone changes in the narration.** Same pitch, pace and mood from the first line to the last, also on the sad and the scary lines. The feeling comes from the picture, the music and the characters. The user asked for this on 1 January 2027.
- **The timing is flat too.** Every sentence has the same speed, about 5.2 syllables a second, as in the opening lines. Don't rush one line to fit a scene or slow another for effect: give the scene more time instead. Pauses for the picture (section 9) go between sentences, not inside them.
- **Adam's standard tool:** `voice-match/adam-even/narrate.py`, one sentence at a time. Don't use the older `voice-match/narrate.py` or `speak.py` for new reels: their line endings croak and the pitch and speed change from line to line. Plan the shots from this recording.
- With Andrew, use one speed and one setting for all lines.
- Record every line with one setting. Don't lower, slow down or act single lines, and don't bend the voice.
- After recording, check that every last word is complete.

### Character voices: Inworld

The narration is always Adam or Andrew. Everything a character says out loud in the scene uses an Inworld voice.

| Series | Character | Voice |
|---|---|---|
| **The Walls Have Ears** | Vane | Alistair (British) |
| | Owl | Cordelia (British) |
| | Pigeon | Wade |
| | Magpie | Piper |
| | Wren, only shouts in a fight | Timothy |
| **Nobody** | Sam, his spoken lines | Timothy |
| | Ryan | Bryce |
| | Coach Grant | Conrad |
| | The Mayor | Malcolm |

- **A character keeps the same voice in every part.** For a new character, choose from the 195 English voices in `voice-match/inworld/voices.json`, send the user a sample, then add the voice to this table.
- **Tool:** `voice-match/inworld/inworld.py`, `speak(text, voice, direction)`. It returns the sound and the time of every word. The key is in the user's own folder: never print it, copy it or ask for it in chat.
- **Direction:** feeling, what the person wants, how to say it, in plain words. **Don't write "slow" or "slowly":** Inworld overdoes it, and the user found it far too slow. Write "at a normal conversational pace".
- **Record 2 or 3 readings of each line** and keep the one that fits. Never stretch or bend a voice to fit: that made our own moods wobble. Adding silence between two words is fine.
- **A finished film:** start each new line at the same moment as the old one, and always save the result as a new copy. Examples: `walls-have-ears-3/tools/voice_inworld.py` and `nobody-1/tools/voice_v2.py`.
- **Cost:** the free part is about 70 minutes, roughly 1,000 characters a minute, directions included. The tool stops at 50,000 characters. Tell the user before going past that.
- **Not for production:** our own sad, angry and scared moods in `voice-match/cast/`.
- **Before a reel earns money:** Inworld's terms give the user the rights to the audio, but don't mention earning money from videos. Remind the user until Inworld has answered.

### Two rules from The Walls Have Ears, Part 3

- **Warnings shouted in a fight** ("Left!", "Behind you!") are never in the narrator's voice.
- **Keep the narration going when the picture freezes or the world goes silent.** Music and effects may stop, but captions without a voice made it feel broken. The short pauses in section 9 stay.

## Check before the final render: voice and sound

- [ ] Big moments have a pause in the narration, with something happening on screen
- [ ] The music stops for 1 to 3 s before the danger, once or twice at most
- [ ] If the climax has no narration, it is clear with the sound off
- [ ] Heartbeats and deep booms sit on story beats and are used sparingly
- [ ] Every line spoken in the scene has its own Inworld voice, the same one as in earlier parts, and the narration is Adam or Andrew
- [ ] No frozen or silent scene runs on captions alone
- [ ] If characters speak: replies come within 0.2 to 0.4 s, there is one long silence, and the hero's voice drops once in a spoken line
- [ ] The narration is flat and even from start to finish: one pitch and one speed, with every last word complete
