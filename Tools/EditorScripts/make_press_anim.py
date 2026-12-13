# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 2026-12-11: no "press a button" clip in the project -> build one (re-runnable).
# BB_Kane_PressButton = MM_Idle_Mixamo for the whole body; the right arm is solved with a two-bone IK so the right
# hand reaches forward to a wall button at chest height, gives a short push, holds, and returns to the idle pose.
# Mesh space: forward +Y, Kane's right side -X, feet at z=0. Root motion / root lock off (root bone is "hips").
import unreal, math
AP = unreal.AnimPoseExtensions
ML = unreal.MathLibrary
opts = unreal.AnimPoseEvaluationOptions()
DST = "/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_PressButton"
SRC_LEN = "/Game/BeatBreaker/Characters/Anims/Fight/Paired_PushShove_Att_Mixamo"   # 1.27 s container, same skeleton
idle = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
PRE = (-12.0, 36.0, 133.0)     # hand just short of the button
PRESS = (-12.0, 45.0, 132.0)   # finger on the button
POLE = (-1.0, -0.3, -1.0)      # elbow goes down and out

if not unreal.EditorAssetLibrary.does_asset_exist(DST):
    unreal.EditorAssetLibrary.duplicate_asset(SRC_LEN, DST)
a = unreal.load_asset(DST)
a.set_editor_property("enable_root_motion", False)
a.set_editor_property("force_root_lock", False)
nk = unreal.AnimationLibrary.get_num_keys(a)
L = a.get_play_length()

def V(t): return unreal.Vector(t[0], t[1], t[2])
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

def weight(t):
    if t < 0.48:
        return smooth((t - 0.1) / 0.38)
    if t < 0.84:
        return 1.0
    return 1.0 - smooth((t - 0.84) / 0.4)

def press(t):
    return smooth((t - 0.5) / 0.12) * (1.0 - smooth((t - 0.72) / 0.1))

ip0 = AP.get_anim_pose_at_time(idle, 0.0, opts)
bones = [str(b) for b in AP.get_bone_names(ip0)]
tracks = {b: ([], [], []) for b in bones}
W = unreal.AnimPoseSpaces.WORLD
LO = unreal.AnimPoseSpaces.LOCAL
for i in range(nk):
    t = L * i / (nk - 1)
    ip = AP.get_anim_pose_at_time(idle, t, opts)
    local = {b: AP.get_bone_pose(ip, b, LO) for b in bones}
    rots = {b: local[b].rotation for b in bones}
    w = weight(t)
    if w > 0.0:
        sh = AP.get_bone_pose(ip, "RightShoulder", W)
        arm = AP.get_bone_pose(ip, "RightArm", W)
        fore = AP.get_bone_pose(ip, "RightForeArm", W)
        hand = AP.get_bone_pose(ip, "RightHand", W)
        A, E, H = arm.translation, fore.translation, hand.translation
        l1, l2 = length(sub(E, A)), length(sub(H, E))
        goal = lerp(V(PRE), V(PRESS), press(t))
        T = lerp(H, goal, w)
        T = add(T, unreal.Vector(0.0, 8.0 * math.sin(math.pi * w), 0.0))   # arc forward, not through the hip
        d = min(max(length(sub(T, A)), 5.0), l1 + l2 - 0.5)
        dr = norm(sub(T, A))
        ca = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
        h = math.sqrt(max(l1 * l1 - ca * ca, 0.0))
        pole = V(POLE)
        P = norm(sub(pole, mul(dr, dot(pole, dr))))
        E2 = add(add(A, mul(dr, ca)), mul(P, h))
        T2 = add(A, mul(dr, d))
        q1 = ML.quat_find_between_vectors(sub(E, A), sub(E2, A))
        armC = qmul(q1, arm.rotation)
        fv = q1.rotate_vector(sub(H, E))
        q2 = ML.quat_find_between_vectors(fv, sub(T2, E2))
        foreC = qmul(q2, qmul(q1, fore.rotation))
        handC = qmul(q2, qmul(q1, hand.rotation))
        rots["RightArm"] = qmul(qinv(sh.rotation), armC)
        rots["RightForeArm"] = qmul(qinv(armC), foreC)
        rots["RightHand"] = qmul(qinv(foreC), handC)
    for b in bones:
        tracks[b][0].append(local[b].translation)
        tracks[b][1].append(rots[b])
        tracks[b][2].append(local[b].scale3d)
ctrl = a.get_editor_property("controller")
for b in bones:
    p, r, s = tracks[b]
    ctrl.set_bone_track_keys(b, p, r, s, True)
unreal.EditorAssetLibrary.save_loaded_asset(a, False)
for t in (0.0, 0.3, 0.5, 0.6, 0.7, 0.9, 1.1, L):
    p = AP.get_anim_pose_at_time(a, t, opts)
    v = AP.get_bone_pose(p, "RightHand", W).translation
    e = AP.get_bone_pose(p, "RightForeArm", W).translation
    print("press t=%.2f RightHand (%.0f, %.0f, %.0f) elbow (%.0f, %.0f, %.0f)" % (t, v.x, v.y, v.z, e.x, e.y, e.z))
# [AI] 끝
