<p align="center"><img src="docs/brand/logo-512.png" width="140" alt="3D Shorts Kit logo"></p>

<p align="center">
  <a href="https://github.com/nurdamiron/claude-skill-blender-3d-shorts/stargazers"><img src="https://img.shields.io/github/stars/nurdamiron/claude-skill-blender-3d-shorts?style=for-the-badge&logo=github&color=FFC42E&labelColor=15181d" alt="GitHub stars"></a>
  <a href="https://github.com/nurdamiron/claude-skill-blender-3d-shorts/commits/main"><img src="https://img.shields.io/github/last-commit/nurdamiron/claude-skill-blender-3d-shorts?style=for-the-badge&color=3fb950&labelColor=15181d" alt="Last commit"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/nurdamiron/claude-skill-blender-3d-shorts?style=for-the-badge&color=58a6ff&labelColor=15181d" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Blender-5.x-E87D0D?style=for-the-badge&logo=blender&logoColor=white&labelColor=15181d" alt="Blender 5.x">
  <img src="https://img.shields.io/badge/Claude%20Code-skill-D97757?style=for-the-badge&labelColor=15181d" alt="Claude Code skill">
  <img src="https://img.shields.io/badge/Codex-AGENTS.md-10a37f?style=for-the-badge&labelColor=15181d" alt="Codex AGENTS.md">
</p>
<p align="center">
  <a href="https://github.com/sponsors/nurdamiron"><img src="https://img.shields.io/badge/Sponsor-%E2%9D%A4-ea4aaa?style=for-the-badge&logo=githubsponsors&labelColor=15181d" alt="Sponsor"></a>
  <a href="https://ko-fi.com/nurdamiron"><img src="https://img.shields.io/badge/Ko--fi-support-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white&labelColor=15181d" alt="Ko-fi"></a>
  <a href="https://ko-fi.com/s/8b5142798c"><img src="https://img.shields.io/badge/Get-the%20full%20kit-FFC42E?style=for-the-badge&labelColor=15181d" alt="Full kit"></a>
  <a href="https://github.com/nurdamiron/claude-skill-blender-3d-shorts/issues"><img src="https://img.shields.io/github/issues/nurdamiron/claude-skill-blender-3d-shorts?style=for-the-badge&labelColor=15181d" alt="Issues"></a>
</p>

# Blender 3D Shorts Skill for Claude Code: cinematic Roblox-style animated YouTube Shorts, TikTok & Reels

**A free, open-source Claude Code skill (agent skill) and Python toolkit that turns Blender into a pipeline for cinematic 3D animated vertical videos**: YouTube Shorts, TikTok and Instagram Reels with a blocky Roblox-style cast. It covers a measured style bible, shot grammar taken from top-performing channels, character acting rules, realistic sound design, physics checks and automatic QA gates. A fast Eevee render pipeline keeps renders cheap.

![Before / after: flat unlit characters vs the cinematic look](docs/images/before-after-cinematic-look.png)

*Left: a typical "cheap" 3D short (unlit characters, pixel faces, floating specks). Right: the same scene after `cine.py`: lit fabric and plastic materials, bevelled blocks, smooth expression decals, film grade.*

## How the pipeline works
```mermaid
flowchart LR
  A[Topic + official source] --> B[Script + voice timings]
  B --> C[Shot list: action + sound per line]
  C --> D[Scene: cine.py look]
  D --> E{physics_check}
  E -- FAIL --> D
  E -- PASS --> F[Draft: 3 frames, Eevee]
  F --> G[Final render per shot]
  G --> H[Real-recording sound mix]
  H --> I{qa_compare}
  I -- FAIL --> C
  I -- PASS --> J[Publish]
```

## Why 3D animated Shorts look cheap, and how this fixes it
Measured on top-performing animated channels (3D Roblox cinema, 2D Roblox cartoons, 3D survival explainers) versus a typical self-made Short:

| Problem | Typical DIY Short | Winners | What this skill does |
|---|---|---|---|
| Characters | unlit emission materials, look like stickers | lit, real materials | `cine.restyle_char` rebuilds lit Principled materials (fabric + plastic) |
| Mixed styles | photoreal set + flat blocks + pixel faces | one coherent world | "one world rule" + smooth vector faces |
| Pacing | a cut every 4.6 s | a cut every 1.7-2.3 s | shot grammar with numbers and gates |
| Acting | frozen poses, captions do the talking | every line is shown as an action | "action = narration" rule in the shot list |
| Sound | synthesised beeps, mono | real recordings, stereo, -14 LUFS | "sound = action" rule + QA gate |
| Physics | floating feet, characters intersect | grounded, solid, weighty | `physics_check.py` gate |
| Render cost | Cycles ~80 min per 32 s draft | — | Eevee draft ~13 min (~6x faster) |

## Frames from a 32-second Short made with this pipeline
![Contact sheet: 8 frames from the elevator safety Short](docs/images/contact-sheet.jpg)

| | | | |
|---|---|---|---|
| ![frame 1](docs/images/frame-01_t1.jpg) | ![frame 3](docs/images/frame-03_t9.jpg) | ![frame 5](docs/images/frame-05_t17.jpg) | ![frame 7](docs/images/frame-07_t25.jpg) |

Cycles vs Eevee with the same materials (Eevee is used by default):
![Cycles vs Eevee](docs/images/cycles-vs-eevee.png)

## What's inside
```
skills/blender-3d-shorts/
  SKILL.md          # the Claude Code skill: workflow + hard rules
  STYLE-BIBLE.md    # the standard: look, shot grammar, graphics, sound, physics, speed, gates
  SHOT-GRAMMAR.md   # frame-by-frame teardown of 3 benchmark formats (shot sizes, reactions, reveals, hooks)
  tools/
    cine.py           # cinematic look for blocky characters: lit materials, bevels, faces, metal, grade
    faces.py          # swappable expression decals (base mounting / API)
    grade.py          # film grade compositor for Blender 5.x (bloom, contrast, vignette, depth haze)
    quality.py        # Eevee / Eevee HQ / Cycles render presets
    physics_check.py  # plausibility gate: feet contact, interpenetration, teleports (no render)
    qa_compare.py     # finished video vs benchmark: cuts, longest shot, LUFS, true peak, stereo + contact sheets
    gpu_lock.py       # one GPU job at a time across parallel agents
```

## Install (Claude Code)
```bash
git clone https://github.com/nurdamiron/claude-skill-blender-3d-shorts.git
cp -r claude-skill-blender-3d-shorts/skills/blender-3d-shorts ~/.claude/skills/
```
Then ask Claude Code: *"make a 3D animated short about ..."*, *"why does my 3D video look cheap?"* or *"check my short against the benchmark"*. The skill loads automatically.

Requirements: Blender 5.x (tested 5.2 LTS, headless `blender -b -P script.py`), Python 3, ffmpeg/ffprobe on PATH. Optional: yt-dlp for analysing reference videos.

## Use the tools without Claude
```python
# inside your Blender scene script
import cine, physics_check
cine.restyle_char(character, skin=(0.58, 0.24, 0.09))   # lit fabric/plastic, bevels, plain face front
faces = cine.add_faces(character); faces.set("panic")    # neutral, panic, shout, calm, relief, smug, worry
cine.grade()                                             # film look compositor
physics_check.run(characters, update, duration=32.0)    # prints RESULT: PASS / FAIL
```
A character object needs `.name`, `.holder` (root object) and `.parts` (dict: `head`, `torso`, `arm-left`, `arm-right`, `leg-left`, `leg-right` -> Blender objects). The [Kenney Blocky Characters](https://kenney.nl/) (CC0) work as they are.

```bash
python tools/qa_compare.py my_short.mp4 --ref benchmark.mp4 --out qa/
# file  dur  sec/cut  longest  LUFS  LRA  TP  side  gates ...  RESULT: PASS | FAIL
```

## The rules in short
- **Shot grammar:** average shot <= 2.5 s, 25-35% close-ups on 50-85 mm with shallow depth of field, a reaction after every action beat, a hook in 2 s, a cutaway every 8-10 s, a gag every 6-10 s.
- **Action = narration:** every voice line is shown as a character action in the same seconds.
- **Sound = action:** every action has a real recorded sound on the exact frame, plus room tone, foley, stereo pan and -14 LUFS.
- **Physics:** grounded feet, solid bodies, accelerating falls, impacts with debris and sound.
- **Speed:** Eevee, 24 fps, 720p plus upscale, render per shot, one contact sheet instead of many test stills.

## FAQ
**Is this for AI video generators?** No. It is a deterministic Blender + Python pipeline, so you control every frame, it is reproducible, and the render cost is near zero.

**Can I use it without Roblox assets?** Yes. It uses generic blocky characters (CC0 Kenney / Quaternius). No Roblox assets or trademarks are included or required.

**Does it work for 2D or other styles?** The shot grammar, sound, physics and QA gates are style-independent. Only `cine.py` is specific to blocky 3D characters.

## Star history
<a href="https://star-history.com/#nurdamiron/claude-skill-blender-3d-shorts&Date"><img src="https://api.star-history.com/svg?repos=nurdamiron/claude-skill-blender-3d-shorts&type=Date&theme=dark" alt="Star history chart" width="600"></a>

## Support
If this skill saved you time, you can support further work (more set kits, animation library, sound packs):
- GitHub Sponsors: https://github.com/sponsors/nurdamiron
- Ko-fi: https://ko-fi.com/nurdamiron

A star on the repo helps other creators find it too.

**Full 3D Shorts Kit** (niche finder, 10 lessons, production scripts, sound guide, CLAUDE.md + AGENTS.md for Codex, brand kit): https://ko-fi.com/s/8b5142798c

## License
MIT for code and docs. Example frames are renders of CC0 assets (Kenney). Competitor videos were analysed for measurements only; none of their footage is included.

Keywords: Claude Code skill, agent skills, Blender Python, bpy, headless Blender, YouTube Shorts automation, 3D animation pipeline, Roblox style animation, Instagram Reels, TikTok, animated explainer, survival shorts, what if animation, Eevee, Cycles, shot list, cinematography, sound design, video QA.
