import bpy, os, math

# Patch 4: room from the modules (keep the four SM_*.fbx files in this folder)
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT = os.path.dirname(os.path.abspath(__file__))

def load(name):
    bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"))
    o = bpy.context.selected_objects[0]
    o.name = "SRC_" + name
    return o

src = {n: load(n) for n in ("SM_FloorTile", "SM_Wall", "SM_Doorway", "SM_Pillar")}

def place(name, x, y, z=0.0, turn=0):
    o = src[name].copy()           # linked mesh, so the module is reused
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z)
    o.rotation_euler.z += math.radians(turn)
    return o

for x in (-2, 0, 2):
    for y in (-2, 0, 2):
        place("SM_FloorTile", x, y)
place("SM_Wall", -1, 3.22)                 # back right, next to the corner
place("SM_Doorway", 2, 3.22)
place("SM_Wall", -3.22, 1, turn=90)        # back left, front faces into the room
place("SM_Pillar", -2.75, -1.75)
for o in src.values():
    bpy.data.objects.remove(o)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "TempleRoom.fbx"), use_selection=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_room.blend"))
print("OBJECTS", len(bpy.context.scene.objects))
