# Real clips and articles

1. Search YouTube with yt-dlp (`ytsearch30:`), many wordings, in both languages. Save ids.
2. Get audio only, transcribe, find the phrase with word times: `engine/words.py`, `engine/find_phrase.py`. Subtitles are often wrong about names and numbers.
3. Download only the seconds needed, about 1 s before and after. If `--download-sections` fails, take the whole file and cut it with ffmpeg.
4. Transcribe the **cut clip itself**. Word edges come from that file, not from the long one.
5. Look at a sheet: where is the face, are there burned-in captions, is there a clip inside a clip. Crop so your caption never sits on someone else's text.
6. Name on screen = the channel or the programme shown in the picture. If a clip was re-used by another channel, name the original.
7. Quotes are translated by meaning. Never sharpen them.
8. Count honestly: say the real number of people found.
9. Clips that fade in from black give a dark flash on a cut: start on the first full frame.
10. Keep a list: file, link, seconds, who, where it is used.

Articles: `engine/capture_articles.py`. Many sites block automated visits (403): skip them. The phrase must stand on one line; the script tries other window widths. Only use the headline as it is on the page. Do not generate newspapers with an image model: letters break and the articles are not real.

Generated shots (when a real one cannot exist): look at all four corners at full size; look at the last 2 seconds, start/end-frame models cheat there to reach the end frame; check for objects that were not asked for.

A clip name that begins with "-" needs "./" in front of the path.
