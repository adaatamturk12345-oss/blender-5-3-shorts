from pathlib import Path
import shutil
import bpy


def configure(scene, profile="preview"):
    percent, samples = {"draft": (30, 2), "test": (20, 4), "preview": (50, 8), "final": (100, 32)}[profile]
    r = scene.render
    r.resolution_percentage = percent
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.use_persistent_data = False
    if profile == "test":
        r.engine = "CYCLES"
    if r.engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = profile != "test"
        scene.cycles.device = "CPU"
        addon = bpy.context.preferences.addons.get("cycles")
        if addon and profile != "test":
            prefs = addon.preferences
            if prefs.compute_device_type in ("OPTIX", "CUDA"):
                prefs.refresh_devices()
                if any(d.use and d.type == prefs.compute_device_type for d in prefs.devices):
                    scene.cycles.device = "GPU"
        print("Cycles device:", scene.cycles.device)
    elif hasattr(getattr(scene, "eevee", None), "taa_render_samples"):
        scene.eevee.taa_render_samples = samples


def render(scene, directory, still=False):
    out = Path(directory).resolve()
    out.mkdir(parents=True, exist_ok=False)
    r = scene.render
    pixels = r.resolution_x * r.resolution_y * (r.resolution_percentage/100)**2
    count = 1 if still else scene.frame_end-scene.frame_start+1
    if shutil.disk_usage(out).free < pixels*4*count + 256*1024**2:
        raise OSError("Insufficient free space for frame budget")
    r.filepath = str(out / ("still.png" if still else "shot_"))
    bpy.ops.render.render(scene=scene.name, animation=not still, write_still=still)
