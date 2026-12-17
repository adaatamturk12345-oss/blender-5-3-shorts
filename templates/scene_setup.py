import bpy
import math


def clear_scene():
    """Sahnedeki tüm nesneleri ve kullanılmayan veri bloklarını temizler."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)
    for light in list(bpy.data.lights):
        bpy.data.lights.remove(light, do_unlink=True)
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam, do_unlink=True)
    for curve in list(bpy.data.curves):
        bpy.data.curves.remove(curve, do_unlink=True)


def setup_shorts_scene(engine="BLENDER_EEVEE", duration_sec=6, fps=60):
    """9:16 YouTube Shorts için Blender 5.3 standart sahne kurulumu."""
    clear_scene()
    scene = bpy.context.scene

    # Render ayarları
    scene.render.engine = engine  # 'BLENDER_EEVEE' veya 'CYCLES'
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = int(duration_sec * fps)

    if engine == "CYCLES":
        scene.cycles.device = "GPU"
        scene.cycles.samples = 64
        scene.cycles.use_denoising = True

    # Renk yönetimi (AgX)
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    scene.view_settings.exposure = 0.0

    # Koyu mat arka plan (World)
    world = scene.world or bpy.data.worlds.new("Shorts_World")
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

    # 3 Noktalı Stüdyo Işığı
    lights_cfg = [
        ("Key_Light", (4.0, -4.0, 5.0), 600.0, 3.0, (1.0, 0.96, 0.92)),
        ("Fill_Light", (-4.5, -2.5, 3.0), 220.0, 4.0, (0.82, 0.90, 1.0)),
        ("Rim_Light", (0.0, 4.5, 4.0), 450.0, 2.5, (0.95, 0.98, 1.0)),
    ]
    for name, loc, energy, size, color in lights_cfg:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        scene.collection.objects.link(lobj)

        track = lobj.constraints.new(type="TRACK_TO")
        track.target = center
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Y"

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
