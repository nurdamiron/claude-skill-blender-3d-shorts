# -*- coding: utf-8 -*-
"""Swappable pixel faces for Kenney blocky characters (any character object with .name and .parts{"head","torso","arm-left","arm-right","leg-left","leg-right"} -> Blender objects).
add_faces(ch) -> Faces; Faces.set(expr) shows one expression (pure state, call per frame from the update fn).
Colours (skin, hair) are sampled from the character's own texture so any variant a..r works."""
import bpy
from mathutils import Vector
from collections import Counter

N = 16                      # face grid; drawn as pixel art, shown with nearest-neighbour filtering
EXPR = ("neutral", "panic", "shout", "calm", "relief", "smug", "worry")


def _grid():
    return [["s"] * N for _ in range(N)]


def _rect(g, x, y, w, h, c):
    for j in range(y, y + h):
        for i in range(x, x + w):
            if 0 <= i < N and 0 <= j < N:
                g[j][i] = c


def _draw(expr):
    g = _grid()
    _rect(g, 0, 0, N, 3, "h")                                        # hair band on the forehead
    L, R = 3, 10                                                     # left / right eye x
    if expr == "neutral":
        _rect(g, L, 6, 3, 1, "k"); _rect(g, R, 6, 3, 1, "k")          # brows
        _rect(g, L, 8, 2, 2, "k"); _rect(g, R + 1, 8, 2, 2, "k")      # eyes
        _rect(g, 6, 12, 4, 1, "k")
    elif expr == "panic":
        _rect(g, L, 4, 3, 1, "k"); _rect(g, R, 4, 3, 1, "k")
        _rect(g, L + 2, 5, 1, 1, "k"); _rect(g, R, 5, 1, 1, "k")      # inner brows up
        _rect(g, L - 1, 7, 4, 4, "w"); _rect(g, R, 7, 4, 4, "w")      # wide eyes
        _rect(g, L + 1, 9, 1, 1, "k"); _rect(g, R + 2, 9, 1, 1, "k")  # tiny pupils
        _rect(g, 6, 12, 4, 3, "k"); _rect(g, 7, 13, 2, 1, "r")        # open mouth
        _rect(g, 14, 6, 1, 2, "b"); _rect(g, 14, 8, 2, 2, "b")        # sweat drop
    elif expr == "shout":
        _rect(g, L, 4, 3, 1, "k"); _rect(g, R, 4, 3, 1, "k")
        _rect(g, L - 1, 6, 4, 4, "w"); _rect(g, R, 6, 4, 4, "w")
        _rect(g, L + 1, 8, 2, 2, "k"); _rect(g, R + 1, 8, 2, 2, "k")
        _rect(g, 4, 11, 8, 4, "k"); _rect(g, 5, 13, 6, 2, "r")         # wide open shout
    elif expr == "calm":
        _rect(g, L, 6, 3, 1, "k"); _rect(g, R, 6, 3, 1, "k")
        _rect(g, L, 8, 3, 1, "k"); _rect(g, R, 8, 3, 1, "k")          # relaxed half-closed eyes
        _rect(g, 5, 12, 6, 1, "k"); _rect(g, 4, 11, 1, 1, "k"); _rect(g, 11, 11, 1, 1, "k")  # soft smile
    elif expr == "relief":
        _rect(g, L, 6, 3, 1, "k"); _rect(g, R, 6, 3, 1, "k")
        for x0 in (L, R):                                              # happy arcs ^ ^
            _rect(g, x0, 9, 1, 1, "k"); _rect(g, x0 + 1, 8, 1, 1, "k"); _rect(g, x0 + 2, 9, 1, 1, "k")
        _rect(g, 4, 11, 8, 1, "k"); _rect(g, 5, 12, 6, 2, "k"); _rect(g, 6, 13, 4, 1, "w")  # big smile
        _rect(g, 2, 10, 2, 1, "r"); _rect(g, 12, 10, 2, 1, "r")        # blush
    elif expr == "smug":
        _rect(g, L, 5, 3, 1, "k"); _rect(g, R, 6, 3, 1, "k")          # one brow raised
        _rect(g, L, 8, 3, 1, "k"); _rect(g, R, 8, 3, 1, "k")
        _rect(g, 6, 12, 4, 1, "k"); _rect(g, 10, 11, 2, 1, "k")        # smirk
    elif expr == "worry":
        _rect(g, L + 1, 5, 2, 1, "k"); _rect(g, L + 2, 4, 1, 1, "k")
        _rect(g, R, 5, 2, 1, "k"); _rect(g, R, 4, 1, 1, "k")
        _rect(g, L, 8, 3, 3, "w"); _rect(g, R, 8, 3, 3, "w")
        _rect(g, L + 1, 9, 1, 2, "k"); _rect(g, R + 1, 9, 1, 2, "k")
        _rect(g, 5, 12, 6, 1, "k"); _rect(g, 4, 13, 1, 1, "k"); _rect(g, 11, 13, 1, 1, "k")  # frown
    return g


def _mode(vals):
    return Counter(vals).most_common(1)[0][0]


def sample_colors(ch):
    """(skin, hair) RGB from the head front face of the character texture."""
    head = ch.parts["head"]
    me = head.data
    mw = head.matrix_world.to_3x3()
    poly = min(me.polygons, key=lambda p: (mw @ p.normal).y)
    uv = me.uv_layers.active.data
    zs = [(head.matrix_world @ me.vertices[me.loops[li].vertex_index].co).z for li in poly.loop_indices]
    mat = head.material_slots[0].material
    img = next(n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    px = list(img.pixels)
    pts = [(uv[li].uv[0], uv[li].uv[1], z) for li, z in zip(poly.loop_indices, zs)]
    u0, u1 = min(p[0] for p in pts), max(p[0] for p in pts)
    v_top = max(pts, key=lambda p: p[2])[1]
    v_bot = min(pts, key=lambda p: p[2])[1]

    def col(u, v):
        x, y = min(w - 1, max(0, int(u * w))), min(h - 1, max(0, int(v * h)))
        i = (y * w + x) * 4
        return tuple(round(px[i + k], 2) for k in range(3))

    def region(f0, f1):
        out = []
        for f in (f0 + (f1 - f0) * t / 5 for t in range(6)):
            v = v_top + (v_bot - v_top) * f
            for k in range(6):
                out.append(col(u0 + (u1 - u0) * (0.1 + 0.8 * k / 5), v))
        return out
    return _mode(region(0.62, 0.95)), _mode(region(0.02, 0.12))


class Faces:
    def __init__(self, ch, skin, hair):
        self.ch, self.planes = ch, {}
        head = ch.parts["head"]
        pal = {"s": skin, "h": hair, "k": (0.07, 0.06, 0.07), "w": (0.97, 0.97, 0.97), "r": (0.85, 0.22, 0.25), "b": (0.35, 0.72, 1.0)}
        for e in EXPR:
            g = _draw(e)
            im = bpy.data.images.new("%s_face_%s" % (ch.name, e), N, N, alpha=False)
            buf = []
            for j in range(N - 1, -1, -1):                              # image row 0 = bottom
                for i in range(N):
                    buf.extend((*pal[g[j][i]], 1.0))
            im.pixels = buf
            im.pack()
            m = bpy.data.materials.new("%s_face_%s" % (ch.name, e))
            m.use_nodes = True
            nt = m.node_tree
            b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image, t.interpolation = im, "Closest"
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = 0.5
            bpy.ops.mesh.primitive_plane_add(size=1.0)
            p = bpy.context.active_object
            p.name = "%s_face_%s" % (ch.name, e)
            p.data.materials.append(m)
            self.planes[e] = p
        self._mount(head)
        self.set("neutral")

    def _mount(self, head):
        bpy.context.view_layer.update()
        pts = [head.matrix_world @ Vector(c) for c in head.bound_box]
        xs, ys, zs = [q.x for q in pts], [q.y for q in pts], [q.z for q in pts]
        cx, cz, wd, ht, yf = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2, max(xs) - min(xs), max(zs) - min(zs), min(ys)
        for p in self.planes.values():
            p.location = (cx, yf - 0.003, cz)
            p.rotation_euler = (1.5707963, 0, 0)                          # normal -> -Y = character forward at yaw 0
            p.scale = (wd * 0.99, ht * 0.99, 1)
            bpy.context.view_layer.update()
            p.parent = head
            p.matrix_parent_inverse = head.matrix_world.inverted()

    def set(self, expr):
        for e, p in self.planes.items():
            p.hide_render = p.hide_viewport = (e != expr)


def add_faces(ch):
    skin, hair = sample_colors(ch)
    return Faces(ch, skin, hair)
