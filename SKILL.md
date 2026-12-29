---
name: dr-documentary-video
description: DR- Documentary video. Turns a talking script (Hindi, Hinglish or English) into a documentary-style YouTube edit with real proof - news and creator clips on an old TV in a 3D investigation room, a name montage (many people saying the same words, cut-cut-cut), a newspaper match-cut (one highlighted line stays fixed while real articles change), one print texture on every borrowed clip, film sound in three layers, premium side text, connected full-screen scenes, and repairs after the creator's own cuts in DaVinci Resolve. Use when the user says "DR documentary", "documentary video", "documentary style hook", "news clips", "newspaper effect", "creators bol rahe hain", "investigation room", "CRT TV", "detective board", asks to shorten a hook or intro, or wants proof clips under a voice-over.
---

# DR- Documentary video

The law: **say it, then let the world prove it.** Every claim gets a real clip, a real article or a real number. Nothing is faked.

## Workflow
1. **Clean voice first.** Find repeated takes and tiny silences, cut them, only then make pictures. `engine/words.py` gives word times; pictures and sounds land on words. [references/voice-and-cuts.md](references/voice-and-cuts.md)
2. **Shape of the film.** Hook, trailer, introduction, promise, chapters. What each part must do and how long it may be: [references/structure-and-rhythm.md](references/structure-and-rhythm.md)
3. **Pick the proof per line.** Which line asks for which effect: [references/effects.md](references/effects.md)
4. **Collect real material.** Find, download, transcribe the *cut* clip, keep a list of links and times: [references/sourcing.md](references/sourcing.md)
5. **One look.** Every borrowed clip goes through `printed()` in `engine/look.py`, or plays on the old TV: [references/investigation-room.md](references/investigation-room.md)
6. **Type and light.** Side text, icons, highlights, the glitch: [references/type-and-light.md](references/type-and-light.md)
7. **Sound like a film.** Object, foley, score, each its own WAV: [references/sound.md](references/sound.md)
8. **Stills before every render** of a new look. Send them, also when something is still wrong, and say what.
9. **Into the timeline.** Never while the creator is cutting. Repairs after his cuts, shortening, grades: [references/resolve-timeline.md](references/resolve-timeline.md)
10. **Check** (below), send only the new stretch, with sound inside.
11. **Write the lesson** in [LEARNINGS.md](LEARNINGS.md) after each note, while the work runs. A lesson that changes the method goes into this file or `references/` too.

What was tried, what was said about it and what fixed it, scene by scene: [references/case-study.md](references/case-study.md).

## Always, without being asked
- **A picture must mean the sentence.** No posters or stock as filler. Real things only: real logos, real articles, the creator's own work.
- **Connected, not icon after icon.** One material turns into the next picture. Better than an icon: the thing in use, with a hand that causes each change.
- **"From here to here" moves on screen.** Growth, before/after, a jump: the picture that is there turns into it.
- **A list promised early stays hidden.** Number and sign may show, the words are blurred until each one's chapter.
- **Fast montage = long riser + rising music + a 2-4 frame gap + one big low impact**, the loudest sound of the passage.
- **Every highlight is heard:** a marker as long as its drawing, an impact when it ends.
- **Effects sit 7-10 dB under the voice.** Text gets a tiny dry click, never a tone.
- **Key line = the frame moves closer** to the face, about 1.2x (1.3-1.4x for the strongest), eased at both ends, with a soft whoosh or light hit.
- **No pop, no emoji, no brush font, no violet/blue gradient.** Text straight, never on the face, never low in the frame.
- **One project = one clip per film.** Keep a list of used clips; a clip seen twice reads as "nothing else to show".
- **Look at all four corners of every generated clip** at full size before it goes in.

## Engine
| File | Does |
|---|---|
| `engine/look.py` | print look, names, captions, red ink, eased moves, safe encoder, sound helpers |
| `engine/old_tv.py` | worn tape, snow and roll for clips on the CRT |
| `engine/newspaper_lock.py cfg.json` | newspaper match-cut; run in the folder that has `pages.json` and the page pictures |
| `engine/capture_articles.py urls.json "phrase"` | opens real article pages, finds the phrase in the headline, saves the page and the place of the phrase |
| `engine/words.py`, `engine/find_phrase.py` | word times of every clip; who says the phrase, and when |
| `engine/mix.py` | places sound samples on times |
| `engine/duck_sfx.py` | keeps effects under the voice while someone speaks |

Set your own paths once: copy `engine/local.example.json` to `engine/local.json` (sound library, project folder).
Needs Python 3.10+, `numpy opencv-python pillow scipy faster-whisper playwright`, and ffmpeg. The encoder is NVIDIA NVENC; without such a card change `h264_nvenc` in `engine/look.py` to `libx264` and take out its `-preset`, `-rc` options.

## Examples
| File | Shows |
|---|---|
| `examples/name_montage.py` | one name, 15 voices, cuts from .80 s to .26 s, then a wall of all of them |
| `examples/claim_then_proof.py` | news low under the line, then at full volume with a red-ink word |
| `examples/newspaper_cfg.json` | timing of the newspaper match-cut |
| `examples/glitch_word.py` | a word that arrives as a signal fault |
| `examples/fast_recap.py` | 33 shots in 4.6 s, TV switches off, one quiet line |
| `examples/tv_room/` | the investigation room in three.js |
| `examples/race_on_a_timeline/` | a road that is an editing timeline, dolly zoom, three sound layers |

The examples are working code from a real film with the clip tables emptied. Put your own clips in the table on top. Sample names such as `Cinematic Hit 3.mp3` are parts of file names in the sound library; change them to yours.

## Checks before sending
- Transcribe the finished file: the words that should be heard are there, none twice.
- Black and frozen frames: none. Loudness about -13 to -14.5 LUFS, peak at or under -1 dBFS.
- A sheet of frames: captions off burned-in text, faces clean (no red patches), names spelled right, nothing on the face, nothing cut at the edge.
- The 3 frames on both sides of every cut: no left-over text, no half scene.
- Every highlight, every big word and every camera move has its sound.
- If a scene was taken out: no flash of it left in the trailer part.
- Every headline and clip is real and in the sources list.
- Say what was not checked (for example: not heard by ear).
