import bpy, os, math

# Patch 8: one shared palette texture + UVs for the environment modules and room
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
NAMES = ["SM_FloorTile", "SM_Wall", "SM_Doorway", "SM_Pillar"]
src = {}
for n in NAMES:
    bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, n + ".fbx"))
    src[n] = bpy.context.selected_objects[0]
    src[n].name = n

def srgb(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055

def key(m):
    c = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
    return tuple(round(srgb(v), 3) for v in c[:3])

colors = sorted({key(m) for o in src.values() for m in o.data.materials})
size, cells = 256, 4
assert len(colors) <= cells * cells
step = size // cells
px = [0.0] * (size * size * 4)
for i, c in enumerate(colors):
    for y in range(i // cells * step, (i // cells + 1) * step):
        for x in range(i % cells * step, (i % cells + 1) * step):
            px[(y * size + x) * 4:(y * size + x) * 4 + 4] = [*c, 1.0]
img = bpy.data.images.new("T_Temple_Palette", size, size, alpha=True)
img.pixels = px
img.filepath_raw = os.path.join(OUT, "T_Temple_Palette.png")
img.file_format = "PNG"
img.save()

shared = bpy.data.materials.new("M_Temple")
shared.use_nodes = True
tex = shared.node_tree.nodes.new("ShaderNodeTexImage")
tex.image, tex.interpolation = img, "Closest"
bsdf = shared.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.75
shared.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

def export(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True,
                             path_mode="COPY", embed_textures=True)

for n, o in src.items():
    me = o.data
    idx = [colors.index(key(me.materials[p.material_index])) for p in me.polygons]
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="UVMap")
    for p, i in zip(me.polygons, idx):
        for k, li in enumerate(p.loop_indices):
            a = 2 * math.pi * k / p.loop_total
            uv.data[li].uv = ((i % cells + 0.5 + 0.3 * math.cos(a)) / cells,
                              (i // cells + 0.5 + 0.3 * math.sin(a)) / cells)
    me.materials.clear()
    me.materials.append(shared)
    for p in me.polygons:
        p.material_index = 0
    export([o], n)

def place(n, x, y, turn=0):
    o = src[n].copy()
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, 0)
    o.rotation_euler.z += math.radians(turn)
    return o

room = [place("SM_FloorTile", x, y) for x in (-2, 0, 2) for y in (-2, 0, 2)]
room += [place("SM_Wall", -1, 3.22), place("SM_Doorway", 2, 3.22),
         place("SM_Wall", -3.22, 1, 90), place("SM_Pillar", -2.75, -1.75)]
for o in src.values():
    bpy.data.objects.remove(o)
export(room, "TempleRoom")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_room.blend"))
print("ENV colours", len(colors), "objects", len(room))
