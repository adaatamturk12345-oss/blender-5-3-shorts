from bpy_extras.object_utils import world_to_camera_view


def inspect_shot(scene, subject):
    r = scene.render
    if not scene.camera or r.resolution_x*16 != r.resolution_y*9:
        raise ValueError("Expected a vertical shot with a camera")
    old = scene.frame_current
    outside = []
    try:
        for f in range(scene.frame_start, scene.frame_end+1):
            scene.frame_set(f)
            p = world_to_camera_view(scene, scene.camera, subject.matrix_world.translation)
            if p.z <= 0 or not (.08 < p.x < .92 and .14 < p.y < .95):
                outside.append(f)
    finally:
        scene.frame_set(old)
    return outside


def check_light(path):
    """Sample a small rendered PNG in linear RGB."""
    import bpy
    img = bpy.data.images.load(str(path), check_existing=False)
    try:
        rgb = img.pixels[:]
        values = [sum(rgb[i:i+3])/3 for i in range(0, len(rgb), 4*13)]
        mean = sum(values)/len(values)
        print("Linear RGB mean:", round(mean, 4))
        if mean < .005 or mean > .97:
            raise ValueError("Check lighting, obstruction and exposure")
    finally:
        bpy.data.images.remove(img)
