import bpy, os

# Patch 1: 2x2 m floor tile (Temple Explorer)
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT = os.path.dirname(os.path.abspath(__file__))

def mat(name, hexcol):
    m = bpy.data.materials.new(name)
    c = [int(hexcol[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    m.diffuse_color = (*lin, 1)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = 0.8
    return m

sand = mat("Sand", "EBB97A")
parts = []
for x in (-0.5, 0.5):
    for y in (-0.5, 0.5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, -0.125))
        o = bpy.context.object
        o.scale = (0.98, 0.98, 0.25)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bev = o.modifiers.new("Bevel", "BEVEL")
        bev.width, bev.segments = 0.04, 2
        bpy.ops.object.modifier_apply(modifier=bev.name)
        o.data.materials.append(sand)
        parts.append(o)

bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
tile = bpy.context.object
tile.name = "SM_FloorTile"
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

tile.data.calc_loop_triangles()
print("Triangles:", len(tile.data.loop_triangles), "Size:", tuple(round(v, 3) for v in tile.dimensions))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_patch1.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "SM_FloorTile.fbx"), use_selection=True)
