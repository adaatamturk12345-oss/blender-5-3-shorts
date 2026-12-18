import bpy


def _get_principled(mat):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    for node in nodes:
        if node.type == "BSDF_PRINCIPLED":
            return node
    return nodes.new(type="ShaderNodeBsdfPrincipled")


def make_matte_material(name, rgba=(0.6, 0.6, 0.65, 1.0), roughness=0.45, metallic=0.0):
    """Temiz, stüdyo tarzı mat plastik/metal materyal."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _get_principled(mat)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def make_cutaway_glass(name, rgba=(0.75, 0.88, 1.0, 1.0), alpha=0.22, roughness=0.08):
    """Tank, makine veya vücut içini göstermek için yarı saydam kesit materyali."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _get_principled(mat)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["IOR"].default_value = 1.45
    return mat


def make_emissive_highlight(name, base_rgba=(0.9, 0.1, 0.1, 1.0), emit_rgba=(1.0, 0.15, 0.05, 1.0), strength=6.0):
    """Basınç, kırılma noktası, kalp/beyin vurgusu için parlayan materyal."""
    mat = bpy.data.materials.new(name=name)
    bsdf = _get_principled(mat)
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Roughness"].default_value = 0.3
    bsdf.inputs["Emission Color"].default_value = emit_rgba
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def animate_emission_pulse(mat, frame_start, frame_peak, frame_end, low=0.5, high=12.0):
    """Vurgu materyalinin parlaklığını belirli kareler arasında nabız gibi artırır."""
    bsdf = _get_principled(mat)
    inp = bsdf.inputs["Emission Strength"]
    inp.default_value = low
    inp.keyframe_insert(data_path="default_value", frame=frame_start)
    inp.default_value = high
    inp.keyframe_insert(data_path="default_value", frame=frame_peak)
    inp.default_value = low
    inp.keyframe_insert(data_path="default_value", frame=frame_end)

