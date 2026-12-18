import bpy
from mathutils import Matrix


def block(name, pos, size, mat, bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj.data.transform(Matrix.Diagonal((*size, 1)))
    if bevel:
        edge = obj.modifiers.new("Soft edges", "BEVEL")
        edge.width, edge.segments = bevel, 3
    return obj


def alley(ground, walls):
    block("Road", (0, 0, -.1), (16, 40, .2), ground)
    for side in [-1, 1]:
        for i in range(6):
            height = 4 + (i * 5 % 3)
            block("Facade", (side*5, i*4-8, height/2), (4, 3.9, height), walls)
