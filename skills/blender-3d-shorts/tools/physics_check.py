# -*- coding: utf-8 -*-
"""physics_check.py - cheap physical-plausibility gate for a scene (no rendering). Call from a scene script:
    import physics_check as PC; PC.run(chars, update, dur, floor_z=0.0)      (scene `--mode physics`)
chars: character objects with .name, .holder (root object) and .parts{"torso","leg-left","leg-right",...}; update(t) poses the whole scene at time t.
Checks every 0.2 s (STYLE-BIBLE section 7):
  FEET   lowest foot of a standing character within +-3 cm of the floor (floating / sinking)
  OVERLAP two characters' body boxes (torso+legs, shrunk 10%) intersect -> interpenetration
  POP    a character moves > 0.6 m between samples (teleport / bad key) unless it is a cut
Prints one line per problem and a summary; returns the problem list. Exit status is the caller's business."""
import bpy
from mathutils import Vector

BODY = ("torso", "leg-left", "leg-right")
FEET = ("leg-left", "leg-right")


def _box(ch, parts, shrink=0.1):
    objs = [ch.parts[k] for k in parts if k in ch.parts and ch.parts[k].type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    if not pts:
        return None
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    pad = (hi - lo) * shrink / 2
    return lo + pad, hi - pad


def _overlap(a, b):
    return all(a[0][i] < b[1][i] and b[0][i] < a[1][i] for i in range(3))


def run(chars, update, dur, floor_z=0.0, step=0.2, cuts=(), airborne=lambda ch, t: False, tol=0.03):
    probs, last = [], {}
    t = 0.0
    while t <= dur + 1e-6:
        update(t)
        bpy.context.view_layer.update()
        boxes = {}
        for ch in chars:
            if ch.holder.hide_render if hasattr(ch.holder, "hide_render") else False:
                continue
            feet = _box(ch, FEET, 0.0)
            if feet and not airborne(ch, t):
                dz = feet[0].z - floor_z
                if abs(dz) > tol:
                    probs.append((t, "FEET", ch.name, "%+.2f m %s" % (dz, "floating" if dz > 0 else "sinking")))
            boxes[ch.name] = _box(ch, BODY)
            p = ch.holder.matrix_world.translation.copy()
            if ch.name in last and (p - last[ch.name]).length > 0.6 and not any(abs(t - c) < step for c in cuts):
                probs.append((t, "POP", ch.name, "jumped %.2f m" % (p - last[ch.name]).length))
            last[ch.name] = p
        names = [n for n in boxes if boxes[n]]
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if _overlap(boxes[a], boxes[b]):
                    probs.append((t, "OVERLAP", a + "+" + b, "bodies intersect"))
        t = round(t + step, 4)
    for p in probs:
        print("[physics] t=%5.1f %-7s %-12s %s" % p)
    kinds = {}
    for p in probs:
        kinds[p[1]] = kinds.get(p[1], 0) + 1
    print("[physics] RESULT:", "PASS" if not probs else "FAIL " + ", ".join("%s x%d" % kv for kv in kinds.items()))
    return probs
