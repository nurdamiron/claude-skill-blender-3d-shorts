# -*- coding: utf-8 -*-
"""grade.py - film look compositor for Blender 5.x (depth haze -> bloom -> contrast/saturation -> vignette). Self-contained."""
import bpy


def srgb(h, a=1.0):
    """'#RRGGBB' -> linear RGBA"""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)


def _n(nt, typ, **kw):
    n = nt.nodes.new(typ)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def compositor(haze=(70.0, 420.0, 0.55), haze_color="#CFE9F8", bloom=0.22, vignette=0.22, sat=1.0, contrast=0.05, cool_shadows=0.0, warm_highs=0.0):
    """one compositor group: depth haze toward the horizon colour -> bloom -> grade (contrast / saturation / split-tone) -> gentle vignette.
    Needs the Depth pass.  Returns True when built (everything is guarded: on any API surprise the scene keeps its v3 compositor)."""
    sc = bpy.context.scene
    try:
        bpy.context.view_layer.use_pass_z = True
        ng = bpy.data.node_groups.new("grade_comp", "CompositorNodeTree")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = ng.nodes.new("CompositorNodeRLayers")
        cur = rl.outputs["Image"]
        if haze:
            d0, d1, amt = haze
            mr = _n(ng, "ShaderNodeMapRange", clamp=True)
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = d0, d1
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, amt
            ng.links.new(rl.outputs["Depth"], mr.inputs["Value"])
            nosky = _n(ng, "ShaderNodeMath", operation="LESS_THAN")            # sky pixels have infinite depth: no haze there (it has its own)
            ng.links.new(rl.outputs["Depth"], nosky.inputs[0])
            nosky.inputs[1].default_value = 1.0e5
            fac = _n(ng, "ShaderNodeMath", operation="MULTIPLY")
            ng.links.new(mr.outputs["Result"], fac.inputs[0])
            ng.links.new(nosky.outputs[0], fac.inputs[1])
            hm = _n(ng, "ShaderNodeMix", data_type="RGBA")
            hm.inputs["B"].default_value = srgb(haze_color)
            ng.links.new(fac.outputs[0], hm.inputs["Factor"])
            ng.links.new(cur, hm.inputs["A"])
            cur = hm.outputs["Result"]
        if bloom:
            gl = ng.nodes.new("CompositorNodeGlare")
            for k, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.1), ("Strength", bloom), ("Size", 0.55), ("Smoothness", 0.6)):
                gl.inputs[k].default_value = v
            ng.links.new(cur, gl.inputs["Image"])
            cur = gl.outputs["Image"]
        if contrast or sat != 1.0 or cool_shadows or warm_highs:
            cc = ng.nodes.new("CompositorNodeColorCorrection")
            for s in cc.inputs:
                pass
            try:
                cc.inputs["Saturation"].default_value = sat
                cc.inputs["Contrast"].default_value = 1.0 + contrast
            except Exception:
                pass
            ng.links.new(cur, cc.inputs["Image"])
            cur = cc.outputs["Image"]
        if vignette:
            ic = ng.nodes.new("CompositorNodeImageCoordinates")
            ng.links.new(cur, ic.inputs["Image"])
            sp = _n(ng, "ShaderNodeSeparateXYZ")
            ng.links.new(ic.outputs["Normalized"], sp.inputs["Vector"])

            def mth(op, a_, b_=None):
                m_ = _n(ng, "ShaderNodeMath", operation=op)
                for i_, v_ in enumerate((a_, b_)):
                    if v_ is None:
                        continue
                    if isinstance(v_, (int, float)):
                        m_.inputs[i_].default_value = v_
                    else:
                        ng.links.new(v_, m_.inputs[i_])
                return m_.outputs[0]
            dx = mth("SUBTRACT", sp.outputs["X"], 0.5)
            dy = mth("SUBTRACT", sp.outputs["Y"], 0.5)
            rr = mth("SQRT", mth("ADD", mth("MULTIPLY", dx, dx), mth("MULTIPLY", dy, dy)))
            mr = _n(ng, "ShaderNodeMapRange", clamp=True)
            mr.interpolation_type = "SMOOTHSTEP"
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.28, 0.72
            ng.links.new(rr, mr.inputs["Value"])
            vg = mth("MULTIPLY", mr.outputs["Result"], vignette)
            vm = _n(ng, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
            vm.inputs["B"].default_value = (0.35, 0.40, 0.55, 1.0)
            ng.links.new(vg, vm.inputs["Factor"])
            ng.links.new(cur, vm.inputs["A"])
            cur = vm.outputs["Result"]
        out = ng.nodes.new("NodeGroupOutput")
        ng.links.new(cur, out.inputs[0])
        sc.compositing_node_group = ng
        return True
    except Exception as e:
        print("[grade] compositor skipped:", repr(e))
        return False
