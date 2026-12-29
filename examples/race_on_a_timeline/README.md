# Race on an editing timeline

A study, not a ready tool: it needs your own three shots (drone, front, rear) with cut-outs and clean backgrounds.
- `road_texture.py` draws the timeline that becomes the road: thumbnails as clips, real waveforms, ruler with timecode
- `timing.py` speed of road and camera on the spoken words, geometry, dolly zoom
- `picture_gpu.py` the same picture in one shader on the graphics card (about 11x faster)
- `three_sound_layers.py` object, foley and score, each levelled against the voice
