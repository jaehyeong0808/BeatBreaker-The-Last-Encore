# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-13, handover 57) "arms hanging down sink into the body": the retargeted idles hang the hands ~22 cm from the body
# axis, inside the jackets / hoodie / sweater of our characters. These copies open both upper arms at the shoulder
# (rotation about the forward axis, the side that moves the hand OUT), the rest of the motion unchanged.
#   BB_Idle_ArmsOut   <- Retargeted/MM_Idle_Mixamo    (Leon / Kane standing idle)
#   BB_Stand_ArmsOut  <- Fight/Standing_Idle_Mixamo   (Eve standing idle)
#   BB_E_Rejected_AO  <- CS07/MX_E_Rejected           (Eve's shoulders-drop)
# and BB_Kane_SitListen (Kane listening on the drum throne instead of a frozen drumming pose, see kane_listen).
# Re-runnable.
AN = "/Game/BeatBreaker/Characters/Anims/"
D = AN + "Story/CS07/"
eal = unreal.EditorAssetLibrary
AP = unreal.AnimPoseExtensions
opt = unreal.AnimPoseEvaluationOptions()
W = unreal.AnimPoseSpaces.WORLD
LOC = unreal.AnimPoseSpaces.LOCAL


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def qt(q):
    return (q.w, q.x, q.y, q.z)


def uq(q):
    return unreal.Quat(q[1], q[2], q[3], q[0])


def qaxis(ax, ay, az, deg):
    h = math.radians(deg) * 0.5
    s = math.sin(h)
    return (math.cos(h), ax * s, ay * s, az * s)


def set_w(p, b, loc, rot):
    t = unreal.Transform()
    t.set_editor_property("translation", loc)
    t.set_editor_property("rotation", rot)
    r = AP.set_bone_pose(p, t, b, W)
    return r if r is not None else p


def lateral(p, side):
    h = AP.get_bone_pose(p, side + "Hand", W).translation
    c = AP.get_bone_pose(p, "Hips", W).translation
    return abs(h.x - c.x)


def open_arms(p, deg, signs):
    for side in ("Left", "Right"):
        aw = AP.get_bone_pose(p, side + "Arm", W)
        p = set_w(p, side + "Arm", aw.translation, uq(qmul(qaxis(0, 1, 0, signs[side] * deg), qt(aw.rotation))))
    return p


def make(src_path, dst_path, deg):
    if eal.does_asset_exist(dst_path):
        eal.delete_asset(dst_path)
    a = eal.duplicate_asset(src_path, dst_path)
    src = unreal.load_asset(src_path)
    p0 = AP.get_anim_pose_at_time(src, 0.0, opt)
    signs = {}
    for side in ("Left", "Right"):
        base = lateral(p0, side)
        test = {s: lateral(open_arms(p0, deg, {"Left": s if side == "Left" else 0, "Right": s if side == "Right" else 0}), side) for s in (1, -1)}
        signs[side] = 1 if test[1] > test[-1] else -1
    skel = a.get_editor_property("skeleton")
    bones = [str(b) for b in AP.get_bone_names(AP.get_reference_pose(skel))]
    nk = unreal.AnimationLibrary.get_num_keys(a)
    L = a.get_play_length()
    keys = {b: ([], [], []) for b in bones}
    for i in range(nk):
        t = L * i / max(nk - 1, 1)
        p = open_arms(AP.get_anim_pose_at_time(src, t, opt), deg, signs)
        for b in bones:
            lt = AP.get_bone_pose(p, b, LOC)
            keys[b][0].append(lt.translation)
            keys[b][1].append(lt.rotation)
            keys[b][2].append(unreal.Vector(1, 1, 1))
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("armsout"), False)
    for b in bones:
        ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], False)
    ctrl.close_bracket(False)
    eal.save_loaded_asset(a, False)
    q0 = AP.get_anim_pose_at_time(a, 0.0, opt)
    print("%s: %d keys, open %.0f deg, hands from body axis L %.1f -> %.1f  R %.1f -> %.1f" % (
        dst_path.split("/")[-1], nk, deg, lateral(p0, "Left"), lateral(q0, "Left"), lateral(p0, "Right"), lateral(q0, "Right")))


def kane_listen():
    """BB_Kane_SitListen: Kane stays on the throne and listens (he stopped drumming when Leon came in): the seated first
    frame of BB_Kane_SitToStand_IP (sticks resting on his knees) with slow breathing (one cycle per clip, loops cleanly; play
    it at ~0.5) and his head and chest turned to his left, toward Leon and Eve."""
    src_path = D + "BB_Kane_SitToStand_IP"
    dst_path = D + "BB_Kane_SitListen"
    if eal.does_asset_exist(dst_path):
        eal.delete_asset(dst_path)
    a = eal.duplicate_asset(src_path, dst_path)
    src = unreal.load_asset(src_path)
    base = AP.get_anim_pose_at_time(src, 0.0, opt)
    skel = a.get_editor_property("skeleton")
    bones = [str(b) for b in AP.get_bone_names(AP.get_reference_pose(skel))]
    nk = unreal.AnimationLibrary.get_num_keys(a)
    keys = {b: ([], [], []) for b in bones}
    for i in range(nk):
        ph = 2.0 * math.pi * i / max(nk - 1, 1)
        p = base
        # chest: turn 12 deg to his left (component +X side = the character's left; a turn about Z by a negative angle moves
        # the front toward +X) and breathe (pitch about the lateral axis)
        sw = AP.get_bone_pose(p, "Spine2", W)
        p = set_w(p, "Spine2", sw.translation, uq(qmul(qaxis(0, 0, 1, -12.0), qmul(qaxis(1, 0, 0, 1.3 * math.sin(ph)), qt(sw.rotation)))))
        hw = AP.get_bone_pose(p, "Head", W)
        p = set_w(p, "Head", hw.translation, uq(qmul(qaxis(0, 0, 1, -30.0 + 2.0 * math.sin(ph + 1.0)), qmul(qaxis(1, 0, 0, -1.0 * math.sin(ph)), qt(hw.rotation)))))
        for b in bones:
            lt = AP.get_bone_pose(p, b, LOC)
            keys[b][0].append(lt.translation)
            keys[b][1].append(lt.rotation)
            keys[b][2].append(unreal.Vector(1, 1, 1))
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("listen"), False)
    for b in bones:
        ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], False)
    ctrl.close_bracket(False)
    eal.save_loaded_asset(a, False)
    print("BB_Kane_SitListen: %d keys, len %.2f" % (nk, a.get_play_length()))


kane_listen()
make(AN + "Retargeted/MM_Idle_Mixamo", D + "BB_Idle_ArmsOut", 9.0)
make(AN + "Fight/Standing_Idle_Mixamo", D + "BB_Stand_ArmsOut", 9.0)
make(D + "MX_E_Rejected", D + "BB_E_Rejected_AO", 7.0)
# [AI] 끝
