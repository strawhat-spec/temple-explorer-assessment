import bpy, os, math, random

# Patch 5: explorer character (vertex groups are named for the rig in patch 6)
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


SKIN, HAIR, LEATHER = mat("Skin", "F7B27A"), mat("Hair", "4A2412"), mat("Leather", "7A3A18")
PANTS, SHIRT, HAT = mat("Pants", "176E66"), mat("Shirt", "F8DDB0"), mat("Hat", "F7A823")
BLACK, WHITE, LENS = mat("Black", "24140F"), mat("White", "FFFFFF"), mat("Lens", "35D0C8")
parts = []

def add(o, bone):
    o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1.0, "REPLACE")
    parts.append(o)
    return o

def b(bone, loc, size, m, bev=0.03, rot=(0, 0, 0)):
    add(box(loc, size, m, 0, rot), bone)
    o = parts[-1]
    if bev:
        md = o.modifiers.new("B", "BEVEL")
        md.width, md.segments = bev, 1
        bpy.ops.object.modifier_apply(modifier=md.name)
    return o

def ball(bone, loc, scale, m, seg=10, ring=6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    return add(finish(o, m, 0), bone)

def tube(bone, a, c, r1, r2, m, n=10):
    from mathutils import Vector
    a, c = Vector(a), Vector(c)
    d = c - a
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=d.length,
        location=(a + c) / 2, rotation=d.to_track_quat("Z", "Y").to_euler())
    return add(finish(bpy.context.object, m, 0), bone)

def ring(bone, loc, R, r, m, rot=(0, 0, 0), n=14):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=n,
                                     minor_segments=4, location=loc, rotation=rot)
    return add(finish(bpy.context.object, m, 0), bone)

for s, side in ((1, "L"), (-1, "R")):
    x = 0.12 * s
    b("shin." + side, (x * 1.1, -0.05, 0.09), (0.235, 0.35, 0.18), LEATHER, 0.075)          # boot
    tube("shin." + side, (x, 0, 0.12), (x, 0, 0.25), 0.095, 0.095, LEATHER)
    tube("shin." + side, (x, 0, 0.23), (x, 0, 0.29), 0.11, 0.11, HAT)              # boot cuff
    tube("shin." + side, (x, 0, 0.28), (x, 0, 0.39), 0.085, 0.09, PANTS)
    tube("thigh." + side, (x, 0, 0.37), (x * 0.9, 0, 0.55), 0.092, 0.11, PANTS)
    sh, el, wr = (0.22 * s, 0, 0.8), (0.33 * s, 0, 0.67), (0.42 * s, 0, 0.56)
    ball("upper_arm." + side, sh, (0.085, 0.085, 0.085), SHIRT)
    tube("upper_arm." + side, sh, el, 0.075, 0.072, SHIRT)
    tube("forearm." + side, el, wr, 0.058, 0.055, SKIN)
    ball("forearm." + side, el, (0.066, 0.066, 0.066), SHIRT, 8, 5)
    ball("forearm." + side, (0.46 * s, 0, 0.51), (0.105, 0.095, 0.11), LEATHER, rot=(0, -0.7 * s, 0))
    ball("forearm." + side, (0.43 * s, -0.07, 0.5), (0.035, 0.035, 0.055), LEATHER, 8, 5)
    for k in (-0.05, 0.0, 0.05):
        ball("forearm." + side, (0.51 * s, k, 0.445), (0.032, 0.03, 0.055), LEATHER, 6, 4, (0, -0.6 * s, 0))
    tube("forearm." + side, (0.4 * s, 0, 0.585), (0.43 * s, 0, 0.545), 0.075, 0.075, LEATHER)

b("hips", (0, 0, 0.53), (0.38, 0.25, 0.14), PANTS, 0.05)
b("spine", (0, 0, 0.72), (0.36, 0.24, 0.3), SHIRT, 0.08)
for s in (1, -1):
    b("spine", (0.13 * s, -0.005, 0.71), (0.13, 0.265, 0.29), PANTS, 0.04)        # vest
    b("spine", (0.14 * s, -0.135, 0.74), (0.045, 0.02, 0.27), LEATHER, 0.006)     # strap
b("hips", (0, 0, 0.59), (0.405, 0.285, 0.07), LEATHER, 0.015)                      # belt
b("hips", (0, -0.15, 0.59), (0.11, 0.03, 0.09), HAT, 0.01)
b("hips", (0, -0.168, 0.59), (0.05, 0.012, 0.04), LEATHER, 0)
tube("spine", (0, -0.01, 0.84), (0, -0.01, 0.9), 0.16, 0.12, ORANGE, 12)            # scarf
for s in (1, -1):
    tube("spine", (0.07 * s, -0.15, 0.875), (0.01 * s, -0.18, 0.72), 0.11, 0.002, ORANGE, 4)

ball("head", (0, 0, 1.14), (0.31, 0.28, 0.28), SKIN, 18, 12)
ball("head", (0, 0.05, 1.18), (0.325, 0.27, 0.27), HAIR, 14, 9)
for x, z in ((-0.15, 1.3), (-0.05, 1.31), (0.06, 1.3)):
    ball("head", (x, -0.225, z), (0.09, 0.045, 0.05), HAIR, 8, 5)                  # fringe
for s in (1, -1):
    ball("head", (0.305 * s, 0, 1.11), (0.05, 0.045, 0.075), SKIN, 8, 6)           # ear
    ball("head", (0.11 * s, -0.264, 1.125), (0.06, 0.024, 0.085), BLACK, 10, 6)    # eye
    ball("head", (0.09 * s, -0.29, 1.16), (0.018, 0.008, 0.024), WHITE, 6, 4)
    b("head", (0.118 * s, -0.262, 1.245), (0.14, 0.035, 0.052), HAIR, 0.008, (0, -0.08 * s, 0))
for s in (1, -1):
    ball("head", (0.25 * s, -0.11, 1.23), (0.07, 0.09, 0.11), HAIR, 8, 5, (0, 0.35 * s, 0))
ball("head", (0, -0.285, 1.07), (0.032, 0.03, 0.027), SKIN, 8, 5)
smile = [(-0.065, -0.262, 1.022), (-0.025, -0.268, 0.999), (0.025, -0.268, 0.999), (0.065, -0.262, 1.022)]
for p0, p1 in zip(smile, smile[1:]):
    tube("head", p0, p1, 0.008, 0.008, LEATHER, 5)
hat_start = len(parts)

tube("head", (0, 0.02, 1.32), (0, 0.02, 1.37), 0.44, 0.43, HAT, 20)                 # brim
ball("head", (0, 0.02, 1.41), (0.315, 0.305, 0.29), HAT, 16, 10)                        # crown
tube("head", (0, 0.02, 1.37), (0, 0.02, 1.46), 0.328, 0.322, LEATHER, 18)            # band
for s in (1, -1):
    ring("head", (0.11 * s, -0.29, 1.46), 0.08, 0.028, LEATHER, (math.pi / 2, 0, 0))
    ball("head", (0.11 * s, -0.29, 1.46), (0.072, 0.03, 0.072), LENS, 10, 6)

from mathutils import Matrix, Vector
pivot = Vector((0, 0, 1.33))
tilt = Matrix.Translation(pivot + Vector((0, 0.015, 0.012))) @ Matrix.Rotation(math.radians(-13), 4, "X") @ Matrix.Translation(-pivot)
for o in parts[hat_start:]:
    o.data.transform(o.matrix_world.inverted() @ tilt @ o.matrix_world)
b("spine", (0, 0.22, 0.68), (0.39, 0.22, 0.35), LEATHER, 0.06)                       # backpack
b("spine", (0, 0.335, 0.74), (0.27, 0.045, 0.16), ORANGE, 0.015)
b("spine", (0, 0.365, 0.68), (0.08, 0.025, 0.08), HAT, 0.008)
tube("spine", (-0.23, 0.23, 0.9), (0.23, 0.23, 0.9), 0.1, 0.1, TEAL, 12)        # bedroll
for x in (-0.1, 0.1):
    ring("spine", (x, 0.23, 0.9), 0.102, 0.016, LEATHER, (0, math.pi / 2, 0), 12)

for x in (-0.232, 0.232):
    ring("spine", (x, 0.23, 0.9), 0.05, 0.009, PANTS, (0, math.pi / 2, 0), 10)
hero = join(parts, "SK_Explorer")
for poly in hero.data.polygons:
    poly.use_smooth = True
hero.data.set_sharp_from_angle(angle=math.radians(50))
hero.data.calc_loop_triangles()
print("TRIS", len(hero.data.loop_triangles), [round(v, 2) for v in hero.dimensions])
assert len(hero.data.loop_triangles) <= 5000, "Over the triangle limit"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "explorer_model.blend"))
