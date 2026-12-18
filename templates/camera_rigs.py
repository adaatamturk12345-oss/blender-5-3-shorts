import bpy
from bpy_extras import anim_utils


def apply_easing_5x(obj, interpolation="BEZIER", easing="AUTO", paths=None, frames=None):
    anim = obj.animation_data
    if not anim or not anim.action:
        return
    if hasattr(anim_utils, "action_get_channelbag_for_slot"):
        if not anim.action_slot:
            return
        bag = anim_utils.action_get_channelbag_for_slot(anim.action, anim.action_slot)
        curves = bag.fcurves if bag else []
    else:
        curves = anim.action.fcurves
    for curve in curves:
        if paths and curve.data_path not in paths:
            continue
        for key in curve.keyframe_points:
            if frames and key.co.x not in frames:
                continue
            key.interpolation = interpolation
            key.easing = easing
            if interpolation == "BEZIER":
                key.handle_left_type = key.handle_right_type = "AUTO_CLAMPED"
        curve.update()


def animate_camera_on_path(cam_obj, target_obj, points, frame_start, frame_end):
    if len(points) < 2 or frame_end <= frame_start:
        raise ValueError("Need two or more points and a positive frame interval")
    if any(c.type == "FOLLOW_PATH" for c in cam_obj.constraints):
        raise ValueError("Use one path per shot camera")
    data = bpy.data.curves.new("Travel", "CURVE")
    data.dimensions = "3D"
    data.use_path = True
    data.resolution_u = 32
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for p, co in zip(spline.bezier_points, points):
        p.co = co
        p.handle_left_type = p.handle_right_type = "AUTO"
    path = bpy.data.objects.new("Travel", data)
    bpy.context.scene.collection.objects.link(path)
    cam_obj.location = (0, 0, 0)
    follow = cam_obj.constraints.new("FOLLOW_PATH")
    follow.target = path
    follow.use_fixed_location = True
    cam_obj.constraints.move(len(cam_obj.constraints)-1, 0)
    track = next((c for c in cam_obj.constraints if c.type == "TRACK_TO" and c.target == target_obj), None)
    if not track:
        track = cam_obj.constraints.new("TRACK_TO")
        track.target = target_obj
        track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f, value in [(frame_start, 0), (frame_end, 1)]:
        follow.offset_factor = value
        follow.keyframe_insert(data_path="offset_factor", frame=f)
    apply_easing_5x(cam_obj, paths={follow.path_from_id("offset_factor")}, frames={frame_start, frame_end})
    return path


def snap_zoom(cam_obj, start_loc, end_loc, frame_start, frame_end):
    if frame_end <= frame_start or any(c.type == "FOLLOW_PATH" for c in cam_obj.constraints):
        raise ValueError("Use lens_pull on a path, or check frame range")
    for frame, loc in [(frame_start, start_loc), (frame_end, end_loc)]:
        cam_obj.location = loc
        cam_obj.keyframe_insert(data_path="location", frame=frame)
    apply_easing_5x(cam_obj, "QUAD", "EASE_OUT", {"location"}, {frame_start, frame_end})


def lens_pull(cam, focus, start, end, mm=(35, 50), aperture=4):
    if start >= end or min(mm) <= 0:
        raise ValueError("Check lens and frame range")
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = focus
    cam.data.dof.aperture_fstop = aperture
    for frame, value in zip((start, end), mm):
        cam.data.lens = value
        cam.data.keyframe_insert(data_path="lens", frame=frame)
