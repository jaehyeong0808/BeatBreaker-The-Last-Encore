import unreal, math
# (2026-12-13, handover 63) Real hit reactions for Eve / Kane in the fights.
# The old MM_HitReact_*_Mixamo clips showed a T-pose: the UE mannequin rifle hit reacts are ADDITIVE (base = their own frame 0),
# so retargeting them as they were left only the legs moving. Here:
#   1. copy each source with additive switched off (= the full rifle pose clip), retarget that to leon_Skeleton (RTG_Manny_to_Mixamo)
#   2. per bone, delta(f) = full(f) * full(0)^-1 (local space, = what the additive held), scaled by GAIN, faded out at the end
#   3. result(f) = delta(f) * H2H_Idle_Mixamo(frame 0)  -> starts and ends exactly in the fight stance the fight returns to
# Also the team's BB_Leon_HitReact_Head (Mixamo mocap) the same way (delta from its own first frame onto the stance).
# (a clip left half-written by a failed run stays broken: the script deletes and remakes every output)
# Output: /Game/BeatBreaker/Characters/Anims/Fight/HitReact/BB_HR_* . Re-runnable.
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
M = unreal.MathLibrary
MAN = "/Game/Characters/Mannequins/Anims/Rifle/HitReact/"
DST = "/Game/BeatBreaker/Characters/Anims/Fight/HitReact"
TMP = DST + "/Src"
STANCE = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Fight/H2H_Idle_Mixamo")
leon = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon")
rtg = unreal.load_asset("/Game/BeatBreaker/Characters/Retarget/RTG_Manny_to_Mixamo")
srcm = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
ar = unreal.AssetRegistryHelpers.get_asset_registry()

# (source, output name, gain, hips translation gain)
JOBS = [
    ("MM_HitReact_Front_Lgt_01", "BB_HR_Light_A", 1.6, 1.0),
    ("MM_HitReact_Front_Lgt_02", "BB_HR_Light_B", 1.5, 1.0),
    ("MM_HitReact_Front_Lgt_03", "BB_HR_Light_C", 1.6, 1.0),
    ("MM_HitReact_Front_Med_01", "BB_HR_Med", 1.5, 1.0),
    ("MM_HitReact_Front_Hvy_01", "BB_HR_Heavy", 1.15, 1.0),
]
TEAM_HEAD = "/Game/BeatBreaker/Characters/Leon/Anims/Team/BB_Leon_HitReact_Head"

# ---- 1. full (non-additive) copies, retargeted ----
full = {}
need = []
for src, out, g, hg in JOBS:
    fp = TMP + "/" + src + "_Full"
    mx = TMP + "/" + src + "_Full_Mx"
    if eal.does_asset_exist(mx):
        full[out] = unreal.load_asset(mx)
        continue
    if not eal.does_asset_exist(fp):
        eal.duplicate_asset(MAN + src, fp)
    a = unreal.load_asset(fp)
    a.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_NONE)
    eal.save_asset(fp)
    need.append((out, fp, mx))
if need:
    datas = [ar.get_asset_by_object_path(fp + "." + fp.split("/")[-1]) for _, fp, _ in need]
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(datas, srcm, leon, rtg, "", "", "", "_Mx", False, True)
    for out, fp, mx in need:
        n = fp.split("/")[-1] + "_Mx"
        hit = None
        for d in res:
            p = str(d.package_name) if hasattr(d, "package_name") else d.get_path_name().split(".")[0]
            if p.split("/")[-1] == n:
                hit = p
        if hit is None:
            raise RuntimeError("retarget output not found for " + n + " in " + str([str(getattr(d, "package_name", d)) for d in res]))
        if hit != mx:
            eal.save_asset(hit)
            eal.rename_asset(hit, mx)
        eal.save_asset(mx)
        full[out] = unreal.load_asset(mx)
        print("retargeted", mx)

ref = unreal.AnimPoseExtensions.get_reference_pose(leon.skeleton)
BONES = [str(b) for b in unreal.AnimPoseExtensions.get_bone_names(ref)]
IDQ = unreal.Quat(0, 0, 0, 1)


def scale_q(q, s):
    """rotation q scaled to s times its angle"""
    if q.w < 0:
        q = unreal.Quat(-q.x, -q.y, -q.z, -q.w)
    w = max(-1.0, min(1.0, q.w))
    ang = 2.0 * math.acos(w)
    sn = math.sqrt(max(0.0, 1.0 - w * w))
    if sn < 1e-6 or ang < 1e-5:
        return IDQ
    ax = (q.x / sn, q.y / sn, q.z / sn)
    h = ang * s * 0.5
    return unreal.Quat(ax[0] * math.sin(h), ax[1] * math.sin(h), ax[2] * math.sin(h), math.cos(h))


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def bake(src, out, gain, hips_gain, fade_from=0.62):
    dst = DST + "/" + out
    if eal.does_asset_exist(dst):
        eal.delete_asset(dst)
    if True:
        eal.duplicate_asset(STANCE.get_path_name().split(".")[0], dst)
    seq = unreal.load_asset(dst)
    n = AL.get_num_keys(src)
    base = {b: AL.get_bone_pose_for_frame(STANCE, b, 0, False) for b in BONES}
    f0 = {b: AL.get_bone_pose_for_frame(src, b, 0, False) for b in BONES}
    ctrl = seq.controller
    ctrl.open_bracket("bake hit react", False)
    ctrl.set_frame_rate(unreal.FrameRate(30, 1), False)
    ctrl.set_number_of_frames(unreal.FrameNumber(n - 1), False)
    peak = 0.0
    for b in BONES:
        P, R, S = [], [], []
        for f in range(n):
            u = f / max(1.0, n - 1.0)
            w = 1.0 - smooth((u - fade_from) / (1.0 - fade_from)) if u > fade_from else 1.0
            tf = AL.get_bone_pose_for_frame(src, b, f, False)
            r0 = f0[b].rotation
            d = M.multiply_quat_quat(tf.rotation, unreal.Quat(-r0.x, -r0.y, -r0.z, r0.w))
            d = scale_q(d, gain * w)
            if b in ("Hips",):
                peak = max(peak, 2.0 * math.degrees(math.acos(min(1.0, abs(d.w)))))
            q = M.multiply_quat_quat(d, base[b].rotation)
            t = base[b].translation
            if b == "Hips":
                dt = tf.translation - f0[b].translation
                t = unreal.Vector(t.x + dt.x * hips_gain * w, t.y + dt.y * hips_gain * w, t.z + dt.z * hips_gain * w)
            P.append(t); R.append(q); S.append(unreal.Vector(1, 1, 1))
        if not ctrl.set_bone_track_keys(b, P, R, S, False):
            print("FAILED", b)
    ctrl.close_bracket(False)
    try:
        AL.remove_all_animation_notify_tracks(seq)
    except Exception:
        pass
    seq.set_editor_property("enable_root_motion", False)
    eal.save_asset(dst)
    print("baked %-16s frames %d len %.2f hips peak %.1f deg" % (out, n, seq.get_play_length(), peak))
    return seq


for src, out, g, hg in JOBS:
    bake(full[out], out, g, hg)
bake(unreal.load_asset(TEAM_HEAD), "BB_HR_Head", 1.0, 0.6, fade_from=0.55)
