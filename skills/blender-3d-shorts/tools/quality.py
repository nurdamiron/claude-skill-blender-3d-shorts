# -*- coding: utf-8 -*-
"""Render-quality presets shared by ep11/14/19/20+ scenes. Data API only (blender-bpy-headless skill).
apply(scene, preset): "eevee" (current), "eevee_hq" (more rays, ray-traced GI), "cycles" (path traced + OIDN denoise, GPU)."""
import bpy


def _try(obj, name, val):
    try:
        setattr(obj, name, val)
    except Exception as e:
        print("[quality] skipped", name, e)


def apply(sc, preset="eevee", samples=None):
    if preset == "cycles":
        sc.render.engine = "CYCLES"
        cy = sc.cycles
        _try(cy, "device", "GPU")
        try:
            pref = bpy.context.preferences.addons["cycles"].preferences
            for dt in ("OPTIX", "CUDA"):
                try:
                    pref.compute_device_type = dt
                    pref.get_devices()
                    for d in pref.devices:
                        d.use = d.type != "CPU"
                    if any(d.use for d in pref.devices):
                        print("[quality] cycles device", dt)
                        break
                except Exception as e:
                    print("[quality] device", dt, e)
        except Exception as e:
            print("[quality] prefs", e)
        _try(cy, "samples", samples or 64)
        _try(cy, "use_adaptive_sampling", True)
        _try(cy, "adaptive_threshold", 0.02)
        _try(cy, "use_denoising", True)
        _try(cy, "denoiser", "OPENIMAGEDENOISE")
        _try(cy, "max_bounces", 6)
        _try(cy, "diffuse_bounces", 3)
        _try(cy, "glossy_bounces", 3)
        _try(cy, "volume_bounces", 1)
        _try(cy, "caustics_reflective", False)
        _try(cy, "caustics_refractive", False)
        _try(cy, "film_exposure", 1.0)
        _try(sc.render, "film_transparent", False)
        return sc
    ev = sc.eevee
    if samples:
        _try(ev, "taa_render_samples", samples)
    if preset == "eevee_fast":
        _try(ev, "taa_render_samples", samples or 20)
        _try(ev, "shadow_ray_count", 2)
        _try(ev, "shadow_step_count", 8)
        _try(ev, "use_volumetric_shadows", False)
        _try(ev, "volumetric_tile_size", "8")
        _try(ev, "volumetric_samples", 32)
        try:
            ev.ray_tracing_options.resolution_scale = "2"
        except Exception as e:
            print("[quality] rt res", e)
    if preset == "eevee_hq":
        _try(ev, "use_raytracing", True)
        _try(ev, "ray_tracing_method", "SCREEN")
        _try(ev, "use_fast_gi", True)
        _try(ev, "fast_gi_method", "GLOBAL_ILLUMINATION")
        _try(ev, "fast_gi_ray_count", 4)
        _try(ev, "fast_gi_step_count", 12)
        _try(ev, "fast_gi_distance", 4.0)
        _try(ev, "fast_gi_quality", 1.0)
        _try(ev, "shadow_ray_count", 4)
        _try(ev, "shadow_step_count", 16)
        _try(ev, "use_volumetric_shadows", True)
        try:
            ev.ray_tracing_options.resolution_scale = "1"
        except Exception as e:
            print("[quality] rt res", e)
    return sc
