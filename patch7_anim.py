import bpy, os, math
from mathutils import Matrix, Vector

# Patch 7: Idle, Walk, Run loops, in place, 30 fps (needs explorer_rig.blend)
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "explorer_rig.blend"))
scene = bpy.context.scene
scene.render.fps = 30
arm, hero = bpy.data.objects["RIG_Explorer"], bpy.data.objects["SK_Explorer"]

def rot(name, x=0, y=0, z=0):
    pb = arm.pose.bones[name]
    R = pb.bone.matrix_local.to_3x3()
    world = (Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y")
             @ Matrix.Rotation(math.radians(x), 3, "X"))
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (R.inverted() @ world @ R).to_quaternion()

def move_hips(z):
    pb = arm.pose.bones["hips"]
    pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, z))

def pose(kind, t):
    a = 2 * math.pi * t
    if kind == "Idle":
        rot("spine", x=1.5 * math.sin(a))
        rot("head", x=-2 * math.sin(a - 0.6), z=6 * math.sin(a))
        for s, side in ((1, "L"), (-1, "R")):
            rot("upper_arm." + side, y=s * (12 + 3 * math.sin(a)))
            rot("forearm." + side, x=-6 - 3 * math.sin(a))
            rot("thigh." + side)
            rot("shin." + side)
        return -0.008 * (1 - math.cos(a))
    run = kind == "Run"
    leg, knee, swing, elbow = (48, 85, 55, 75) if run else (28, 45, 30, 20)
    lean = 14 if run else 4
    rot("spine", x=lean, z=(9 if run else 5) * math.sin(a))
    rot("head", x=-lean * 0.7, z=-(7 if run else 4) * math.sin(a))
    for s, side, off in ((1, "L", 0.0), (-1, "R", math.pi)):
        p = a + off
        rot("thigh." + side, x=-leg * math.sin(p))
        rot("shin." + side, x=8 + knee * max(0.0, math.cos(p)))
        rot("upper_arm." + side, x=swing * math.sin(p), y=s * 14)
        rot("forearm." + side, x=-elbow - 10 * max(0.0, -math.sin(p)))
    return 0.07 * abs(math.sin(a)) if run else 0.0

def lowest():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = hero.evaluated_get(dg)
    me = ev.to_mesh()
    z = min((ev.matrix_world @ v.co).z for v in me.vertices)
    ev.to_mesh_clear()
    return z

arm.animation_data_create()
for kind, length in (("Idle", 60), ("Walk", 30), ("Run", 20)):
    act = bpy.data.actions.new(kind)
    act.use_fake_user = True
    arm.animation_data.action = act
    for f in range(length + 1):                    # last frame repeats the first
        extra = pose(kind, (f % length) / length)
        move_hips(0)
        bpy.context.view_layer.update()
        move_hips(extra - lowest())                # keep the boots on the floor
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f + 1, group=pb.name)
        arm.pose.bones["hips"].keyframe_insert("location", frame=f + 1, group="hips")
    print("ANIM", kind, "frames 1 -", length + 1)

arm.animation_data.action = bpy.data.actions["Idle"]
scene.frame_start, scene.frame_end = 1, 60
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "explorer_anim.blend"))
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
hero.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "SK_Explorer_Anim.fbx"), use_selection=True,
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0, path_mode="COPY", embed_textures=True)
