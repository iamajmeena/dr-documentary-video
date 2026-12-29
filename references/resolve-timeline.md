# Working in the creator's DaVinci Resolve timeline

## Order
1. **While he is cutting, write nothing.** Read only. New pieces are separate files and go in when he says he is done.
2. Backup first: export the project (`ProjectManager.ExportProject`) and save a list of every item on every track (name, start, end, source start).
3. Before each write read the timeline again and compare it with the last list. Different = he changed something; look at it first.
4. Same timeline, no new one. After the write read everything back, compare with the plan, check node counts, then save.

## His camera lies under everything
The camera stays on V1, in sync, under every full-screen graphic. He can open a gap and be seen.

## After his cuts
- Compare the two lists: what went, what moved.
- Look at the 3 frames on both sides of every cut. Left-over text, half a scene, one flash of the next picture: replace just those frames on V3.
- An empty stretch in the graphics is a question. If the words there changed, the line needs its own new animation.
- Lay the music again as one piece; check for holes and jumps.

## Taking time out of the middle without losing the grade
Tested with the scripting API on a duplicate timeline first:
```python
# 1. lift the pieces that will be laid again (no ripple)
tl.DeleteClips(old_items, False)
# 2. one filler clip on V1, exactly as long as the time that leaves, ending where the untouched part begins
f = pool.AppendToTimeline([dict(mediaPoolItem=clip, startFrame=1000, endFrame=1000 + n,
        mediaType=1, trackIndex=1, recordFrame=t0 + first_untouched - n)])
# 3. ripple delete the filler: every track moves left together, grades stay
tl.DeleteClips(f, True)
# 4. lay the new pieces, copy the grade from a duplicate made before step 1
old_item.CopyGrades([new_item])
```
Then compare all tracks with the plan and remove the duplicate.

## Traps
- `ReplaceClip` can reset the source start of a cut piece: compare source frames after it.
- `AppendToTimeline` can start a piece one source frame early; for WAV `GetSourceStartFrame` rounds down, trust `GetSourceStartTime`.
- `endFrame` is exclusive: start + length.
- Some Python versions crash on `import DaVinciResolveScript`; try a newer one.
- Never name a script `inspect.py`: it hides Python's own module.

## Speed
- Never render finished pieces again; replace only what changed.
- On a 6 GB card with Resolve open use at most 2-3 GPU decoders: read on the CPU, encode with NVENC.
- Drawing in WebGL on the GPU was about ten times faster than drawing frames on the CPU.
- ffmpeg that stops half way without a message: encode in pieces of 50 frames and repeat the failed one (`writer` in `engine/look.py`).
