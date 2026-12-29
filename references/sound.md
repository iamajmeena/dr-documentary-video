# Sound like a film: three layers, each its own WAV

Three questions for every cue: what is on screen, what is the one thing that matters, what should the viewer feel?

| Layer | What | Level against the voice |
|---|---|---|
| Object | what is on screen must be heard: engine, tyres, skid, debris | about -6 dB, pulled down while someone speaks |
| Foley | each action: paper lands on a cut, press camera, marker, printer for numbers, glass when something bursts | about -7 dB |
| Score | drone, riser into the turn, one hit on the turn, then quiet | about -8 dB |

Under speech the sum of effects stays 7-10 dB below the voice (`engine/duck_sfx.py`: lower all, then pull loud stretches down only while someone speaks). Music sits at voice -18 dB.

- Real samples only, one hand-picked file per moment, one sound world per film.
- **Fast montage:** one LONG riser from the moment the cuts speed up, not in the last half second. The music climbs with it, it peaks on the last word, 2-4 frames of nothing, one big low impact with a tail. Check: riser + music go up steadily; the impact is the loudest sound of the passage. A 0.5 s riser at -10 dB was not noticed.
- **Every highlight:** marker sound as long as the drawing, impact on the key words. One silent highlight among many was noticed at once.
- **Text:** two dry clicks of 10-13 ms on the flicker frames. Pitched UI sounds in a row become a silly tune.
- A negative word gets an impact and a crack, not a plain whoosh. Growth gets rising tones, a riser and a positive hit.
- Every borrowed clip ends on its own low blow; the last word gets riser, blow, glass and sub drop.
- Sounds in a fast run get softer (-5 dB) or they become noise.
- Engines: low-pass at about 2.6 kHz; tyre and exhaust hiss reads as noise.
- Phones do not play pure sub: every boom and whoosh needs energy above 150 Hz.
- Dip the music about 0.3 s before a big word. Silence before the hit makes the hit bigger.
- Music runs on over cuts. It is laid as one piece again after every change of the timeline; dips move with their hits.
- The voice has one level over the whole film: level each line to the same RMS, then one limiter. No one-pass loudnorm on short films. Where the host leans off the microphone lift first, then level.
- Voice + effects can pass 0 dBFS at the big impacts: the final render needs a limiter.
