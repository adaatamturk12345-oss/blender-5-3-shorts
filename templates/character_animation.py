"""Root motion for a character with an existing in-place walk/run cycle."""
from mathutils import Vector
from camera_rigs import apply_easing_5x


def travel(root, start, end, first, last, stride_m):
    if last <= first or stride_m <= 0:
        raise ValueError("Check timing and stride")
    for pos, frame in [(start, first), (end, last)]:
        root.location = pos
        root.keyframe_insert(data_path="location", frame=frame)
    apply_easing_5x(root, "LINEAR", paths={"location"}, frames={first, last})
    return (Vector(end)-Vector(start)).length / stride_m
