"""Blender subprocess. The project file is JSON data, never Python."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0, str(ROOT/"templates"))
from advanced_materials import surface
from environment import block
from materials import make_matte_material as matte, make_emissive_highlight as glow
from scene_setup import setup_shorts_scene
from camera_rigs import animate_camera_on_path, lens_pull
from render_manager import configure, render
from quality_control import inspect_shot


def move(ob, a, b):
    for frame, point in ((1, a), (end, b)):
        ob.location = point
        ob.keyframe_insert(data_path="location", frame=frame)


def city():
    brick = matte("Brick", (.26,.076,.042,1), .76)
    trim = matte("Sandstone", (.54,.32,.16,1))
    dark = matte("Frames", (.018,.027,.045,1))
    lit = glow("Warm glass", emit_rgba=(1,.48,.14,1), strength=2.4)
    block("Street",(0,4,-.1),(14,42,.2),surface("road"))
    for side in (-1,1):
        block("Curb",(side*3.8,4,.06),(1,42,.12),trim)
        for j in range(5):
            y = j*5-4
            h = 7+(j+side)%3
            block("Warehouse",(side*6.2,y,h/2),(4,4.94,h),brick)
            for z in (1.45,4,6):
                for dy in (-1.4,0,1.4):
                    mat = lit if (int(z+dy*5)+j+side)%4==0 else dark
                    block("Window",(side*4.16,y+dy,z),(.1,.82,1.26),mat,0)
                block("Cornice",(side*4.12,y,z+.8),(.23,5,.12),trim,0)
    for j in range(8):
        block("Sleeper",(0,2*j-6,.03),(2.4,.18,.06),dark,0)
    for side in (-1,1):
        block("Rail",(side*.85,4,.075),(.065,40,.075),steel,0)


def surge():
    # Animated parametric crest, an illustration, not a fluid solver.
    def points(phase):
        for j in range(31):
            t = j/30
            for i in range(61):
                x = (i-30)/6
                drift = .42*math.sin(3*x+phase)+.21*math.sin(6*x-phase+9*t)+.06*math.sin(16*x+phase+17*t)
                y = 3*t-1.55*math.exp(-((t-.59)/.19)**2)+drift
                z = -.06+(4.4+.35*math.sin(x*2+phase)+drift)*math.sin(math.pi*t)**.74
                yield x,y,z
    mesh = bpy.data.meshes.new("Crest")
    mesh.from_pydata(list(points(0)), [], [(q,q+1,q+62,q+61)
        for q in range(30*61) if q%61!=60])
    mesh.update()
    ob = bpy.data.objects.new("Surge",mesh)
    scene.collection.objects.link(ob)
    mesh.materials.append(syrup)
    for p in mesh.polygons:
        p.use_smooth=True
    ob.shape_key_add(name="Basis")
    key=ob.shape_key_add(name="Roll")
    for v,xyz in zip(key.data,points(2.5)):
        v.co=xyz
    for f,val in [(1,0),(end,1)]:
        key.value=val
        key.keyframe_insert(data_path="value",frame=f)
    move(ob,(0,10 if kind=="street" else (2 if kind=="crest" else 7),0),(0,-3 if kind!="crest" else -.7,0))
    for i in range(58):
        x=3.6*math.sin(i*14.7)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.018+.014*(i%4))
        drop=bpy.context.object
        drop.data.materials.append(syrup)
        drop.parent=ob
        drop.scale.z=1.6
        drop.rotation_euler.y=.6*math.sin(i)
        move(drop,(x,1,3.5+.7*math.cos(i)),(x+.2,-.35,1.7+1.6*math.sin(i)))
        drop.location=(x,.2,4.5+.45*math.cos(i))
        drop.keyframe_insert(data_path="location",frame=max(2,end//2))


def tank():
    for i in range(5):
        bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=2.27,depth=1.17,location=(0,1,.6+1.2*i))
        plate=bpy.context.object
        plate.data.materials.append(steel)
        bpy.ops.mesh.primitive_torus_add(major_radius=2.27,minor_radius=.05,location=(0,1,1.2*(i+1)))
        bpy.context.object.data.materials.append(brass)
        for k in range(-6,7):
            a=k*.205
            pos=(2.28*math.sin(a),1-2.28*math.cos(a),1.07+1.2*i)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.068,location=pos)
            rivet=bpy.context.object
            rivet.data.materials.append(brass)
            if i==1 and abs(k)<4:
                rivet.keyframe_insert(data_path="location",frame=int(.78*end))
                rivet.location+=Vector((math.sin(a)*4,-3,.15*k))
                rivet.keyframe_insert(data_path="location",frame=end)


def model(name):
    if not name.isascii() or not name.replace("_","").isalnum():
        raise ValueError("Invalid local asset name")
    path=(ROOT/"assets"/(name+".glb")).resolve()
    if path.parent!=ROOT/"assets" or not path.is_file():
        raise FileNotFoundError(path)
    old=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    parts=set(scene.objects)-old
    for o in parts:
        if o.type in ("LIGHT","CAMERA"):
            o.hide_render=True
    scene.camera=cam
    bpy.context.view_layer.update()
    vertices=[o.matrix_world@Vector(v) for o in parts if o.type=="MESH" for v in o.bound_box]
    low,high=[Vector(fn(v[i] for v in vertices) for i in range(3)) for fn in (min,max)]
    root=bpy.data.objects.new("Turntable",None)
    scene.collection.objects.link(root)
    for ob in parts:
        if not ob.parent:
            ob.parent=root
            ob.location-=(low+high)*.5
    root.scale=(2.9/max(high-low),)*3
    root.location=(0,0,2)
    for f,a in [(1,-.45),(end,.55)]:
        root.rotation_euler.z=a
        root.keyframe_insert(data_path="rotation_euler",frame=f)


def build(item):
    global scene,cam,end,steel,brass,syrup,kind
    kind=item["scene"]
    end=item["frames"]
    scene,cam,target=setup_shorts_scene(duration_sec=end/fps,fps=fps)
    configure(scene,profile)
    if profile=="draft":
        scene.render.engine="CYCLES"
        scene.cycles.samples=2
        scene.cycles.use_denoising=True
        scene.cycles.device="CPU"
    scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.36,.52,.72,1)
    for ob in scene.objects:
        if ob.type=="LIGHT":
            ob.location.x*=.72
            ob.location.z+=2
            ob.data.energy*=1.45
    steel=surface("steel")
    brass=matte("Brass",(.51,.21,.055,1),.29,.7)
    syrup=surface("molasses")
    from materials import _get_principled
    _get_principled(syrup).inputs["Roughness"].default_value=.32
    focus=(0,0,2)
    path=[(-1,-10,3.5),(.2,-8.5,3),(1,-8,2.7)]
    mm=(36,44)
    if kind=="design":
        from design import build_parts
        build_parts(item["parts"],end)
    elif kind=="model":
        model(item["asset"])
    elif kind in ("wave","crest","street","aftermath","tank"):
        city()
        if kind=="tank":
            tank()
            focus=(0,0,2.65)
            path=[(-2,-12,1.5),(0,-10,3),(.8,-7,2.8)]
            mm=(29,41)
        elif kind=="aftermath":
            block("Flood",(0,4,.14),(8.6,40,.24),syrup)
            for i in range(13):
                plank=block("Timber",(3*math.sin(i*4),i-3,.32),(1.4,.19,.15),brass)
                plank.rotation_euler.z=i
            focus=(0,2,.3)
            path=[(1,-6,2),(0,-5,4),(-1,-4,6)]
        else:
            surge()
            path=[(-.35,-7,1.5),(.22,-8,1.15),(.5,-9,1.28)]
            mm=(25,35)
            if kind=="crest":
                path=[(-2,-5,3.2),(0,-5,3.7),(2,-5,3)]
                focus=(0,1,3.5)
                mm=(43,55)
            if kind=="street":
                path=[(2.8,-7,4.5),(2,-8,3),(1,-9,1.5)]
    else:
        raise ValueError(kind)
    target.location=focus
    animate_camera_on_path(cam,target,path,1,end)
    lens_pull(cam,target,1,end,mm,8)
    if inspect_shot(scene,target):
        raise ValueError("Camera target outside frame")
    scene.frame_set(1)
    render(scene,item["dir"]+"/png")


job=json.loads(Path(sys.argv[sys.argv.index("--")+1]).read_text(encoding="utf8"))
fps,profile=job["fps"],job["profile"]
for item in job["beats"]:
    build(item)
