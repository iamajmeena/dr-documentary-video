# Investigation room with a CRT TV

Borrowed clips play on an old TV that stands in a real, lit 3D room. Behind it hangs the film's own research. Page: `examples/tv_room/room.html` (three.js). Tape look for the glass: `engine/old_tv.py`.

## Light, step by step
1. Dark first. Only small pools of light; corners and the desk front stay nearly black.
2. **Window on one side, warm lamp on the other.** Cyan night against a warm lamp gives depth.
3. Night window: dim, bright in the middle and dark at the edges, blurred branches outside, slats a little out of focus. Its shadow on the board is wide and soft.
4. **Black pendant over the board**, warm white, a hot spot on the title paper that falls off to the sides. A tube light spreads evenly and does not read on the board.
5. A torch lying on the desk flickers. Small click, small buzz, on the same frames (`flick.json` feeds picture and sound).
6. Haze: 14 thin sheets of drifting smoke at different depths. When the black turns grey it is too much. It fades out when the camera is close to the glass.

## What looked fake, and the fix
| Note | Cause | Fix |
|---|---|---|
| lights flat | everything lit the same | fewer sources, faster fall-off, more contrast |
| window light too sharp | razor edges, one flat brightness | soft blind drawn in a shader, large light source for the shadow |
| red web fake, not spread | two starbursts, glowing lines | about 105 links from pin to pin, neighbours plus long ones across, matte twisted yarn, different slack, loops on the pins, loose tails, shadows |
| light does not fall on the board | tube shone to the front | the lamp hangs in front of the board and points down along it |

- 24 jittered samples per frame give blur and soft shadows; a glow round a lamp needs about 140 or it shows steps.
- Thin shiny metal needs roughness 0.5+, else it leaves lines.
- Join to the next film by flying into a TV that already shows its first frame.
- He who approves the hook approves it as it is: put the new idea into the part that was named, do not rebuild the rest.

Order of work: stills, a yes or notes, then render. While it renders: sound, captions, notes. If the look changes during a render, stop it at once and send a new still.
