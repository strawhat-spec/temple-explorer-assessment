import bpy, os, math, random

# Patch 9: border blocks, rocks and plants (run after patch 8, same folder)
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "temple_room.blend"))
random.seed(7)
mat = bpy.data.materials["M_Temple"]
pal = bpy.data.images.load(os.path.join(OUT, "T_Temple_Palette.png"), check_existing=True)
px = list(pal.pixels)

def swatch(hexcol):                      # nearest colour in the 4 x 4 palette
    want = [int(hexcol[i:i+2], 16) / 255 for i in (0, 2, 4)]
    def dist(i):
        x, y = i % 4 * 64 + 32, i // 4 * 64 + 32
        k = (y * 256 + x) * 4
        return sum((px[k + c] - want[c]) ** 2 for c in range(3)) + (px[k + 3] < 0.5) * 9
    return min(range(16), key=dist)

def finish(o, hexcol, bevel):
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel:
        m = o.modifiers.new("B", "BEVEL")
        m.width, m.segments = bevel, 2
        bpy.ops.object.modifier_apply(modifier=m.name)
    i = swatch(hexcol)
    for d in o.data.uv_layers[0].data:
        d.uv = ((i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4)
    o.data.uv_layers[0].name = "UVMap"
    o.data.materials.append(mat)
    return o

def join(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return o

def block(x, z, w, h, hexcol):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, z))
    o = bpy.context.object
    o.scale = (w, 0.46, h)
    return finish(o, hexcol, 0.07)

def border():                            # 2 m low edge, same grid as the floor
    return join([block(-0.66, 0.0, 0.64, 0.5, "F4C27E"), block(0.0, -0.05, 0.64, 0.4, "F5861F"),
                 block(0.66, 0.03, 0.64, 0.56, "FFD59A")], "SM_Border")

def rock():
    parts = []
    for loc, s in (((0, 0, 0.13), 0.2), ((0.24, -0.05, 0.08), 0.12)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=s, location=loc)
        o = bpy.context.object
        o.scale = (1.15, 1.0, 0.8)
        parts.append(finish(o, "F4C27E", 0.03))
    return join(parts, "SM_Rock")

def plant():
    parts = []
    for i in range(7):
        a = i * 2 * math.pi / 7
        r = 0.16 if i % 2 else 0.11
        h = 0.14 if i % 2 else 0.24
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, location=(r * math.cos(a), r * math.sin(a), h),
                                             rotation=(0, -0.8 if i % 2 else -1.1, a))
        o = bpy.context.object
        o.scale = (0.24, 0.1, 0.035)
        parts.append(finish(o, "7EC81E", 0))
    return join(parts, "SM_Plant")

mods = {"SM_Border": border(), "SM_Rock": rock(), "SM_Plant": plant()}

def export(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True,
                             path_mode="COPY", embed_textures=True)

for n, o in mods.items():
    export([o], n)

def place(n, x, y, z=0.0, turn=0.0, scale=1.0):
    o = mods[n].copy()
    bpy.context.scene.collection.objects.link(o)
    o.location, o.scale = (x, y, z), (scale,) * 3
    o.rotation_euler.z = math.radians(turn)
    return o

for p in (-2, 0, 2):
    place("SM_Border", p, -3.23)         # front edge
    if p < 2:
        place("SM_Border", 3.23, p, turn=90)
for x, y, s in ((-2.65, 2.65, 1.3), (-2.7, -0.5, 1.0), (0.4, 2.75, 0.9)):
    place("SM_Rock", x, y, turn=random.uniform(0, 360), scale=s)
for x, y, z, s in ((-2.5, 2.1, 0, 0.9), (-2.4, -2.55, 0, 1.2), (2.55, -2.55, 0, 1.3), (2.65, 2.35, 0, 1.0)):
    place("SM_Plant", x, y, z, random.uniform(0, 360), s)
for o in mods.values():
    bpy.data.objects.remove(o)
export(list(bpy.context.scene.collection.all_objects), "TempleRoom")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_room.blend"))
print("ROOM objects", len(bpy.context.scene.objects))
