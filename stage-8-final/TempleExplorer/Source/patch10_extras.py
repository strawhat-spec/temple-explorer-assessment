import bpy, os, math, random

# Patch 10: torches, chest, pots, sun tile and a separate bonus room file
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "temple_room.blend"))
random.seed(7)
mat = bpy.data.materials["M_Temple"]
pal = next(n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE")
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


SAND, DARK, TEAL, ORANGE, YELLOW = "F4C27E", "B9783F", "1F9A8A", "F5861F", "FFC021"

def box(loc, size, c, bevel=0.03, turn=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, turn))
    o = bpy.context.object
    o.scale = size
    return finish(o, c, bevel)

def cone(loc, r1, r2, h, c, n=12):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h, location=loc)
    return finish(bpy.context.object, c, 0.012 if r2 > 0.02 else 0)

def torch():
    return join([cone((0, 0, 0.06), 0.18, 0.15, 0.12, DARK), cone((0, 0, 0.55), 0.06, 0.08, 0.9, DARK),
                 cone((0, 0, 1.07), 0.1, 0.19, 0.18, TEAL), cone((0, 0, 1.32), 0.15, 0.0, 0.36, ORANGE, 8),
                 cone((0, -0.06, 1.26), 0.1, 0.0, 0.26, YELLOW, 8)], "SM_Torch")

def chest():
    p = [box((0, 0, 0.2), (0.8, 0.5, 0.4), DARK, 0.05), box((0, 0, 0.47), (0.84, 0.54, 0.18), ORANGE, 0.08),
         box((0, -0.28, 0.36), (0.14, 0.05, 0.18), YELLOW, 0.015)]
    p += [box((x, 0, 0.3), (0.08, 0.57, 0.56), YELLOW, 0.015) for x in (-0.3, 0.3)]
    return join(p, "SM_Chest")

def pot():
    return join([cone((0, 0, 0.09), 0.14, 0.22, 0.18, ORANGE), cone((0, 0, 0.27), 0.22, 0.13, 0.18, ORANGE),
                 cone((0, 0, 0.19), 0.228, 0.228, 0.05, TEAL), cone((0, 0, 0.4), 0.11, 0.15, 0.08, YELLOW)], "SM_Pot")

def suntile():
    p = [box((0, 0, 0.006), (0.98, 0.98, 0.012), TEAL, 0), cone((0, 0, 0.018), 0.22, 0.22, 0.016, YELLOW, 20)]
    for i in range(8):
        a = i * math.pi / 4
        p.append(box((0.33 * math.cos(a), 0.33 * math.sin(a), 0.018), (0.14, 0.08, 0.014), ORANGE, 0, a))
    return join(p, "SM_SunTile")

mods = {"SM_Torch": torch(), "SM_Chest": chest(), "SM_Pot": pot(), "SM_SunTile": suntile()}

def export(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True,
                             path_mode="COPY", embed_textures=True)

for n, o in mods.items():
    export([o], n)

def place(n, x, y, turn=0, z=0):
    o = mods[n].copy()
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z)
    o.rotation_euler.z = math.radians(turn)

# clear the rock that sits where the chest goes
for o in list(bpy.context.scene.objects):
    if o.name.startswith("SM_Rock") and o.location.x < -2.5 and o.location.y > 2.4:
        bpy.data.objects.remove(o)
place("SM_Chest", -2.45, 2.55, 45)
place("SM_Torch", 0.72, 2.72)
place("SM_Torch", 2.72, 2.1)
place("SM_Pot", -2.65, 1.35)
place("SM_Pot", -2.6, 0.8, 30)
place("SM_SunTile", -0.5, -0.5)
for o in mods.values():
    bpy.data.objects.remove(o)
export(list(bpy.context.scene.collection.all_objects), "TempleRoom")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_room.blend"))
print("ROOM", len(bpy.context.scene.objects))

# bonus: second room on the left, joined by a doorway, saved in its own file
room = list(bpy.context.scene.objects)
for o in room:
    left_room = not (o.name.startswith("SM_Border") and o.location.x > 3)
    if left_room:
        c = o.copy()
        bpy.context.scene.collection.objects.link(c)
        c.location.x -= 6.0
door = next(o for o in room if o.name.startswith("SM_Doorway")).copy()
bpy.context.scene.collection.objects.link(door)
door.location, door.rotation_euler.z = (-3.22, -2, 0), math.radians(90)
for o in room:
    if o.name.startswith("SM_Pillar"):
        o.location = (-2.65, -0.55, 0)
    elif o.name.startswith("SM_Rock") and o.location.x < -2.5:
        bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_bonus_two_rooms.blend"), copy=True)
print("BONUS", len(bpy.context.scene.objects))
