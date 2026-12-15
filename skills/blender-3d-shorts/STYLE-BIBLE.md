# STYLE BIBLE - cinematic 3D animated Shorts (Roblox-style cast) in Blender

Target look: **3D "Roblox cinema"** (blocky R6-proportion characters with real materials in believable lit sets) plus the explainer devices of top 3D survival-explainer channels. Numbers below are measured on winning videos (`SHOT-GRAMMAR.md`); change them only with new measurements.

## 1. One world rule
Everything in a frame belongs to the same world. The classic failure: photoreal set + unlit flat characters + pixel-art faces = three worlds in one frame, reads as cheap.

## 2. Look
| Item | Standard | Tool |
|---|---|---|
| Engine | Eevee (`eevee_hq`, 32 spl) by default; Cycles GPU + OIDN only when needed | `quality.py` |
| Characters | lit Principled materials (never unlit emission), clothes = fabric (rough 0.8, sheen 0.15, fine bump), head = toy plastic (rough 0.32, coat 0.35), bevelled block edges 9% | `cine.restyle_char` |
| Faces | smooth vector decals, 7 expressions (neutral, panic, shout, calm, relief, smug, worry), swap on a beat/cut, brows carry emotion | `cine.add_faces` |
| Light | one motivated key per location + cool rim + low fill; one colour temperature per location | — |
| Metal interiors | HDRI visible only to reflections; metallic <= 0.5 in enclosed sets | `cine.reflection_world`, `cine.tame_metal` |
| Haze | Cycles volume density <= 0.001 indoors (0.005 = milky veil) | — |
| Grade | contrast +0.12, saturation 0.92, vignette 0.38, bloom 0.30 | `cine.grade` / `grade.py` |
| Set dressing | never an empty box: props at 3 depths (a foreground object overlapping the frame edge, mid props, background detail), lived-in signs (stickers, scuffs, notices, wear), one practical light in frame | CC0 props (Poly Haven, Quaternius, Kenney) |
| Particles | no emissive specks indoors (they read as snow) | — |

## 3. Shot grammar (30-45 s Short)
| Rule | Number |
|---|---|
| Average shot length | <= 2.5 s (winners 1.7-2.3); no shot > 6 s |
| Shot-size mix | wide 30-45%, medium 30%, close-up/MCU 25-35%, >= 2 inserts |
| Close shots | 50-85 mm, f/1.8-2.8, background blurred; faces centred, frontal, eye level |
| Reactions | every action/danger beat gets a 0.6-1.5 s reaction close-up right before or after; the hero's reaction is last |
| Camera | 60-85% static; moves only when motivated (slow push on threat, dolly-back reveal, follow track); low angle only for threat/hero |
| Transitions | hard cuts; flash for CCTV/glitch; smash to black only for a chapter |
| Reveals | threat enters behind a character who faces away; over-the-shoulder with the foreground head at the BOTTOM of the 9:16 frame; character turns to camera; lights snap on |
| Hook 0-2 s | one wide frame with the hidden threat AND the person (cutaway / split view), a "You" label inside 1 s, problem title by 2-3 s, reversal by ~5 s |
| Mechanism | cutaway / cross-section / top-down diagram for anything hidden, every 8-10 s |
| Gags | one every 6-10 s (speech bubble, comic sound word, meme overlay, recurring cameo) |
| Inserts | object close-up right before the beat it motivates |
| Acting | clear poses held 0.5-1 s, anticipation before every action, body tilt 15-30 deg |
| **Action = narration** | every voice line is SHOWN as a character action in the same seconds ("press the button" -> hand reaches, presses, button lights) |
| **Fully animated** | nobody freezes: idle breathing / weight shift at minimum, full-body action on its beat, hands touch what they use, heads track the threat |
| Ending | 2-3 s twist or gag, then < 1 s final pose on the last caption word; no end card; last frame may match the first (loop) |

## 4. On-screen graphics (9:16)
| Element | Position / timing |
|---|---|
| Caption | one word at a time, 0.3-0.5 s, white bold + shadow, ~52% height (~70% on close-ups, never over a face) |
| Beat title | the instruction, top centre 12-14%, 1.5-3 s |
| Stat card | big yellow number + small white line, same top slot, one per 10-15 s, ~2 s |
| Leader labels | small white text + thin line next to the subject when first named |
| Bubbles, sound words, "!", dashed path, red arrow | beside the action, comic style |
| Safe zone | keep the bottom 20% and right 15% clear |

## 5. Sound: realistic and fitting the moment
| Layer | Standard |
|---|---|
| Room tone | always one bed per location (elevator hum, fridge, traffic, wind), -38..-32 dB RMS; never silent air |
| Foley | footsteps on every foot contact matched to the floor; cloth on big moves; touch sounds |
| **Sound = action** | every visible action has its own real recording at the exact frame (button click, palm on steel, strain creak, breath) |
| Space | pan by screen x (-0.8..0.8); distance = level + low-pass; small rooms short reflections; outdoors dry |
| Voice | dry, centred, presence 2-5 kHz, micro-pause before the key phrase; ducks beds 6-8 dB |
| Music | optional quiet ducked bed; not the quality lever (platforms add trending audio in-app) |
| Loudness | -14 LUFS integrated (-15..-13), true peak <= -1 dB, real stereo |
| Sources | CC0 recordings (Freesound CC0, Kenney, Sonniss GDC); synthesised sines as SFX = fail |

## 6. Physics
| Rule | Standard |
|---|---|
| Contact | feet on the floor within 3 cm when standing; hands touch what they hold |
| Solidity | no two bodies intersect; nothing passes through walls/doors/props |
| Continuity | no jump > 0.6 m between 0.2 s samples except at a cut |
| Weight | falls accelerate (g = 9.81); heavy landings bounce-settle + 2-4 frame camera shake |
| Cause and effect | every impact has debris/dust/sparks + sound on the same frame; doors ease out |
| Simulation | water/fire/smoke/cloth simulated (FLIP, Mantaflow, XPBD cloth) or CC0 VDB caches, never flat sprites in close shots |
| Scale | doors 2.0-2.1 m, ceilings 2.5-2.7 m, people 1.6-1.8 m, walk 1.4 m/s, run 4-6 m/s |

## 7. Speed and cost (quality-neutral defaults)
| Rule | Default |
|---|---|
| Engine | Eevee; Cycles ~5 s/frame vs Eevee ~0.5-1 s/frame on an RTX 5060 Ti class GPU |
| Frame rate | 24 fps |
| Resolution | render 720x1280, upscale to 1080x1920 |
| Render unit | per shot; a fix re-renders only that shot |
| Assets | sets and cast built once into a `.blend` library |
| Checks | scripts first (`qa_compare`, `physics_check`), one contact sheet at the end |
| Free quality | lens, DOF, composition, real SFX and grade cost no render time: never skip them |

## 8. Gates
Before a full render: shot list passes section 3 with action + sound columns; 3 draft stills next to a benchmark; one world rule holds (no unlit materials, no specks); captions off faces; `physics_check` PASS; sound plan uses real recordings; GPU free.
After assembly: `qa_compare.py` prints `RESULT: PASS` (sec/cut <= 3.0, longest shot <= 6.0, -15..-13 LUFS, true peak <= -1, stereo) and the contact sheet is checked next to the benchmark sheet.

## 9. Decisions log (keep yours here)
Record every approved / rejected look with a date, so the standard keeps your taste over time.
