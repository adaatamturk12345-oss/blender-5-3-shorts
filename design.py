"""Declarative primitives for new subjects. Units metres and degrees, Z up."""
from math import isfinite, radians

SHAPES = {"box", "cylinder", "sphere", "ring", "cone"}


def check(parts):
    if not isinstance(parts,list) or not 1<=len(parts)<=120:
        raise ValueError("Use 1–120 parts")
    for p in parts:
        if p["shape"] not in SHAPES:
            raise ValueError("Unsupported primitive")
        for field in ["at","size","rgb","to","rotate","turn"]:
            if field not in p and field in ("to","rotate","turn"):
                continue
            v=p[field]
            if len(v)!=3 or not all(isinstance(x,(float,int)) and isfinite(x) and abs(x)<=3600 for x in v):
                raise ValueError(field)
        if min(p["size"])<=0 or min(p["rgb"])<0 or max(p["rgb"])>1:
            raise ValueError("Check dimensions and linear RGB")


def build_parts(parts, end):
    import bpy
    from materials import make_matte_material
    check(parts)
    ops=bpy.ops.mesh
    for i,p in enumerate(parts):
        shape=p["shape"]
        if shape=="box":
            ops.primitive_cube_add(size=1)
        elif shape=="sphere":
            ops.primitive_uv_sphere_add(radius=.5)
        elif shape=="cylinder":
            ops.primitive_cylinder_add(vertices=48,radius=.5,depth=1)
        elif shape=="cone":
            ops.primitive_cone_add(vertices=48,radius1=.5,radius2=0,depth=1)
        else:
            ops.primitive_torus_add(major_radius=.44,minor_radius=.06)
        ob=bpy.context.object
        ob.dimensions=p["size"]
        if shape in ("sphere","ring"):
            for face in ob.data.polygons:
                face.use_smooth=True
        ob.data.materials.append(make_matte_material("Part"+str(i),(*p["rgb"],1),.34,.55 if p.get("metal") else 0))
        ob.location=p["at"]
        ob.rotation_euler=[radians(x) for x in p.get("rotate",(0,0,0))]
        for key,field in (("to","location"),("turn","rotation_euler")):
            if key in p:
                ob.keyframe_insert(data_path=field,frame=1)
                setattr(ob,field,p[key] if key=="to" else [radians(x) for x in p[key]])
                ob.keyframe_insert(data_path=field,frame=end)
