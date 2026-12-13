import unreal
# (2026-12-12) Step 2/3: convert the raw X Bot clips (mixamo03_import) to Leon's bone frames.
# Both reference poses are T-poses (leon_Skeleton ref = T-pose; MX_Z_TPose = Mixamo "T-Pose" read through the same
# import), so per bone, in component space:  target_world = X_world(t) * inv(X_world_TPose) * leon_ref_world
# (the motion relative to the T-pose is carried over, the bone-axis/roll difference cancels out).
# Bone lengths = leon's. Hips translation = raw * (leon hips height / X Bot T-pose hips height).
# Re-run mixamo03_import first if you run this twice (it converts whatever is in the clip).
D = "/Game/BeatBreaker/Characters/Anims/Story/CS03/"
NAMES = ["K_Angry_Idle", "K_AngryGesture", "K_AngryPoint", "K_HeadShake", "K_LookAway", "K_Yelling",
         "K_KneelDown", "K_KneelIdle1", "K_KneelIdle2", "K_StandUp",   # cutscene 04
         "L_LookDown", "L_Reacting_Surprised", "L_SadIdle", "L_Talk_AskOneHand", "L_Talk_AskTwoHands", "L_Talk_Explain"]
eal = unreal.EditorAssetLibrary
AP = unreal.AnimPoseExtensions
opt = unreal.AnimPoseEvaluationOptions()
W = unreal.AnimPoseSpaces.WORLD
LOC = unreal.AnimPoseSpaces.LOCAL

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

skel = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon_Skeleton")
ref = AP.get_reference_pose(skel)
bones = [str(b) for b in AP.get_bone_names(ref)]
ref_w = {b: qt(AP.get_ref_bone_pose(ref, b, W).rotation) for b in bones}
ref_l = {b: AP.get_ref_bone_pose(ref, b, LOC).translation for b in bones}
tpose = unreal.load_asset(D + "MX_Z_TPose")
tp = AP.get_anim_pose_at_time(tpose, 0.0, opt)
tp_w = {b: qt(AP.get_bone_pose(tp, b, W).rotation) for b in bones}
k = AP.get_ref_bone_pose(ref, "Hips", W).translation.z / AP.get_bone_pose(tp, "Hips", LOC).translation.z
off = {b: qmul(qinv(tp_w[b]), ref_w[b]) for b in bones}   # inv(X_T) * leon_ref
print("hips height scale %.3f" % k)

for n in NAMES:
    a = unreal.load_asset(D + "MX_" + n)
    nk = unreal.AnimationLibrary.get_num_keys(a); L = a.get_play_length()
    keys = {b: ([], [], []) for b in bones}
    for i in range(nk):
        p = AP.get_anim_pose_at_time(a, L * i / max(nk - 1, 1), opt)
        hips_t = AP.get_bone_pose(p, "Hips", LOC).translation
        xw = {b: qt(AP.get_bone_pose(p, b, W).rotation) for b in bones}
        out = p
        for b in bones:   # parents first
            q = qmul(xw[b], off[b])
            t = unreal.Transform()
            t.set_editor_property("translation", AP.get_bone_pose(out, b, W).translation)
            t.set_editor_property("rotation", unreal.Quat(q[1], q[2], q[3], q[0]))
            r = AP.set_bone_pose(out, t, b, W)
            if r is not None:
                out = r
        for b in bones:
            lr = AP.get_bone_pose(out, b, LOC).rotation
            keys[b][0].append(unreal.Vector(hips_t.x * k, hips_t.y * k, hips_t.z * k) if b == "Hips" else ref_l[b])
            keys[b][1].append(lr)
            keys[b][2].append(unreal.Vector(1, 1, 1))
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("retarget"), False)
    for b in bones:
        ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], False)
    ctrl.close_bracket(False)
    eal.save_asset(a.get_path_name())
    p0 = AP.get_anim_pose_at_time(a, 0.0, opt)
    toe = AP.get_bone_pose(p0, "LeftToeBase", W).translation - AP.get_bone_pose(p0, "LeftFoot", W).translation
    print(n, "keys", nk, "toe dir (%.2f %.2f %.2f)" % (toe.x / toe.length(), toe.y / toe.length(), toe.z / toe.length()),
          "hips z %.1f" % AP.get_bone_pose(p0, "Hips", W).translation.z)
