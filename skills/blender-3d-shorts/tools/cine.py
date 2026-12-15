# -*- coding: utf-8 -*-
""""Roblox cinema" look (see STYLE-BIBLE.md): one coherent world instead of flat Kenney blocks + pixel faces.
restyle_char(ch)  - per-part materials: knit/fabric clothes with sheen, glossy plastic head/skin, softened block edges.
add_faces(ch)     - smooth vector faces (same API and expressions as faces.py: Faces.set(expr)).
grade()           - film look: warm highs / cool shadows, contrast, vignette, bloom (grade.py)."""
import bpy
import numpy as np
from mathutils import Vector
import faces as PF

R = 256                     # face texture size (smooth, linear filtering)


# ------------------------------------------------------------------ materials
def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _set(b, name, v):
    if name in b.inputs:
        b.inputs[name].default_value = v


def _fabric(m, scale=900.0, strength=0.22):
    """knit/cotton: fine anisotropic noise bump in object space + sheen, matte."""
    nt = m.node_tree
    b = _bsdf(m)
    tc, mp, nz, wv, mx, bp = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise",
                                                         "ShaderNodeTexWave", "ShaderNodeMath", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value = (scale, scale, scale * 0.35)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, 4.0
    wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = 0.6, 2.0
    mx.operation = "ADD"
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = strength, 0.004
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mx.inputs[0])
    nt.links.new(wv.outputs["Fac"], mx.inputs[1])
    nt.links.new(mx.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _set(b, "Roughness", 0.82)
    _set(b, "Specular IOR Level", 0.25)
    _set(b, "Sheen Weight", 0.15)
    _set(b, "Sheen Roughness", 0.45)


def _plastic(m):
    """Roblox head: smooth toy plastic with a soft clearcoat highlight."""
    b = _bsdf(m)
    _set(b, "Roughness", 0.32)
    _set(b, "Specular IOR Level", 0.55)
    _set(b, "Coat Weight", 0.35)
    _set(b, "Coat Roughness", 0.18)
    _set(b, "Subsurface Weight", 0.06)


def _skin_front(m, skin, fwd):
    """hide the Kenney face printed on the head texture: faces whose object-space normal points along fwd (character forward in the
    head's local axes) become plain skin; hair on top/sides stays."""
    nt = m.node_tree
    b = _bsdf(m)
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    if src is None:
        return
    tc, dot, lt, mx = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeMath", "ShaderNodeMix"))
    mx.data_type = "RGBA"
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = fwd
    lt.operation, lt.inputs[1].default_value = "GREATER_THAN", 0.7
    nt.links.new(tc.outputs["Normal"], dot.inputs[0])
    nt.links.new(dot.outputs["Value"], lt.inputs[0])
    nt.links.new(lt.outputs[0], mx.inputs["Factor"])
    nt.links.new(src, mx.inputs[6])                                           # RGBA sockets: A=6, B=7, Result=2 (names repeat per type)
    mx.inputs[7].default_value = (*skin, 1.0)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])


def _lit(m):
    """Kenney skins ship UNLIT (texture -> Emission, camera-ray mix): rebuild as texture -> Principled BSDF so light and shadow act on them."""
    nt = m.node_tree
    if any(n.type == "BSDF_PRINCIPLED" for n in nt.nodes):
        return True
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if tex is None or out is None:
        return False
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return True


def restyle_char(ch, bevel_pct=9.0, skin=None):
    """per part: own copy of the atlas material (colours stay), head = plastic, rest = fabric; softened edges.
    skin: linear RGB for the plain face front; default = sampled (wrong on bearded skins, so the cast passes it)."""
    skin = skin or PF.sample_colors(ch)[0]
    ch.cine_skin = skin
    for k, o in ch.parts.items():
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            if sl.material is None or not sl.material.use_nodes:
                continue
            m = sl.material.copy()
            m.name = "%s_cine_%s" % (ch.name, k)
            if not _lit(m):
                continue
            sl.material = m
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    n.interpolation = "Linear"
            (_plastic if k == "head" else _fabric)(m)
            if k == "head":
                bpy.context.view_layer.update()
                fwd = (o.matrix_world.to_3x3().inverted() @ Vector((0, -1, 0))).normalized()   # world forward (-Y at yaw 0) in head-local axes
                _skin_front(m, skin, fwd)
        import bmesh                                                            # glTF splits verts per UV seam: weld so the bevel sees shared edges
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bm.to_mesh(o.data)
        bm.free()
        bv = o.modifiers.new("cine_bevel", "BEVEL")
        bv.offset_type, bv.width_pct, bv.segments = "PERCENT", bevel_pct, 3
        bv.harden_normals = False
        o.data.shade_smooth()
        try:
            o.data.set_sharp_from_angle(angle=0.6)
        except Exception:
            pass


# ------------------------------------------------------------------ faces (signed distances in face uv: x right, y down, 0..1)
_Y, _X = np.mgrid[0:R, 0:R]
U, V = (_X + 0.5) / R, (_Y + 0.5) / R
AA = 1.5 / R


def _cov(d):
    """coverage from a signed distance (negative inside), anti-aliased over ~1.5 px."""
    return np.clip(0.5 - d / AA, 0.0, 1.0)


def _ellipse(cx, cy, rx, ry):
    return (np.sqrt(((U - cx) / rx) ** 2 + ((V - cy) / ry) ** 2) - 1.0) * min(rx, ry)


def _seg(ax, ay, bx, by, r):
    pax, pay, bax, bay = U - ax, V - ay, bx - ax, by - ay
    h = np.clip((pax * bax + pay * bay) / (bax * bax + bay * bay), 0, 1)
    return np.hypot(pax - bax * h, pay - bay * h) - r


def _poly(pts, r):
    return np.minimum.reduce([_seg(*a, *b, r) for a, b in zip(pts, pts[1:])])


def _arc(cx, cy, w, h, r, n=10):
    """curve through (cx-w, cy) -> (cx, cy+h) -> (cx+w, cy): h>0 smile, h<0 frown."""
    xs = np.linspace(-1, 1, n)
    return _poly([(cx + w * x, cy + h * (1 - x * x)) for x in xs], r)


INK, WHITE, RED, BLUE = (0.035, 0.03, 0.035), (0.98, 0.98, 0.97), (0.78, 0.16, 0.20), (0.42, 0.78, 1.0)


def _paint(img, d, col):
    """img is RGBA; painting also makes the pixel opaque (the face plane shows only drawn features over the head's own skin)."""
    a = _cov(d)[..., None]
    img[..., :3] = img[..., :3] * (1 - a) + np.array(col[:3]) * a
    img[..., 3:] = np.maximum(img[..., 3:], a)


def _eye(img, cx, cy, rx=0.055, ry=0.085, look=(0.0, 0.0)):
    _paint(img, _ellipse(cx + look[0], cy + look[1], rx, ry), INK)
    _paint(img, _ellipse(cx + look[0] - rx * 0.35, cy + look[1] - ry * 0.4, rx * 0.32, rx * 0.32), WHITE)


def _wide_eye(img, cx, cy):
    _paint(img, _ellipse(cx, cy, 0.085, 0.10), WHITE)
    _paint(img, _ellipse(cx, cy, 0.085, 0.10) * -1 - 0.012, INK)          # outline ring
    _paint(img, _ellipse(cx, cy + 0.01, 0.026, 0.03), INK)


def _draw(expr, skin, hair):
    img = np.zeros((R, R, 4))
    img[..., :3] = skin                                                       # skin only used under anti-aliased edges; alpha 0 = head shows
    # hair fringe: band with rounded bumps along the lower edge
    fr = 0.14 + 0.025 * np.cos(U * np.pi * 6.0)
    _paint(img, V - fr, hair)
    L, Rx, EY = 0.33, 0.67, 0.47
    if expr == "neutral":
        _paint(img, _poly([(L - 0.08, EY - 0.14), (L + 0.06, EY - 0.15)], 0.017), INK)
        _paint(img, _poly([(Rx - 0.06, EY - 0.15), (Rx + 0.08, EY - 0.14)], 0.017), INK)
        _eye(img, L, EY); _eye(img, Rx, EY)
        _paint(img, _arc(0.5, 0.74, 0.09, 0.015, 0.014), INK)
    elif expr == "panic":
        _paint(img, _poly([(L - 0.09, EY - 0.17), (L + 0.06, EY - 0.22)], 0.017), INK)
        _paint(img, _poly([(Rx - 0.06, EY - 0.22), (Rx + 0.09, EY - 0.17)], 0.017), INK)
        _wide_eye(img, L, EY); _wide_eye(img, Rx, EY)
        _paint(img, _ellipse(0.5, 0.76, 0.075, 0.085), INK)
        _paint(img, _ellipse(0.5, 0.81, 0.045, 0.03), RED)
        _paint(img, np.minimum(_ellipse(0.86, 0.40, 0.035, 0.05), _seg(0.86, 0.31, 0.86, 0.38, 0.012)), BLUE)   # sweat drop
    elif expr == "shout":
        _paint(img, _poly([(L - 0.09, EY - 0.20), (L + 0.07, EY - 0.13)], 0.02), INK)
        _paint(img, _poly([(Rx - 0.07, EY - 0.13), (Rx + 0.09, EY - 0.20)], 0.02), INK)
        _eye(img, L, EY, 0.05, 0.07); _eye(img, Rx, EY, 0.05, 0.07)
        _paint(img, _ellipse(0.5, 0.77, 0.13, 0.095), INK)
        _paint(img, _ellipse(0.5, 0.82, 0.09, 0.04), RED)
        _paint(img, _ellipse(0.5, 0.715, 0.10, 0.022), WHITE)                 # teeth
    elif expr == "calm":
        _paint(img, _poly([(L - 0.08, EY - 0.14), (L + 0.06, EY - 0.15)], 0.016), INK)
        _paint(img, _poly([(Rx - 0.06, EY - 0.15), (Rx + 0.08, EY - 0.14)], 0.016), INK)
        _paint(img, _arc(L, EY + 0.01, 0.055, -0.03, 0.016), INK)           # relaxed lids
        _paint(img, _arc(Rx, EY + 0.01, 0.055, -0.03, 0.016), INK)
        _paint(img, _arc(0.5, 0.72, 0.10, 0.04, 0.015), INK)
    elif expr == "relief":
        _paint(img, _arc(L, EY + 0.02, 0.06, -0.05, 0.018), INK)            # happy ^ ^
        _paint(img, _arc(Rx, EY + 0.02, 0.06, -0.05, 0.018), INK)
        _paint(img, np.maximum(_ellipse(0.5, 0.73, 0.12, 0.10), 0.70 - V), INK)   # open grin (lower half)
        _paint(img, np.maximum(_ellipse(0.5, 0.73, 0.10, 0.03), 0.70 - V), WHITE)
        _paint(img, _ellipse(0.2, 0.62, 0.06, 0.03), (0.95, 0.55, 0.55))
        _paint(img, _ellipse(0.8, 0.62, 0.06, 0.03), (0.95, 0.55, 0.55))
    elif expr == "smug":
        _paint(img, _poly([(L - 0.08, EY - 0.18), (L + 0.06, EY - 0.17)], 0.017), INK)
        _paint(img, _poly([(Rx - 0.06, EY - 0.13), (Rx + 0.08, EY - 0.14)], 0.017), INK)
        for cx in (L, Rx):
            _eye(img, cx, EY + 0.01, 0.055, 0.06)
            _paint(img, np.maximum(_ellipse(cx, EY + 0.01, 0.07, 0.075), V - (EY - 0.01)), tuple(skin))  # half-closed lids
            _paint(img, _seg(cx - 0.065, EY - 0.01, cx + 0.065, EY - 0.01, 0.012), INK)
        _paint(img, _poly([(0.40, 0.75), (0.52, 0.75), (0.62, 0.70)], 0.015), INK)
    elif expr == "worry":
        _paint(img, _poly([(L - 0.08, EY - 0.13), (L + 0.06, EY - 0.19)], 0.017), INK)
        _paint(img, _poly([(Rx - 0.06, EY - 0.19), (Rx + 0.08, EY - 0.13)], 0.017), INK)
        _eye(img, L, EY + 0.01, 0.05, 0.075); _eye(img, Rx, EY + 0.01, 0.05, 0.075)
        _paint(img, _arc(0.5, 0.78, 0.09, -0.035, 0.014), INK)
    return img


class Faces(PF.Faces):
    """same mounting / set() as faces.py; only the drawing differs (smooth vector, linear filtering)."""

    def __init__(self, ch, skin, hair):
        self.ch, self.planes = ch, {}
        for e in PF.EXPR:
            px = _draw(e, skin, hair)[::-1]                                   # Blender image row 0 = bottom
            im = bpy.data.images.new("%s_cface_%s" % (ch.name, e), R, R, alpha=True)
            im.pixels.foreach_set(px.astype(np.float32).ravel())
            im.pack()
            m = bpy.data.materials.new("%s_cface_%s" % (ch.name, e))
            m.use_nodes = True
            nt = m.node_tree
            b = _bsdf(m)
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image, t.interpolation = im, "Linear"
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            _plastic(m)
            bpy.ops.mesh.primitive_plane_add(size=1.0)
            p = bpy.context.active_object
            p.name = "%s_cface_%s" % (ch.name, e)
            p.data.materials.append(m)
            self.planes[e] = p
        self._mount(ch.parts["head"])
        for p in self.planes.values():                                        # sit just in front of the bevelled head
            p.scale = (p.scale[0] * 0.92, p.scale[1] * 0.92, 1)
            p.location.y -= 0.002
        self.set("neutral")


def add_faces(ch):
    skin, hair = PF.sample_colors(ch)
    return Faces(ch, getattr(ch, "cine_skin", skin), hair)


def tame_metal(m, metal=0.5, rough=0.3, bump=0.04):
    """enclosed metal sets: full metal mirrors the dark box -> black, noisy walls in Cycles."""
    b = _bsdf(m)
    _set(b, "Metallic", metal)
    _set(b, "Roughness", rough)
    for n in m.node_tree.nodes:
        if n.type == "BUMP":
            n.inputs["Strength"].default_value = bump


# ------------------------------------------------------------------ world
def reflection_world(world, hdr, strength=0.6):
    """HDRI seen only by reflections / bounce light; camera rays keep the world's current background (metal needs something to mirror)."""
    nt = world.node_tree
    bg = nt.nodes["Background"]
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    env, eb, lp, mx = (nt.nodes.new(t) for t in ("ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeLightPath", "ShaderNodeMixShader"))
    env.image = bpy.data.images.load(hdr, check_existing=True)
    eb.inputs["Strength"].default_value = strength
    nt.links.new(env.outputs["Color"], eb.inputs["Color"])
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"])
    nt.links.new(eb.outputs[0], mx.inputs[1])
    nt.links.new(bg.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])


# ------------------------------------------------------------------ grade
def grade():
    import grade as G
    return G.compositor(haze=None, bloom=0.30, vignette=0.38, sat=0.92, contrast=0.12, cool_shadows=0.30, warm_highs=0.22)
