# DR- Documentary video

A Claude Code skill by Ajay K Meena. It turns a talking video into a documentary-style edit: **say it, then let the world prove it.**

| | |
|---|---|
| ![](media/calendar.gif) | ![](media/fear.gif) |
| Time as an object, then into the TV of the next scene | A word that cracks and gets crossed out |
| ![](media/graph.gif) | ![](media/problems_hidden.gif) |
| "From here to here": 30 days become a graph | Five problems turn into five answers, names stay hidden |
| ![](media/window.gif) | ![](media/versus.gif) |
| The thing in use instead of an icon | Two cards that turn on each spoken pair |
| ![](media/race.gif) | ![](media/side_text.gif) |
| The road is an editing timeline | Side text at eye height, the frame moves closer |
| ![](media/glitch.gif) | ![](media/resolutions.gif) |
| The word AI arrives as a signal fault | New words, new scene |

## What is inside
- **[SKILL.md](SKILL.md)** the workflow and the rules that always apply
- **[references/](references/)** structure and shortening a hook, effects per line, type and light, sound, sourcing real clips, the investigation room, working in a DaVinci Resolve timeline, and a [case study](references/case-study.md) of what was rejected and what fixed it
- **[engine/](engine/)** print look, old TV, newspaper match-cut, article capture, word search, sound mixer
- **[examples/](examples/)** working code from a real film
- **[LEARNINGS.md](LEARNINGS.md)** lessons, note by note

## Install
```
git clone https://github.com/iamajmeena/dr-documentary-video ~/.claude/skills/dr-documentary-video
pip install numpy opencv-python pillow scipy faster-whisper playwright
```
Copy `engine/local.example.json` to `engine/local.json` and set your sound library. ffmpeg must be installed. Then tell Claude Code: "make this a DR documentary video".

Sounds, music and borrowed clips are not in this repo. Fonts: Playfair Display and Montserrat, SIL Open Font License (texts in `engine/`).
