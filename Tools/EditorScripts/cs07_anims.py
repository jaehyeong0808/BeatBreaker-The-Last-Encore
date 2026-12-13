# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-13) Cutscene 07 (main-stage reunion): clips made from the Mixamo downloads (mixamo07_import -> mixamo07_retarget first).
#   BB_Eve_TurnRight_IP   Eve's sad right turn with the turn taken OUT of the hips (in place): the cue turns the actor instead
#                         (a turn baked in the clip would snap back when the next clip starts).
#   BB_Kane_SitToStand_IP Kane gets up from the drum throne without the 45 cm forward drift (he would walk into his kit).
#   BB_Eve_KeysStand      Eve playing the keyboard STANDING: Mixamo "Piano Playing" is seated, so the legs/hips come from the
#                         standing idle, the upper body from the piano clip, bent forward so the hands land on the keys
#                         (keys 97 cm above the stage, ~30 cm in front of her).
# Re-runnable (each output is rebuilt from its source clip).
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
    return (aw * bw - ax * bx - ay * by - az * bz,
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw)


def qt(q):
    return (q.w, q.x, q.y, q.z)


def uq(q):
    return unreal.Quat(q[1], q[2], q[3], q[0])


def qinv(a):
    return (a[0], -a[1], -a[2], -a[3])


def qaxis(ax, ay, az, deg):
    h = math.radians(deg) * 0.5
    s = math.sin(h)
    return (math.cos(h), ax * s, ay * s, az * s)


def rotz(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return unreal.Vector(v.x * c - v.y * s, v.x * s + v.y * c, v.z)


def fresh(src, dst):
    if eal.does_asset_exist(dst):
        eal.delete_asset(dst)
    return eal.duplicate_asset(src, dst)


def write_keys(a, keys, bones):
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("cs07"), False)
    for b in bones:
        ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], False)
    ctrl.close_bracket(False)
    eal.save_loaded_asset(a, False)


def bake(a, fn):
    """rebuild every key of clip a: fn(i, t, pose) -> new pose (component-space edits); writes local keys"""
    skel = a.get_editor_property("skeleton")
    bones = [str(b) for b in AP.get_bone_names(AP.get_reference_pose(skel))]
    nk = unreal.AnimationLibrary.get_num_keys(a)
    L = a.get_play_length()
    keys = {b: ([], [], []) for b in bones}
    for i in range(nk):
        t = L * i / max(nk - 1, 1)
        p = fn(i, t, AP.get_anim_pose_at_time(a, t, opt))
        for b in bones:
            lt = AP.get_bone_pose(p, b, LOC)
            keys[b][0].append(lt.translation)
            keys[b][1].append(lt.rotation)
            keys[b][2].append(unreal.Vector(1, 1, 1))
    write_keys(a, keys, bones)
    return bones


def set_w(p, b, loc, rot):
    t = unreal.Transform()
    t.set_editor_property("translation", loc)
    t.set_editor_property("rotation", rot)
    r = AP.set_bone_pose(p, t, b, W)
    return r if r is not None else p


def yaw_of(q):
    """heading of the hips: angle of the hips' rotated +Y... measured as the rotator yaw of the world quat"""
    return uq(q).rotator().yaw


# ---------------- 1. Eve's turn, in place ----------------
turn = fresh(D + "MX_E_SadTurnRight", D + "BB_Eve_TurnRight_IP")
src = unreal.load_asset(D + "MX_E_SadTurnRight")
p0 = AP.get_anim_pose_at_time(src, 0.0, opt)
h0 = qt(AP.get_bone_pose(p0, "Hips", W).rotation)
yaws = []


def unturn(i, t, p):
    hw = AP.get_bone_pose(p, "Hips", W)
    d = qmul(qt(hw.rotation), qinv(h0))
    dy = uq(d).rotator().yaw
    yaws.append(dy)
    r = qaxis(0, 0, 1, -dy)
    # everything below the hips follows (they are children); only the hips change
    return set_w(p, "Hips", rotz(hw.translation, -dy), uq(qmul(r, qt(hw.rotation))))


bake(turn, unturn)
print("BB_Eve_TurnRight_IP: turn removed %.1f deg (len %.2f)" % (yaws[-1], turn.get_play_length()))

# ---------------- 2. Kane stands up, in place ----------------
stand = fresh(D + "MX_K_SitToStand", D + "BB_Kane_SitToStand_IP")
src = unreal.load_asset(D + "MX_K_SitToStand")
s0 = AP.get_bone_pose(AP.get_anim_pose_at_time(src, 0.0, opt), "Hips", W).translation


def undrift(i, t, p):
    hw = AP.get_bone_pose(p, "Hips", W)
    tr = unreal.Vector(s0.x, s0.y, hw.translation.z)
    return set_w(p, "Hips", tr, hw.rotation)


bake(stand, undrift)
print("BB_Kane_SitToStand_IP: drift removed (len %.2f)" % stand.get_play_length())

# ---------------- 3. Eve plays the keys standing ----------------
piano = unreal.load_asset(D + "MX_E_PianoRun")
idle = unreal.load_asset(AN + "Retargeted/MM_Idle_Mixamo")
IL = idle.get_play_length()
LEGS = ["LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "LeftToe_End", "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase", "RightToe_End"]
TARGET_Z = 214.4 + 2.5 - 117.0     # key tops above the stage floor (actor origin)
TARGET_FWD = 33.0                  # keys about 33 cm in front of her


def compose(t, bend, lift):
    pp = AP.get_anim_pose_at_time(piano, t, opt)
    ip = AP.get_anim_pose_at_time(idle, t % IL, opt)
    hp = AP.get_bone_pose(pp, "Hips", W)
    hi = AP.get_bone_pose(ip, "Hips", W)
    # hips at standing height, piano orientation (keeps the torso square to the keys)
    out = set_w(pp, "Hips", unreal.Vector(hp.translation.x, hp.translation.y, hi.translation.z + lift), hp.rotation)
    # legs: the standing idle's world rotations (vertical legs), whatever the hips do
    for b in LEGS:
        try:
            w = AP.get_bone_pose(ip, b, W)
        except Exception:
            continue
        out = set_w(out, b, AP.get_bone_pose(out, b, W).translation, w.rotation)
    # lean the upper body forward over the keys: rotate the Spine about the lateral axis (component X)
    sw = AP.get_bone_pose(out, "Spine", W)
    out = set_w(out, "Spine", sw.translation, uq(qmul(qaxis(1, 0, 0, bend), qt(sw.rotation))))
    return out


def hands(p):
    l = AP.get_bone_pose(p, "LeftHand", W).translation
    r = AP.get_bone_pose(p, "RightHand", W).translation
    return (l.z + r.z) * 0.5, (l.y + r.y) * 0.5


# pick the lean: try both signs, keep the one that brings the hands down to the keys
best = None
for bend in [x * 2.0 for x in range(-20, 21)]:
    hz, hy = hands(compose(1.0, bend, 0.0))
    err = abs(hz - TARGET_Z) + 0.3 * abs(hy - TARGET_FWD)
    if best is None or err < best[0]:
        best = (err, bend, hz, hy)
_, BEND, hz, hy = best
print("keys: lean %.0f deg -> hands z %.1f (target %.1f) fwd %.1f (target %.1f)" % (BEND, hz, TARGET_Z, hy, TARGET_FWD))
keys_anim = fresh(D + "MX_E_PianoRun", D + "BB_Eve_KeysStand")
bake(keys_anim, lambda i, t, p: compose(t, BEND, 0.0))
pk = AP.get_anim_pose_at_time(keys_anim, 2.0, opt)
print("BB_Eve_KeysStand len %.2f, hands at 2 s: z %.1f fwd %.1f, hips z %.1f, L foot z %.1f" % (
    keys_anim.get_play_length(), hands(pk)[0], hands(pk)[1], AP.get_bone_pose(pk, "Hips", W).translation.z,
    AP.get_bone_pose(pk, "LeftFoot", W).translation.z))
# [AI] 끝
