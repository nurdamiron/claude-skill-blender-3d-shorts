---
name: blender-3d-shorts
description: Make cinematic 3D animated YouTube Shorts, TikTok and Instagram Reels in Blender (headless bpy) with a Roblox-style blocky cast - style bible, shot grammar, character acting, real sound design, physics and QA gates, fast Eevee render pipeline. Use for "3D animated short", "Blender shorts pipeline", "Roblox style animation", "survival explainer short", "what if animation", "why does my 3D video look cheap", "check my short against competitors".
---

# blender-3d-shorts

A quality standard plus tools for vertical (9:16) 3D animated explainers and story Shorts made in Blender 5.x from Python.
It decides **what good looks like** and **blocks** work that does not meet it. Numbers come from frame-by-frame teardowns of top-performing channels (see `SHOT-GRAMMAR.md`).

Files in this skill:
- `STYLE-BIBLE.md` - the standard: look, shot grammar, action = narration, sound, physics, speed, gates.
- `SHOT-GRAMMAR.md` - measured editing grammar of 3 benchmark formats (3D cinema, 2D cartoon, 3D explainer).
- `tools/` - `cine.py` (cinematic character look), `faces.py` (swappable expression decals), `grade.py` (film grade compositor), `quality.py` (render presets), `physics_check.py` (plausibility gate), `qa_compare.py` (finished video vs benchmark), `gpu_lock.py` (one GPU job at a time).

## Workflow per episode
1. **Shot list first** (`shots.md`): per shot size / angle / lens / camera move / transition / beat / voice line / **character action that shows the line** / **sound of that action** / caption / graphic. Check against STYLE-BIBLE section 3 (average shot <= 2.5 s, size mix, reaction after every action beat, hook in 2 s, cutaway every 8-10 s, gag every 6-10 s). Every voice line needs a visible action; every action needs its sound.
2. **Look**: run `cine.restyle_char(ch)` on every character (many CC0 character packs ship UNLIT emission materials - the #1 reason 3D shorts look cheap), `cine.add_faces(ch)`, `cine.reflection_world` + `cine.tame_metal` for metal interiors, `cine.grade()`. Keep volume density <= 0.001 indoors in Cycles. No emissive specks indoors.
3. **Physics gate**: `physics_check.run(chars, update, duration)` must print `RESULT: PASS` (feet on floor, no interpenetration, no teleports). No render needed.
4. **Draft gate (low load)**: one Blender job at a time (`gpu_lock.py`), Eevee, 540x960, 32 samples, only 3 frames (hook, close reaction, wide), each next to a benchmark frame.
5. **Sound**: real recordings only (CC0: Freesound, Kenney, Sonniss GDC): room tone, foley on every contact, an event sound on every action at the exact frame, pan by screen x, -14 LUFS stereo.
6. **Final render** after the gates: Eevee, 24 fps, 720x1280 upscaled to 1080x1920, rendered per shot.
7. **QA gate**: `python tools/qa_compare.py final.mp4 --ref benchmark.mp4` must print `RESULT: PASS` (cuts, longest shot, loudness, true peak, stereo), plus one contact sheet compared by eye.

## Analysing a reference video
Download for analysis only (never reuse footage). Measure with `qa_compare.py`; cut detection threshold 0.25, use 0.08 when shots share colours. Build contact sheets (ffmpeg `fps=1/2,tile`), take a frame at each cut and fps=4 strips for motion. Write a shot table: size, angle, lens, move, transition, reaction, beat. Mark what you saw vs inferred.

## Hard rules
- One world: blocky characters with real lit materials in a believable lit set. Never mix a photoreal set with unlit flat characters and pixel faces.
- Action = narration, sound = action.
- Captions never cover a face; keep the bottom 20% and right 15% clear (platform UI).
- Safety/how-to advice only from official sources you actually opened.
