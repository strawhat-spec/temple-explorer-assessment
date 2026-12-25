import bpy, os, math, random

# Patch 3: doorway (mirrored arch) and pillar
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


def mesh(name, verts, faces, m, bevel):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    return finish(o, m, bevel)

def prism(points, y0, y1, m, bevel=0.03):
    n = len(points)
    v = [(x, y0, z) for x, z in points] + [(x, y1, z) for x, z in points]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh("prism", v, f, m, bevel)

def doorway():
    p = []
    cz, r0, r1 = 1.6, 0.54, 0.92
    for s in (-1, 1):                       # same parts on both sides
        x = 0.73 * s
        p.append(box((x, 0, 0.2), (0.54, 0.6, 0.4), SAND, 0.07))
        p.append(box((x, 0, 0.89), (0.38, 0.42, 0.98), SAND, 0.05))
        p.append(box((x, 0, 1.49), (0.54, 0.56, 0.22), ORANGE, 0.05))
        for i, m in enumerate((TEAL, TEAL, SAND2)):
            a0, a1 = math.radians(i * 27), math.radians(26.6 + i * 27)
            pts = [(s * r * math.cos(a), cz + r * math.sin(a))
                   for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            p.append(prism(pts, -0.22, 0.22, m, 0.018))
    key = [(-0.19, 2.08), (0.19, 2.08), (0.29, 2.38), (0.17, 2.62), (-0.17, 2.62), (-0.29, 2.38)]
    p.append(prism(key, -0.29, 0.29, YELLOW))
    gem = [(0, 2.2), (0.13, 2.36), (0.11, 2.5), (-0.11, 2.5), (-0.13, 2.36)]
    p.append(prism(gem, -0.33, -0.28, ORANGE, 0.012))
    p.append(box((0, -0.16, 0.07), (0.92, 0.5, 0.14), DARK, 0.03))   # steps
    p.append(box((0, 0.08, 0.18), (0.92, 0.3, 0.14), DARK, 0.03))
    return join(p, "SM_Doorway")

def cone(z, r1, r2, h, m, bevel=0.02):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r1, radius2=r2, depth=h, location=(0, 0, z))
    return finish(bpy.context.object, m, bevel)

def zigzag(z, r, up, n=8):
    out = []
    for i in range(n):
        a = [2 * math.pi * (i + k) / n for k in (0, 0.5, 1)]
        zb, zt = (z - 0.1, z + 0.1) if up else (z + 0.1, z - 0.1)
        v = [(rad * math.cos(t), rad * math.sin(t), h)
             for rad in (r - 0.02, r + 0.02) for t, h in zip(a, (zb, zt, zb))]
        f = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        out.append(mesh("zig", v, f, YELLOW, 0))
    return out

def pillar():
    p = [box((0, 0, 0.15), (0.86, 0.86, 0.3), ORANGE, 0.07),
         cone(0.36, 0.38, 0.38, 0.12, YELLOW),
         cone(0.54, 0.35, 0.34, 0.24, TEAL),
         cone(0.71, 0.37, 0.37, 0.1, YELLOW),
         cone(1.15, 0.31, 0.25, 0.78, SAND2),
         cone(1.58, 0.29, 0.29, 0.08, YELLOW),
         cone(1.74, 0.29, 0.34, 0.24, TEAL),
         cone(1.92, 0.33, 0.39, 0.12, ORANGE),
         box((0, 0, 2.14), (0.9, 0.9, 0.32), SAND2, 0.1)]
    p += zigzag(0.53, 0.35, True) + zigzag(1.75, 0.32, False)
    return join(p, "SM_Pillar")

objs = [doorway(), pillar()]
for o in objs:
    o.data.calc_loop_triangles()
    print("TRIS", o.name, len(o.data.loop_triangles), [round(v, 2) for v in o.dimensions])
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True)
objs[0].location.x, objs[1].location.x = -0.8, 1.2
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "temple_patch3.blend"))
