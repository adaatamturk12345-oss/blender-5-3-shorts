"""Create isolated shots. Never purge the user's file."""
import bpy


def clear_scene():
    raise RuntimeError("Global reset disabled. Start a new shot with setup_shorts_scene().")


def setup_shorts_scene(engine=None, duration_sec=6, fps=30):
    if fps not in (15, 24, 25, 30, 50, 60) or duration_sec <= 0:
        raise ValueError("Invalid shot duration or fps")
    scene = bpy.data.scenes.new("Shorts")
    bpy.context.window.scene = scene
    engine = engine or ("BLENDER_EEVEE" if bpy.app.version >= (5, 0, 0) else "BLENDER_EEVEE_NEXT")

    scene.render.engine = engine  # 'BLENDER_EEVEE' veya 'CYCLES'
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = max(1, round(duration_sec * fps))

    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = 64
        scene.cycles.use_denoising = False

    # Renk yönetimi (AgX)
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    scene.view_settings.exposure = 0.0

    # Koyu mat arka plan (World)
    world = bpy.data.worlds.new("Shorts_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.015, 0.018, 0.025, 1.0)
        bg.inputs["Strength"].default_value = 0.6

    # Merkez odak noktası
    center = bpy.data.objects.new("Studio_Center", None)
    center.location = (0.0, 0.0, 1.0)
    scene.collection.objects.link(center)

    from lighting import studio_lights
    studio_lights(scene, center)

    # Varsayılan Dikey Kamera
    cam_data = bpy.data.cameras.new("Shorts_Camera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("Shorts_Camera", cam_data)
    cam_obj.location = (0.0, -6.5, 2.0)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    cam_track = cam_obj.constraints.new(type="TRACK_TO")
    cam_track.target = center
    cam_track.track_axis = "TRACK_NEGATIVE_Z"
    cam_track.up_axis = "UP_Y"

    return scene, cam_obj, center

