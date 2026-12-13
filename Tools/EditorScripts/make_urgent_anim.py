# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 2026-12-11: the accident-day flashback line "리온, 제어 장치에서 손 떼!" played over a calm talk gesture.
# Builds BB_Kane_UrgentShout (re-runnable): from MM_Idle_Mixamo, Kane snaps into an urgent pose -
# chest leans forward, head pushed forward (shouting), right arm thrown out toward Rion (stop / hands off),
# left arm up by the head (things are falling), small tremble, a second push on "손 떼!".
# Upper-body FK is recomputed so the arm IK starts from the leaned shoulders.
# Mesh space: forward +Y, Kane's right side -X, up +Z. Root motion / root lock off.
import unreal, math
AP = unreal.AnimPoseExtensions
ML = unreal.MathLibrary
opts = unreal.AnimPoseEvaluationOptions()
DST = "/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_UrgentShout"
idle = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
LENGTH_SRC = "/Game/BeatBreaker/Characters/Anims/Fight/TalkGesture_Dramatic02_Mixamo"
W = unreal.AnimPoseSpaces.WORLD
LO = unreal.AnimPoseSpaces.LOCAL

if not unreal.EditorAssetLibrary.does_asset_exist(DST):
    unreal.EditorAssetLibrary.duplicate_asset(LENGTH_SRC, DST)
a = unreal.load_asset(DST)
a.set_editor_property("enable_root_motion", False)
a.set_editor_property("force_root_lock", False)
nk = unreal.AnimationLibrary.get_num_keys(a)
L = a.get_play_length()
print("container", L, "s", nk, "keys")


def V(x, y, z): return unreal.Vector(x, y, z)
def add(p, q): return unreal.Vector(p.x + q.x, p.y + q.y, p.z + q.z)
def sub(p, q): return unreal.Vector(p.x - q.x, p.y - q.y, p.z - q.z)
def mul(p, s): return unreal.Vector(p.x * s, p.y * s, p.z * s)
def dot(p, q): return p.x * q.x + p.y * q.y + p.z * q.z
def length(p): return math.sqrt(dot(p, p))
def norm(p): return mul(p, 1.0 / max(length(p), 1e-6))
def lerp(p, q, s): return add(p, mul(sub(q, p), s))
def qmul(x, y): return ML.multiply_quat_quat(x, y)
def qinv(x): return x.inversed()
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)
def tilt(forward_deg, side_deg=0.0):
    """World rotation that tips 'up' toward +Y (forward) / -X (Kane's right)."""
    f = math.radians(forward_deg)
    s = math.radians(side_deg)
    to = norm(V(-math.sin(s), math.sin(f), math.cos(f) * math.cos(s)))
    return ML.quat_find_between_vectors(V(0, 0, 1), to)
def turn(yaw_deg):
    return ML.quat_from_axis_and_angle(V(0, 0, 1), math.radians(yaw_deg)) if hasattr(ML, "quat_from_axis_and_angle") else unreal.Quat(V(0, 0, 1), math.radians(yaw_deg))

PARENT = {"Spine": "hips", "Spine1": "Spine", "Spine2": "Spine1", "Neck": "Spine2", "Head": "Neck",
          "RightShoulder": "Spine2", "RightArm": "RightShoulder", "RightForeArm": "RightArm", "RightHand": "RightForeArm",
          "LeftShoulder": "Spine2", "LeftArm": "LeftShoulder", "LeftForeArm": "LeftArm", "LeftHand": "LeftForeArm"}
ORDER = ["Spine", "Spine1", "Spine2", "Neck", "Head", "RightShoulder", "RightArm", "RightForeArm", "RightHand",
         "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"]


def onset(t):      # snaps into the pose fast
    return smooth((t - 0.12) / 0.3)

def push(t):       # second push on "손 떼!"
    return smooth((t - 1.15) / 0.18) * (1.0 - 0.6 * smooth((t - 1.6) / 0.6))

def tremble(t, k):
    return math.sin(t * 31.0 + k) * 0.6 + math.sin(t * 47.0 + 2 * k) * 0.4


def ik(A, E, H, target, pole, shC, armC0, foreC0, handC0):
    l1, l2 = length(sub(E, A)), length(sub(H, E))
    d = min(max(length(sub(target, A)), 5.0), l1 + l2 - 0.5)
    dr = norm(sub(target, A))
    ca = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - ca * ca, 0.0))
    P = norm(sub(pole, mul(dr, dot(pole, dr))))
    E2 = add(add(A, mul(dr, ca)), mul(P, h))
    T2 = add(A, mul(dr, d))
    q1 = ML.quat_find_between_vectors(sub(E, A), sub(E2, A))
    armC = qmul(q1, armC0)
    fv = q1.rotate_vector(sub(H, E))
    q2 = ML.quat_find_between_vectors(fv, sub(T2, E2))
    foreC = qmul(q2, qmul(q1, foreC0))
    handC = qmul(q2, qmul(q1, handC0))
    return qmul(qinv(shC), armC), qmul(qinv(armC), foreC), qmul(qinv(foreC), handC), armC, foreC


ip0 = AP.get_anim_pose_at_time(idle, 0.0, opts)
bones = [str(b) for b in AP.get_bone_names(ip0)]
tracks = {b: ([], [], []) for b in bones}
for i in range(nk):
    t = L * i / (nk - 1)
    ip = AP.get_anim_pose_at_time(idle, t, opts)
    local = {b: AP.get_bone_pose(ip, b, LO) for b in bones}
    rots = {b: local[b].rotation for b in bones}
    trans = {b: local[b].translation for b in bones}
    w = onset(t)
    pu = push(t)
    tr = tremble(t, 0.0) * w

    # extra world rotations per bone (applied at the bone, children follow)
    extra = {
        "Spine": tilt(4.0 * w + 2.0 * pu + 0.5 * tr, -2.0 * w),
        "Spine1": tilt(5.0 * w + 3.0 * pu + 0.5 * tr),
        "Spine2": tilt(4.0 * w + 2.0 * pu, 1.5 * w),
        "Neck": tilt(6.0 * w + 3.0 * pu),            # head pushed forward
        "Head": tilt(-9.0 * w - 2.0 * pu + 0.8 * tr),  # chin up: shouting across the stage
    }
    hipsC = AP.get_bone_pose(ip, "hips", W)
    CR = {"hips": hipsC.rotation}
    CT = {"hips": hipsC.translation}
    for b in ORDER:
        p = PARENT[b]
        CT[b] = add(CT[p], CR[p].rotate_vector(trans[b]))
        c = qmul(CR[p], rots[b])
        if b in extra:
            c = qmul(extra[b], c)
        CR[b] = c
        rots[b] = qmul(qinv(CR[p]), c)

    if w > 0.0:
        # right arm thrown out toward Rion: forward, a little to the right, just under shoulder height
        A = CT["RightArm"]
        reach = add(A, V(-6.0 + 1.5 * tr, 50.0 + 9.0 * pu, -10.0 + 2.0 * pu + 1.2 * tr))
        Eo = add(CT["RightArm"], CR["RightArm"].rotate_vector(trans["RightForeArm"]))
        foreC0 = qmul(CR["RightArm"], local["RightForeArm"].rotation)
        Ho = add(Eo, foreC0.rotate_vector(trans["RightHand"]))
        handC0 = qmul(foreC0, local["RightHand"].rotation)
        T = lerp(Ho, reach, w)
        ra, rf, rh, _, _ = ik(A, Eo, Ho, T, V(-1.0, -0.2, -0.8), CR["RightShoulder"], CR["RightArm"], foreC0, handC0)
        rots["RightArm"], rots["RightForeArm"], rots["RightHand"] = ra, rf, rh

        # left arm up by the head, forearm across above the brow (debris)
        A = CT["LeftArm"]
        guard = add(CT["Head"], V(10.0 + tr, 22.0, 16.0 + 1.5 * tr))
        Eo = add(CT["LeftArm"], CR["LeftArm"].rotate_vector(trans["LeftForeArm"]))
        foreC0 = qmul(CR["LeftArm"], local["LeftForeArm"].rotation)
        Ho = add(Eo, foreC0.rotate_vector(trans["LeftHand"]))
        handC0 = qmul(foreC0, local["LeftHand"].rotation)
        T = lerp(Ho, guard, smooth((t - 0.2) / 0.35))
        la, lf, lh, _, _ = ik(A, Eo, Ho, T, V(1.0, -0.3, -0.2), CR["LeftShoulder"], CR["LeftArm"], foreC0, handC0)
        rots["LeftArm"], rots["LeftForeArm"], rots["LeftHand"] = la, lf, lh

    for b in bones:
        tracks[b][0].append(local[b].translation)
        tracks[b][1].append(rots[b])
        tracks[b][2].append(local[b].scale3d)

ctrl = a.get_editor_property("controller")
for b in bones:
    p, r, s = tracks[b]
    ctrl.set_bone_track_keys(b, p, r, s, True)
unreal.EditorAssetLibrary.save_loaded_asset(a, False)
for t in (0.0, 0.3, 0.6, 1.3, 2.0, L):
    p = AP.get_anim_pose_at_time(a, t, opts)
    r = AP.get_bone_pose(p, "RightHand", W).translation
    l = AP.get_bone_pose(p, "LeftHand", W).translation
    hd = AP.get_bone_pose(p, "Head", W).translation
    print("urgent t=%.2f R (%.0f,%.0f,%.0f) L (%.0f,%.0f,%.0f) head (%.0f,%.0f,%.0f)" % (t, r.x, r.y, r.z, l.x, l.y, l.z, hd.x, hd.y, hd.z))
# [AI] 끝
