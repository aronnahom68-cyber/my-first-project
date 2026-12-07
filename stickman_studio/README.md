# Stickman Studio - HOLLOWLIGHT (Stick League, Episode 1)

A fully procedural, original 3D-rig stickman fight film: **`hollowlight_ep1.mp4`** (57 s, 1080p30, stereo).

**Story** - The city of Lumen runs on one Beacon Core. Volt (blue, the Keeper) guards it; Ember (red, his old sparring partner) wants it
shut off because it burns the city's dreams to keep the lights on. Neither is wrong. The Core shatters between their fists, the city
goes dark, and the film ends on the handshake from the flashback, answered.

## Layout
- `engine/core.js` - 3D skeleton, 2-bone IK, pose-to-pose keys + easing, gait from distance travelled, verlet scarf, hit solver (`solveD`)
- `engine/moves.js` - move library (jab/cross/hook/upper/roundhouse/knee/sweep/block/slip/duck, hit reactions, fly/lie/getUp, grabs); every move = anticipation -> strike -> hold -> follow-through -> recovery
- `engine/camera.js` - cinematic shot list with hard cuts, orbit/dolly keys, shake and FOV kick on impacts
- `engine/env.js`, `engine/fx.js`, `engine/chardraw.js` - rooftop city, destructible tank, blackout wave, neon glow rendering, impact frames, sparks, rings, embers
- `engine/analyze.js` - derives footsteps / whooshes / landings from the animation so audio stays in sync
- `story/ep1.js` - lore, choreography, shots, titles, environment script
- `scene.html` - playable page (open in a browser; space = pause, arrows = scrub)
- `tools/render.js` (frames) -> `tools/events.js` + `audio.py` (synced synth soundtrack) -> ffmpeg

## Rebuild
```
node tools/events.js && python3 audio.py
node tools/render.js frames 30 4
ffmpeg -framerate 30 -i frames/f%05d.jpg -i soundtrack.wav -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -shortest hollowlight_ep1.mp4
```
