from materials import make_matte_material, _get_principled

# Linear RGB, roughness, metallic, noise scale, bump distance in metres
PRESETS = {
    "steel": ((.16, .20, .23, 1), .33, .88, 85, .001),
    "rust": ((.34, .075, .02, 1), .85, .15, 24, .003),
    "road": ((.07, .08, .09, 1), .92, 0, 135, .008),
    "cloth": ((.07, .12, .19, 1), .87, 0, 260, .001),
    "molasses": ((.105, .024, .005, 1), .18, 0, 6, .004),
}


def surface(kind):
    color, rough, metal, scale, depth = PRESETS[kind]
    mat = make_matte_material(kind, color, rough, metal)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    coord = nodes.new("ShaderNodeTexCoord")
    link(coord.outputs["Object"], noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = depth
    bump.inputs["Strength"].default_value = .35
    link(noise.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], _get_principled(mat).inputs["Normal"])
    return mat
