"""Analytic free flight in metres, terminates at first ground contact."""
from math import sqrt
from mathutils import Vector
from camera_rigs import apply_easing_5x


def projectile(obj, origin, velocity, first, last, fps, floor=0, g=9.81):
    if g <= 0 or fps <= 0 or last <= first or origin[2] < floor:
        raise ValueError("Invalid trajectory")
    vz = velocity[2]
    hit = (vz + sqrt(vz*vz + 2*g*(origin[2]-floor))) / g
    frames = set()
    for f in range(first, last+1):
        t = min(hit, (f-first)/fps)
        obj.location = Vector(origin)+Vector(velocity)*t-Vector((0, 0, .5*g*t*t))
        obj.keyframe_insert(data_path="location", frame=f)
        frames.add(f)
        if t >= hit:
            break
    apply_easing_5x(obj, "LINEAR", paths={"location"}, frames=frames)
    return hit
