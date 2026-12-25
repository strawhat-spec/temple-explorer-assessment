import bpy, os, math, random

# Patch 2: floor tile (colours + base) and 4 m wall with sun panel and leaves
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT = os.path.dirname(os.path.abspath(__file__))
random.seed(4)

def mat(name, hexcol):
    m = bpy.data.materials.new(name)
    c = [int(hexcol[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    m.diffuse_color = (*lin, 1)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = 0.75
    return m

SAND, SAND2, DARK = mat("Sand", "F4C27E"), mat("SandLight", "FFD59A"), mat("SandDark", "B9783F")
TEAL, ORANGE, YELLOW = mat("Teal", "1F9A8A"), mat("Orange", "F5861F"), mat("Yellow", "FFC021")
LEAF = mat("Leaf", "7EC81E")

def finish(o, m, bevel):
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width, b.segments = bevel, 2
        bpy.ops.object.modifier_apply(modifier=b.name)
    o.data.materials.append(m)
    return o

def box(loc, size, m, bevel=0.05, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    return finish(o, m, bevel)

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

def floor():
    p = [box((0, 0, -0.2), (1.9, 1.9, 0.18), DARK, 0.02)]
    for x in (-0.5, 0.5):
        for y in (-0.5, 0.5):
            p.append(box((x, y, -0.06), (0.98, 0.98, 0.12), SAND2, 0.035))
    for s, m in ((-0.5, ORANGE), (0.5, TEAL)):
        p.append(box((s, -0.96, -0.23), (0.96, 0.1, 0.22), m, 0.025))
        p.append(box((0.96, s, -0.23), (0.1, 0.96, 0.22), m, 0.025))
    return join(p, "SM_FloorTile")

def wall():
    # 4 m wide, 2 m tall, base centre at the origin, front faces -Y
    p = []
    rows = [[1.0, 1.0, 1.0, 1.0], [0.6, 0.6, 1.6, 0.6, 0.6],
            [0.7, 0.5, 1.6, 0.5, 0.7], [0.8, 0.8, 0.8, 0.8, 0.8]]
    for r, widths in enumerate(rows):
        x = -2.0
        for w in widths:
            if not (r in (1, 2) and w == 1.6):   # hole for the panel
                p.append(box((x + w / 2, random.uniform(-0.02, 0.02), 0.25 + r * 0.5),
                             (w - 0.02, 0.42, 0.48), random.choice((SAND, SAND, SAND2)), 0.07))
            x += w
    p.append(box((0, 0.05, 1.0), (1.6, 0.3, 1.02), TEAL, 0.03))        # frame
    p.append(box((0, -0.12, 1.02), (1.3, 0.1, 0.82), SAND2, 0.03))     # plate
    p.append(box((0, -0.19, 0.53), (1.75, 0.18, 0.14), ORANGE, 0.03))  # ledge
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.2, depth=0.08,
                                        location=(0, -0.19, 1.02), rotation=(math.pi / 2, 0, 0))
    p.append(finish(bpy.context.object, YELLOW, 0.015))
    for i in range(8):
        a = i * math.pi / 4
        p.append(box((0.29 * math.sin(a), -0.18, 1.02 + 0.29 * math.cos(a)),
                     (0.09, 0.07, 0.13), ORANGE, 0.015, (0, a, 0)))
    for cx in (-1.55, 1.55):                                           # leaves
        for k in range(14):
            top = k < 5
            x = cx + random.uniform(-0.28, 0.28) * (1 if top else 0.6)
            z = 2.05 if top else 2.0 - (k - 4) * 0.1
            y = random.uniform(-0.2, 0.1) if top else -0.27
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, location=(x, y, z),
                rotation=(0 if top else 1.2, random.uniform(-0.7, 0.7), random.uniform(-0.5, 0.5)))
            o = bpy.context.object
            o.scale = (0.12, 0.2, 0.04)
            p.append(finish(o, LEAF, 0))
    return join(p, "SM_Wall")

objs = [floor(), wall()]
for o in objs:
    o.data.calc_loop_triangles()
    print("TRIS", o.name, len(o.data.loop_triangles), [round(v, 2) for v in o.dimensions])
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True)

# lay out side by side for viewing (exports above stay at the origin)
objs[0].location = (0, -2.0, 0.34)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_patch2.blend"))
