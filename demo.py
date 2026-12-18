"""blender -b --factory-startup --python-exit-code 1 -P demo.py -- test output"""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent / "templates"))
from scene_setup import setup_shorts_scene
from camera_rigs import animate_camera_on_path, lens_pull
from advanced_materials import surface
from physics import projectile
from environment import alley, block
from render_manager import configure, render
from quality_control import inspect_shot
from character_animation import travel

args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
profile = args[0] if args else "test"
old = bpy.context.scene
before = set(old.objects)
scene, cam, center = setup_shorts_scene(duration_sec=1)
configure(scene, "test" if profile == "motion" else profile)
alley(surface("road"), surface("rust"))
for light in scene.objects:
    if light.type == "LIGHT":
        light.location.x *= .48
        light.location.z = 3
        light.location.y = -2 if light.location.y < 0 else .8
steel = surface("steel")
block("Tank panel", (0, 1.1, 1.8), (5, .2, 3.6), steel)
for x in [-.65, .65]:
    for i in range(7):
        block("Fastener", (x, .95, .35+i*.45), (.14, .1, .14), steel)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.14)
bolt = bpy.context.object
bolt.data.materials.append(steel)
hit = projectile(bolt, (0, .8, 1.7), (0, -2.5, 1), 1, 30, 30, floor=.14)
assert .6 < hit < .8
travel(center, (0, .8, 1.7), (0, -1, .55), 1, 30, 1)
animate_camera_on_path(cam, center, [(-1,-4,2), (.2,-3.7,1.45), (1,-4,.6)], 1, 30)
lens_pull(cam, bolt, 1, 30, (40, 48))
scene.frame_set(1)
assert set(old.objects) == before
assert (cam.matrix_world.translation - cam.location).length > 3
assert not inspect_shot(scene, center)
print("Bolt origin outside safe area:", inspect_shot(scene, bolt))
scene.frame_set(15)
if len(args) > 1:
    render(scene, args[1], still=profile == "test")
    if profile == "test":
        from quality_control import check_light
        check_light(Path(args[1]).resolve() / "still.png")
if profile == "motion" and not args[1:]:
    raise ValueError("Specify output folder")
print("SHOT OK")
