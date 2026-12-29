# TV room (three.js)

`room.html` is the page the film was rendered from. It needs, next to it:
- `lib/` three.js with GLTFLoader (see the import map on top of the page)
- `m/<name>/<name>.gltf` models from Poly Haven (CC0); the names are in the page: Television_01, metal_office_desk, hanging_industrial_lamp, desk_lamp_arm_01, vintage_flashlight and others
- `t/` wood, plaster and cork textures (Poly Haven, CC0)
- `b/` your board pictures: people, article cut-outs, charts, title paper
- `tvc/<set>/00000.jpg ...` pictures for the glass from `engine/old_tv.py`, with `meta.json` ({"f":[{"s":shot,"q":frame in shot,"n":frames in shot,"c":[r,g,b average]}], "line":0})
- `flick.json` seconds at which lamp and torch flicker; the sound reads the same file

Render it frame by frame in headless Chrome with the real GPU. Take stills first.
