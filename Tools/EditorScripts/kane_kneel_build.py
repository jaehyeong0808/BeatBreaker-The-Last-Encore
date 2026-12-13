# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-12) Kane's beaten kneel for the end of the Kane fight / cutscene 04, built from Mixamo "Livershot Knockdown"
# (MX_K_Livershot, converted by mixamo04_import + mixamo04_retarget) and the stairs clip.
#   MX_K_DefeatFall    liver shot -> down on one knee, bent over, hand on the floor (0 - 1.40 s of the clip; holds)
#   MX_K_KneelTired    loop: stays down and breathes hard (the clip's own down frames 0.95 - 1.40 s, rocked like breaths)
#   MX_K_KneelLookUpIn  0.8 s: same breathing, head and neck lift toward the one in front of him
#   MX_K_KneelLookUp   loop: breathing with the head up (continues the phase of LookUpIn)
#   MX_K_StandUpTired  pushes himself up (the clip's rise, slowed), then eases into MM_Idle_Mixamo's pose
#   MX_K_StairsUpLoop  Mixamo "Ascending Stairs" (in place) with its 43 cm/cycle climb taken out of the hips:
#                      the cue moves the actor up the steps instead (so it loops)
# Re-runnable (overwrites the keys of the built assets).
D = "/Game/BeatBreaker/Characters/Anims/Story/CS03/"
AP = unreal.AnimPoseExtensions
opt = unreal.AnimPoseEvaluationOptions()
LOC = unreal.AnimPoseSpaces.LOCAL
W = unreal.AnimPoseSpaces.WORLD
eal = unreal.EditorAssetLibrary
FPS = 30.0

src = unreal.load_asset(D + "MX_K_Livershot")
stairs = unreal.load_asset(D + "MX_K_StairsUp")
idle = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
skel = src.get_editor_property("skeleton")
ref = AP.get_reference_pose(skel)
bones = [str(b) for b in AP.get_bone_names(ref)]
parent = {}
for b in bones:
    p = AP.get_parent_bone_name(ref, b) if hasattr(AP, "get_parent_bone_name") else None
    parent[b] = str(p) if p else None


def q(r):
    return (r.w, r.x, r.y, r.z)


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def qinv(a):
    return (a[0], -a[1], -a[2], -a[3])


def nlerp(a, b, t):
    if sum(x * y for x, y in zip(a, b)) < 0:
        b = tuple(-x for x in b)
    r = tuple(x + (y - x) * t for x, y in zip(a, b))
    n = math.sqrt(sum(x * x for x in r))
    return tuple(x / n for x in r)


def axis_angle(ax, deg):
    h = math.radians(deg) * 0.5
    s = math.sin(h)
    return (math.cos(h), ax[0] * s, ax[1] * s, ax[2] * s)


def sample(anim, t):
    """local pose {bone: (translation tuple, rotation quat)} + world rotations for the neck chain"""
    p = AP.get_anim_pose_at_time(anim, max(0.0, min(t, anim.get_play_length())), opt)
    out = {}
    for b in bones:
        tr = AP.get_bone_pose(p, b, LOC)
        v = tr.translation
        out[b] = [(v.x, v.y, v.z), q(tr.rotation)]
    wr = {b: q(AP.get_bone_pose(p, b, W).rotation) for b in TRACK}
    return out, wr


# (2026-12-12 v3) world-space rotation edits on the upper-body chain, children follow their parents
TRACK = ("Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder")
PARENT = {"Spine1": "Spine", "Spine2": "Spine1", "Neck": "Spine2", "Head": "Neck", "LeftShoulder": "Spine2", "RightShoulder": "Spine2"}
KIDS = {"Spine1": ("Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder"), "Spine2": ("Neck", "Head", "LeftShoulder", "RightShoulder"),
        "Neck": ("Head",), "Head": (), "LeftShoulder": (), "RightShoulder": ()}


def rot_world(pose, wr, bone, d):
    """rotate bone by the world (component) rotation d; keeps wr current for the bones below it"""
    if abs(d[0]) > 0.999999:
        return
    wr[bone] = qmul(d, wr[bone])
    for k in KIDS[bone]:
        wr[k] = qmul(d, wr[k])
    pose[bone][1] = qmul(qinv(wr[PARENT[bone]]), wr[bone])


def lift_head(pose, wr, deg):
    """pitch neck + head up by deg (component +X axis; mesh forward is +Y, so +angle tilts the face up)"""
    if abs(deg) < 0.01:
        return pose
    rot_world(pose, wr, "Neck", axis_angle((1, 0, 0), deg * 0.45))
    rot_world(pose, wr, "Head", axis_angle((1, 0, 0), deg * 0.55))
    return pose


def blend(a, b, t):
    out = {}
    for bn in bones:
        ta, ra = a[bn]
        tb, rb = b[bn]
        out[bn] = [tuple(x + (y - x) * t for x, y in zip(ta, tb)), nlerp(ra, rb, t)]
    return out


def write(name, frames):
    path = D + name
    a = unreal.load_asset(path)
    if a is None:
        a = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name, D[:-1], src)
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("build " + name), False)
    ctrl.set_frame_rate(unreal.FrameRate(30, 1), False)
    ctrl.set_number_of_frames(unreal.FrameNumber(len(frames) - 1), False)
    for b in bones:
        ctrl.set_bone_track_keys(b, [unreal.Vector(*f[b][0]) for f in frames], [unreal.Quat(f[b][1][1], f[b][1][2], f[b][1][3], f[b][1][0]) for f in frames],
                                 [unreal.Vector(1, 1, 1)] * len(frames), False)
    ctrl.close_bracket(False)
    eal.save_asset(a.get_path_name())
    print(name, "keys", unreal.AnimationLibrary.get_num_keys(a), "len %.2f" % a.get_play_length())
    return a


def head_z(anim, t):
    p = AP.get_anim_pose_at_time(anim, t, opt)
    return AP.get_bone_pose(p, "Head", W).translation.z


# --- the fall: clip 0 - 1.40 s
DOWN_END = 1.40
write("MX_K_DefeatFall", [sample(src, i / FPS)[0] for i in range(int(DOWN_END * FPS) + 1)])

# --- breathing (2026-12-12 v2): the v1 loop rocked the whole body between two clip frames and looked like swaying.
# Now the body holds the down pose of the fall's last frame; only the chest rises and sinks (Spine1 pitch) with a slow,
# heavy breath: quick inhale, long exhale, 1.6 s per breath, 3 breaths per loop.
# (2026-12-12 v3, user: still "cuts") The v2 curve jumped from 0 to 1 at the start of every exhale (a pop per breath)
# and only one bone moved. Now: a smooth curve (zero speed at both ends of inhale and exhale), deeper breaths that
# vary a little from breath to breath, and the whole upper body takes part — lower and upper chest open, shoulders
# rise, the head lags a touch behind. 4 breaths per loop, the loop ends exactly where it starts.
BREATH = 1.3
INHALE = 0.42                    # share of a breath spent breathing in
DEPTH = (1.0, 0.82, 1.12, 0.9)   # per-breath depth (back to breath 0 at the loop seam)
CHEST = 3.4                      # degrees, Spine1 (lower chest)
UPPER = 2.0                      # degrees, Spine2 (upper chest)
SHOULDER = 2.6                   # degrees, clavicles up
NOD = 1.4                        # degrees, head dips on the exhale


def breath_amt(u):
    """0 = breathed out, 1 = full inhale; C1-continuous"""
    k = int(u // BREATH) % len(DEPTH)
    ph = (u % BREATH) / BREATH
    v = 0.5 - 0.5 * math.cos(math.pi * ph / INHALE) if ph < INHALE else 0.5 + 0.5 * math.cos(math.pi * (ph - INHALE) / (1 - INHALE))
    return v * DEPTH[k]


SH_SIGN = 1.0   # set by the check below (which way "up" is for the clavicles)


def breathe(pose, wr, amt, lag_amt=None):
    lag_amt = amt if lag_amt is None else lag_amt
    rot_world(pose, wr, "Spine1", axis_angle((1, 0, 0), CHEST * amt))      # chest opens: bent back lifts a little (+X pitch = up)
    rot_world(pose, wr, "Spine2", axis_angle((1, 0, 0), UPPER * amt))
    rot_world(pose, wr, "LeftShoulder", axis_angle((0, 1, 0), -SH_SIGN * SHOULDER * amt))
    rot_world(pose, wr, "RightShoulder", axis_angle((0, 1, 0), SH_SIGN * SHOULDER * amt))
    rot_world(pose, wr, "Head", axis_angle((1, 0, 0), NOD * (lag_amt - 0.5)))
    return pose


# which sign lifts the left clavicle: compare the left arm height in component space for +/- rotation
def _probe():
    global SH_SIGN
    import copy
    base, wr0 = sample(src, DOWN_END)
    res = []
    for s in (1.0, -1.0):
        SH_SIGN = s
        pose, wr = copy.deepcopy(base), dict(wr0)
        rot_world(pose, wr, "LeftShoulder", axis_angle((0, 1, 0), -s * 20.0))
        # forward kinematics for LeftShoulder -> LeftArm: arm offset rotated by the new shoulder world rotation
        t = pose["LeftArm"][0]
        w = wr["LeftShoulder"]
        v = qmul(qmul(w, (0.0, t[0], t[1], t[2])), qinv(w))
        res.append((v[3], s))
    SH_SIGN = max(res)[1]
    print("clavicle lift sign", SH_SIGN, res)


_probe()


LOOP = BREATH * len(DEPTH)


def lagged(u):
    return breath_amt((u - 0.12) % LOOP)


import copy
_BASE = sample(src, DOWN_END)


def down_pose():
    return copy.deepcopy(_BASE[0]), dict(_BASE[1])


def breath_at(pose, wr, u):
    return breathe(pose, wr, breath_amt(u % LOOP), lagged(u))


n = int(round(LOOP * FPS))
fr = []
for i in range(n + 1):
    pose, wr = down_pose()
    fr.append(breath_at(pose, wr, i / FPS))
write("MX_K_KneelTired", fr)

# --- look up: head and neck lift 0 -> 42 deg over 0.8 s, same breathing (continues the breath phase)
LIFT = 42.0
IN = 0.8
fr = []
for i in range(int(IN * FPS) + 1):
    u = i / FPS
    k = u / IN
    k = k * k * (3 - 2 * k)
    pose, wr = down_pose()
    fr.append(breath_at(lift_head(pose, wr, LIFT * k), wr, u))
write("MX_K_KneelLookUpIn", fr)
fr = []
for i in range(n + 1):
    u = IN + i / FPS
    pose, wr = down_pose()
    fr.append(breath_at(lift_head(pose, wr, LIFT), wr, u))
write("MX_K_KneelLookUp", fr)
# --- stand up: clip rise 1.45 -> 2.13 s at 0.55x, head lift fading out, then 0.5 s ease into the idle pose
RISE_A, RISE_B, SLOW = 1.45, 2.13, 0.55
fr = []
dur = (RISE_B - RISE_A) / SLOW
for i in range(int(dur * FPS) + 1):
    u = i / FPS
    k = min(1.0, u / 0.5)
    pose, wr = sample(src, RISE_A + u * SLOW)
    fr.append(lift_head(pose, wr, LIFT * (1 - k * k * (3 - 2 * k))))
last = fr[-1]
idle0 = sample(idle, 0.0)[0]
for i in range(1, int(0.5 * FPS) + 1):
    k = i / (0.5 * FPS)
    fr.append(blend(last, idle0, k * k * (3 - 2 * k)))
write("MX_K_StandUpTired", fr)

# --- stairs: take the climb out of the hips (linear trend of the cycle)
L = stairs.get_play_length()
nk = unreal.AnimationLibrary.get_num_keys(stairs)
z0 = sample(stairs, 0.0)[0]["Hips"][0][2]
z1 = sample(stairs, L)[0]["Hips"][0][2]
fr = []
for i in range(nk):
    t = L * i / (nk - 1)
    pose = sample(stairs, t)[0]
    hx, hy, hz = pose["Hips"][0]
    pose["Hips"][0] = (hx, hy, hz - (z1 - z0) * (t / L))
    fr.append(pose)
write("MX_K_StairsUpLoop", fr)
print("stairs climb per cycle %.1f cm in %.2f s (hips local z)" % (z1 - z0, L))

# checks: head heights along the chain (continuity)
for nm, t in (("MX_K_DefeatFall", 1.40), ("MX_K_KneelTired", 0.0), ("MX_K_KneelTired", 0.7), ("MX_K_KneelLookUpIn", 0.8),
              ("MX_K_KneelLookUp", 0.0), ("MX_K_StandUpTired", 0.0), ("MX_K_StandUpTired", 99.0)):
    a = unreal.load_asset(D + nm)
    tt = min(t, a.get_play_length())
    p = AP.get_anim_pose_at_time(a, tt, opt)
    hd = AP.get_bone_pose(p, "Head", W).translation
    top = AP.get_bone_pose(p, "HeadTop_End", W).translation
    print("%-20s t%.2f head(%.0f,%.0f,%.0f) top-head(%.1f,%.1f,%.1f)" % (nm, tt, hd.x, hd.y, hd.z, top.x - hd.x, top.y - hd.y, top.z - hd.z))
pi = AP.get_anim_pose_at_time(idle, 0.0, opt)
hd = AP.get_bone_pose(pi, "Head", W).translation
print("idle head(%.0f,%.0f,%.0f)" % (hd.x, hd.y, hd.z))
# [AI] 끝
