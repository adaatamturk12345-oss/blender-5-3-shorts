import bpy


def studio_lights(scene, center):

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


