import bpy, os, math

# Patch 6: palette texture, UVs and rig (needs explorer_model.blend in this folder)
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "explorer_model.blend"))
hero = bpy.data.objects["SK_Explorer"]
me = hero.data

# one swatch per colour in a palette texture
mats = list(me.materials)
size, cells = 256, 4
assert len(mats) <= cells * cells
img = bpy.data.images.new("T_Explorer_Palette", size, size, alpha=True)
px = [0.0] * (size * size * 4)
def srgb(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
step = size // cells
for i, m in enumerate(mats):
    col = [srgb(v) for v in m.diffuse_color[:3]] + [1.0]
    cx, cy = i % cells, i // cells
    for y in range(cy * step, (cy + 1) * step):
        for x in range(cx * step, (cx + 1) * step):
            px[(y * size + x) * 4:(y * size + x) * 4 + 4] = col
img.pixels = px
img.filepath_raw = os.path.join(OUT, "T_Explorer_Palette.png")
img.file_format = "PNG"
img.save()

while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
uv = me.uv_layers.new(name="UVMap")
index = []
for poly in me.polygons:
    i = poly.material_index
    index.append(i)
    cu, cv = (i % cells + 0.5) / cells, (i // cells + 0.5) / cells
    for k, li in enumerate(poly.loop_indices):
        a = 2 * math.pi * k / poly.loop_total
        uv.data[li].uv = (cu + 0.08 * math.cos(a), cv + 0.08 * math.sin(a))

m = bpy.data.materials.new("M_Explorer")
m.use_nodes = True
tex = m.node_tree.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation = img, "Closest"
bsdf = m.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.75
m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
me.materials.clear()
me.materials.append(m)
for poly in me.polygons:
    poly.material_index = 0

# skeleton (L = character's left, +X)
arm = bpy.data.objects.new("RIG_Explorer", bpy.data.armatures.new("RIG_Explorer"))
bpy.context.scene.collection.objects.link(arm)
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
def bone(name, head, tail, parent=None):
    b = arm.data.edit_bones.new(name)
    b.head, b.tail = head, tail
    if parent:
        b.parent = arm.data.edit_bones[parent]
bone("root", (0, 0, 0), (0, 0, 0.2))
bone("hips", (0, 0, 0.5), (0, 0, 0.62), "root")
bone("spine", (0, 0, 0.62), (0, 0, 0.88), "hips")
bone("head", (0, 0, 0.88), (0, 0, 1.4), "spine")
for s, side in ((1, "L"), (-1, "R")):
    bone("upper_arm." + side, (0.22 * s, 0, 0.8), (0.33 * s, 0, 0.67), "spine")
    bone("forearm." + side, (0.33 * s, 0, 0.67), (0.48 * s, 0, 0.49), "upper_arm." + side)
    bone("thigh." + side, (0.11 * s, 0, 0.52), (0.12 * s, -0.01, 0.37), "hips")
    bone("shin." + side, (0.12 * s, -0.01, 0.37), (0.12 * s, 0, 0.08), "thigh." + side)
bpy.ops.object.mode_set(mode="OBJECT")
hero.parent = arm
hero.modifiers.new("Armature", "ARMATURE").object = arm

missing = [g.name for g in hero.vertex_groups if g.name not in arm.data.bones]
loose = sum(1 for v in me.vertices if not v.groups)
print("RIG bones", len(arm.data.bones), "missing", missing, "unweighted", loose)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "explorer_rig.blend"))
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
hero.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "SK_Explorer.fbx"), use_selection=True,
    add_leaf_bones=False, bake_anim=False, path_mode="COPY", embed_textures=True)
