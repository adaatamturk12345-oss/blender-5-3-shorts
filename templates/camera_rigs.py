import bpy
from bpy_extras import anim_utils


def apply_easing_5x(obj, interpolation="BEZIER", easing="EASE_IN_OUT"):
    """Blender 5.0+ Slotted Actions API ile F-Curve yumuşatma uygular."""
    anim = obj.animation_data
    if not anim or not anim.action or not anim.action_slot:
        return

    channelbag = anim_utils.action_get_channelbag_for_slot(
        anim.action, anim.action_slot
    )
    if not channelbag:
        return

    for fcurve in channelbag.fcurves:
        for kp in fcurve.keyframe_points:
            kp.interpolation = interpolation
            kp.easing = easing
        fcurve.update()


def animate_camera_on_path(cam_obj, target_obj, points, frame_start, frame_end):
    """Kamerayı verilen 3D noktalardan geçen bir eğri boyunca hedefe kilitli hareket ettirir."""
    curve_data = bpy.data.curves.new("Cam_Path_Data", type="CURVE")
    curve_data.dimensions = "3D"
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for i, (x, y, z) in enumerate(points):
        spline.points[i].co = (x, y, z, 1.0)
    spline.use_smooth = True

    curve_obj = bpy.data.objects.new("Cam_Path", curve_data)
    bpy.context.scene.collection.objects.link(curve_obj)

    # Eski constraintleri temizle
    cam_obj.constraints.clear()
    cam_obj.location = (0.0, 0.0, 0.0)

    follow = cam_obj.constraints.new(type="FOLLOW_PATH")
    follow.target = curve_obj
    follow.use_fixed_location = True
    follow.offset_factor = 0.0
    follow.keyframe_insert(data_path="offset_factor", frame=frame_start)
    follow.offset_factor = 1.0
    follow.keyframe_insert(data_path="offset_factor", frame=frame_end)

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target_obj
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    apply_easing_5x(cam_obj, interpolation="BEZIER", easing="EASE_IN_OUT")
    return curve_obj


def snap_zoom(cam_obj, start_loc, end_loc, frame_start, frame_end):
    """Kısa, vurgulu yakınlaşma (cutaway / reveal) hareketi."""
    cam_obj.location = start_loc
    cam_obj.keyframe_insert(data_path="location", frame=frame_start)
    cam_obj.location = end_loc
    cam_obj.keyframe_insert(data_path="location", frame=frame_end)
    apply_easing_5x(cam_obj, interpolation="BEZIER", easing="EASE_OUT")
