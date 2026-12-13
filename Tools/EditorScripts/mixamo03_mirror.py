import unreal
# (2026-12-12) Mixamo "Reacting" (surprised, looks RIGHT) -> mirrored copy MX_L_Reacting_SurprisedL (looks LEFT),
# because in cutscene 03 Kane's voice comes from Leon's left. Same mirror math as loco_mirror_left. Re-runnable.
D = "/Game/BeatBreaker/Characters/Anims/Story/CS03/"
SRC, DST = D + "MX_L_Reacting_Surprised", D + "MX_L_Reacting_SurprisedL"
eal = unreal.EditorAssetLibrary
opt = unreal.AnimPoseEvaluationOptions()
W = unreal.AnimPoseSpaces.WORLD
LOC = unreal.AnimPoseSpaces.LOCAL
AP = unreal.AnimPoseExtensions

def swap(n):
    if n.startswith("Left"):
        return "Right" + n[4:]
    if n.startswith("Right"):
        return "Left" + n[5:]
    return n

def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz,
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw)

def qt(q):
    return (q.w, q.x, q.y, q.z)

def qinv(a):
    return (a[0], -a[1], -a[2], -a[3])

def refl(a):
    return (a[0], a[1], -a[2], -a[3])

dst = unreal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC, DST)   # in use by the cutscene: overwrite keys
src = unreal.load_asset(SRC)
skel = src.get_editor_property("skeleton")
ref = AP.get_reference_pose(skel)
bones = [str(b) for b in AP.get_bone_names(ref)]
refw = {b: AP.get_bone_pose(ref, b, W) for b in bones}
plane = (refw["LeftUpLeg"].translation.x + refw["RightUpLeg"].translation.x) * 0.5
nk = unreal.AnimationLibrary.get_num_keys(src)
L = src.get_play_length()
keys = {b: ([], [], []) for b in bones}
for i in range(nk):
    p = AP.get_anim_pose_at_time(src, L * i / (nk - 1), opt)
    world = {b: AP.get_bone_pose(p, b, W) for b in bones}
    out = p
    for b in bones:
        c = swap(b) if swap(b) in world else b
        tc = world[c]
        d = qmul(qt(tc.rotation), qinv(qt(refw[c].rotation)))
        q = qmul(refl(d), qt(refw[b].rotation))
        t = unreal.Transform()
        t.set_editor_property("translation", unreal.Vector(2 * plane - tc.translation.x, tc.translation.y, tc.translation.z))
        t.set_editor_property("rotation", unreal.Quat(q[1], q[2], q[3], q[0]))
        t.set_editor_property("scale3d", tc.scale3d)
        r = AP.set_bone_pose(out, t, b, W)
        if r is not None:
            out = r
    for b in bones:
        lt = AP.get_bone_pose(out, b, LOC)
        keys[b][0].append(lt.translation); keys[b][1].append(lt.rotation); keys[b][2].append(lt.scale3d)
ctrl = dst.get_editor_property("controller")
for b in bones:
    ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], True)
eal.save_loaded_asset(dst, False)
for a in (src, dst):
    ys = []
    for t in (0.0, 1.0, 1.5):
        hd = AP.get_bone_pose(AP.get_anim_pose_at_time(a, t, opt), "Head", W).rotation.rotator()
        ys.append(round(hd.yaw))
    print(a.get_name(), "len %.2f head yaw at 0/1/1.5s" % a.get_play_length(), ys)
