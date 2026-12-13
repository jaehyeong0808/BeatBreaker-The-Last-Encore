# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Opening cutscene animation for Rion (cutscene 01 "이브의 메시지", 2026-12-10).
# Base = MM_Idle_Mixamo (breathing, loops every 7.567 s). The left arm + fingers blend into the teammate's
# phone-holding pose (A_Rion_PhoneRef_Leon, retargeted from the Blender file) with eased weights, the head
# follows the phone, reacts to the noise and looks back up at the venue at the end.
# The section HOLD_START .. HOLD_START + IDLE_LEN loops seamlessly (the cutscene waits there for "확인").
# The last frame equals MM_Idle frame 0 with the arm back at idle, so the switch back to the anim blueprint
# does not pop.  Result: /Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening (leon_Skeleton, 30 fps).
import unreal, math

SRC_IDLE = "/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo"
SRC_REF = "/Game/BeatBreaker/Cutscene/Opening/A_Rion_PhoneRef_Leon"
DST = "/Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening"
FPS = 30.0

# ---- timeline (seconds, must match ABBOpeningCutscene) ----
RAISE = (1.0, 2.15)          # phone from the side up to the face
REACT = (11.0, 11.3)         # the file breaks into noise at 11.0 (attachment 5.0 s) -> startle, he looks up from the phone
REACT_BACK = (12.2, 13.0)    # "이브가…": looks back down at the phone, closer
HOLD_START = 14.6            # loop start (waiting for 확인)
LOWER = (0.0, 1.15)          # relative to LOWER_START
LOWER_START = HOLD_START + 0.0  # filled below
END_PAD = 2.6                # after the phone is down: arm settles, head up at the venue

A = unreal.AnimationLibrary
M = unreal.MathLibrary
eal = unreal.EditorAssetLibrary
idle = unreal.load_asset(SRC_IDLE)
ref = unreal.load_asset(SRC_REF)
IDLE_KEYS = A.get_num_keys(idle)
IDLE_LEN = (IDLE_KEYS - 1) / FPS
LOWER_START = HOLD_START + IDLE_LEN
TOTAL = LOWER_START + LOWER[1] + END_PAD
# idle phase offset so that the last frame is idle frame 0
OFFSET = TOTAL - math.ceil(TOTAL / IDLE_LEN) * IDLE_LEN
NFR = int(round(TOTAL * FPS)) + 1
print("idle len", IDLE_LEN, "total", TOTAL, "frames", NFR, "hold", HOLD_START, LOWER_START)

names = [str(n).lower() for n in A.get_animation_track_names(idle)]
skel_names = names
FINGERS = [n for n in names if n.lower().startswith("lefthand") and n.lower() != "lefthand"]
ARM = ["leftshoulder", "leftarm", "leftforearm", "lefthand"] + FINGERS
ARM_L = set(n.lower() for n in ARM)
CHAIN = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head"]

def smooth(a, b, t):
    if t <= a: return 0.0
    if t >= b: return 1.0
    x = (t - a) / (b - a)
    return x * x * x * (x * (x * 6 - 15) + 10)   # smootherstep

def pose(seq, bone, frame):
    return A.get_bone_pose_for_frame(seq, bone, frame, False)

def slerp(a, b, w):
    return M.quat_slerp(a, b, w) if hasattr(M, "quat_slerp") else unreal.Quat.slerp(a, b, w)

REF_DOWN, REF_UP = 2, 150
ref_down = {n: pose(ref, n, REF_DOWN).rotation for n in ARM + ["neck", "head"]}
ref_up = {n: pose(ref, n, REF_UP).rotation for n in ARM + ["neck", "head"]}
# 2026-12-10: the teammate's hand held the phone on an open, forward-facing palm. The raised arm / hand / fingers
# now come from the opening_grip script (phone back on the fingers, thumb along the left edge) when opening_grip.json exists.
import json, os
GRIP = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:\UE\BeatBreaker_1210_test\Asset_Test\Tools\ZoneA", "opening_grip.json")
if os.path.exists(GRIP):
    g = json.load(open(GRIP))["local"]
    for n, q in g.items():
        if n in ref_up:
            ref_up[n] = unreal.Quat(q[0], q[1], q[2], q[3])
    print("grip override", len(g), "bones from", GRIP)
# thumb taps the play button of the attachment (cutscene: TapAttachment at 5.53 s, file plays at 6.0 s)
THUMB_POSES = {}
if os.path.exists(GRIP):
    tp = json.load(open(GRIP)).get("thumb", {})
    THUMB_POSES = {k: {n: unreal.Quat(*q) for n, q in v.items()} for k, v in tp.items()}
# timing like a real one-handed tap: ~0.4 s reach, a beat above the target, a quick ~0.1 s stroke, ~0.1 s on the
# glass, a fast lift, then a slower return. The phone gives a little under the thumb (TILT, about its long axis).
TAP = [(4.95, "rest"), (5.10, "arc"), (5.28, "hover"), (5.42, "hover"), (5.53, "press"), (5.62, "press"), (5.74, "hover"), (5.92, "arc"), (6.15, "rest")]
TILT = [(5.48, 0.0), (5.57, 1.6), (5.72, -0.3), (5.92, 0.0)]          # degrees, + pushes the left edge away
TILT_AXIS = None
if os.path.exists(GRIP):
    ax_ = json.load(open(GRIP)).get("tap_tilt_axis")
    if ax_: TILT_AXIS = unreal.Vector(*ax_)
def tilt_at(t):
    if t <= TILT[0][0] or t >= TILT[-1][0]: return 0.0
    for (t0, a), (t1, b) in zip(TILT, TILT[1:]):
        if t0 <= t <= t1:
            x = (t - t0) / (t1 - t0); return a + (b - a) * x * x * (3 - 2 * x)
    return 0.0
def thumb_at(t):
    if not THUMB_POSES: return None
    if t <= TAP[0][0] or t >= TAP[-1][0]: return THUMB_POSES["rest"]
    for (t0, a), (t1, b) in zip(TAP, TAP[1:]):
        if t0 <= t <= t1:
            x = (t - t0) / (t1 - t0)
            # down-stroke speeds up into the glass, everything else eases in and out
            # one continuous swing through "arc": speeds up into it, slows down out of it
            if (a, b) in (("hover", "press"), ("rest", "arc"), ("hover", "arc")): w = x * x
            elif (a, b) in (("press", "hover"), ("arc", "hover"), ("arc", "rest")): w = 1 - (1 - x) * (1 - x)
            else: w = x * x * (3 - 2 * x)
            return {n: slerp(THUMB_POSES[a][n], THUMB_POSES[b][n], w) for n in THUMB_POSES[a]}
    return THUMB_POSES["rest"]

def qaxis(axis, deg):
    h = math.radians(deg) * 0.5; s = math.sin(h)
    return unreal.Quat(axis.x * s, axis.y * s, axis.z * s, math.cos(h))

# upper body comes from the teammate's pose (spine bent toward the phone), with the idle's breathing on top
BODY = ["spine", "spine1", "spine2", "neck", "head"]
ref_body = {n: pose(ref, n, REF_UP).rotation for n in BODY}
ref_body_down = {n: pose(ref, n, REF_DOWN).rotation for n in BODY}
def qmean(qs):
    x = y = z = w = 0.0
    q0 = qs[0]
    for q in qs:
        s = 1.0 if (q.x * q0.x + q.y * q0.y + q.z * q0.z + q.w * q0.w) >= 0 else -1.0
        x += s * q.x; y += s * q.y; z += s * q.z; w += s * q.w
    l = math.sqrt(x * x + y * y + z * z + w * w)
    return unreal.Quat(x / l, y / l, z / l, w / l)
idle_mean = {n: qmean([pose(idle, n, i).rotation for i in range(IDLE_KEYS)]) for n in BODY}
LOWER_END = LOWER_START + LOWER[1]

# ---- component-space helpers for the reaction (axes from the skeleton, not guessed)
PARENT = {"spine": "hips", "spine1": "spine", "spine2": "spine1", "neck": "spine2", "head": "neck",
          "leftshoulder": "spine2", "rightshoulder": "spine2", "rightarm": "rightshoulder",
          "leftupleg": "hips", "leftleg": "leftupleg", "leftfoot": "leftleg", "lefttoebase": "leftfoot"}
def comp_rot(rot, n):
    q = rot["hips"]
    chain = []
    while n != "hips": chain.append(n); n = PARENT[n]
    for b in reversed(chain): q = M.multiply_quat_quat(q, rot[b])
    return q
def comp_pos(tr, n):
    chain = []
    m = n
    while m != "hips": chain.append(m); m = PARENT[m]
    q = tr["hips"].rotation; p = tr["hips"].translation
    for b in reversed(chain):
        p = p + q.rotate_vector(tr[b].translation); q = M.multiply_quat_quat(q, tr[b].rotation)
    return p
_tr0 = {n: pose(idle, n, 0) for n in PARENT.keys() | {"hips"}}
def _nrm(v): return v * (1.0 / max(1e-6, v.length()))
UP_AXIS = unreal.Vector(0, 0, 1)
_toe = comp_pos(_tr0, "lefttoebase") - comp_pos(_tr0, "leftfoot")
FWD_AXIS = _nrm(unreal.Vector(_toe.x, _toe.y, 0))
NOD_AXIS = _nrm(UP_AXIS.cross(FWD_AXIS))                # + tips the bone forward (chin down)
_vr = comp_pos(_tr0, "rightarm") - comp_pos(_tr0, "rightshoulder")
RSH_AXIS = _nrm(_vr.cross(UP_AXIS))                     # + lifts the right shoulder
print("axes fwd", FWD_AXIS, "nod", NOD_AXIS, "rsh", RSH_AXIS)
def keys_at(k, t):
    if t <= k[0][0]: return float(k[0][1])
    if t >= k[-1][0]: return float(k[-1][1])
    for (t0, a), (t1, b) in zip(k, k[1:]):
        if t0 <= t <= t1:
            x = (t - t0) / (t1 - t0); return a + (b - a) * x * x * (3 - 2 * x)
    return 0.0

out = {n: ([], [], []) for n in names}
for f in range(NFR):
    t = f / FPS
    # base idle frame (looping); hold section loops with the same period, so it is seamless
    it = (t - OFFSET) % IDLE_LEN
    fi = min(IDLE_KEYS - 1, int(round(it * FPS)))
    base = {n: pose(idle, n, fi) for n in names}

    w_up = smooth(*RAISE, t) * (1.0 - smooth(LOWER_START + LOWER[0], LOWER_END, t))
    w_pose = 1.0 - smooth(LOWER_END + 0.15, LOWER_END + 1.6, t)          # whole cutscene pose -> plain idle at the end
    head_w = smooth(RAISE[0] + 0.15, RAISE[1] + 0.3, t) * (1.0 - smooth(LOWER_START - 0.15, LOWER_START + 0.85, t))
    react = smooth(*REACT, t) * (1.0 - smooth(*REACT_BACK, t))

    rot = {n: base[n].rotation for n in names}
    # left arm + fingers: phone at the side -> up at the face -> down -> idle
    th = thumb_at(t)
    for n in ARM:
        side = slerp(base[n].rotation, ref_down[n], w_pose)
        rot[n] = slerp(side, th[n] if th and n in th else ref_up[n], w_up)
    if TILT_AXIS is not None and tilt_at(t) != 0.0:
        rot["lefthand"] = M.multiply_quat_quat(rot["lefthand"], qaxis(TILT_AXIS, tilt_at(t) * w_up))
    # spine / neck / head: teammate pose + idle breathing (delta from the idle's average pose)
    for n in BODY:
        d = M.multiply_quat_quat(idle_mean[n].inversed(), base[n].rotation)
        look = slerp(ref_body_down[n], ref_body[n], head_w * (1.0 - 0.7 * react) if n in ("neck", "head") else w_up)
        posed = M.multiply_quat_quat(look, d)
        rot[n] = slerp(base[n].rotation, posed, w_pose)
    # reading: tiny side-to-side scan while the message is on screen
    scan = smooth(4.4, 5.0, t) * (1.0 - smooth(9.4, 10.0, t))
    if scan > 0:
        rot["head"] = M.multiply_quat_quat(rot["head"], qaxis(unreal.Vector(0, 0, 1), 1.6 * scan * math.sin(t * 2.6)))
    # reaction "이브… 이브가… 살아 있었어?!" (face: morph targets driven by ABBOpeningCutscene):
    # startle on the cut (head and chest snap back, right shoulder up, sharp breath) -> frozen -> looks back down,
    # closer -> a small disbelieving shake on "살아 있었어?!" -> heavy breathing, settles before the hold loop.
    ACT = {
        "spine2": [(10.95, 0), (11.15, -2.5), (11.9, -1.5), (12.6, 0), (13.0, 1.5), (14.15, 0)],
        "neck":   [(10.95, 0), (11.12, -2.5), (11.8, -2), (12.4, -0.5), (12.9, 1), (13.6, 0.5), (14.15, 0)],
        "head":   [(10.95, 0), (11.12, -5), (11.7, -4), (12.3, -2), (12.9, 1.5), (13.5, 1), (14.15, 0)],
    }
    nod = {n: keys_at(k, t) for n, k in ACT.items()}
    nod["spine2"] += -0.8 * math.sin(2 * math.pi * (t - 11.2) / 0.9) * smooth(11.2, 11.6, t) * (1 - smooth(13.4, 14.0, t))
    shake = 2.5 * math.sin(2 * math.pi * 3.0 * (t - 13.05)) * smooth(13.05, 13.15, t) * (1 - smooth(13.3, 13.75, t))
    sh_up = keys_at([(10.95, 0), (11.12, 4), (11.8, 2.5), (12.5, 0.8), (14.15, 0)], t)
    if any(abs(v) > 1e-3 for v in nod.values()) or abs(shake) > 1e-3 or abs(sh_up) > 1e-3:
        for n, ang, axis in (("spine2", nod["spine2"], NOD_AXIS), ("rightshoulder", sh_up, RSH_AXIS),
                             ("neck", nod["neck"], NOD_AXIS), ("head", nod["head"], NOD_AXIS), ("head", shake, UP_AXIS)):
            if abs(ang) < 1e-4: continue
            qp = comp_rot(rot, PARENT[n])
            rot[n] = M.multiply_quat_quat(M.multiply_quat_quat(qp.inversed(), M.multiply_quat_quat(qaxis(axis, ang), qp)), rot[n])
    for n in names:
        P, R, S = out[n]
        P.append(base[n].translation); R.append(rot[n]); S.append(base[n].scale3d)
seq = unreal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC_IDLE, DST)
ctrl = seq.controller
ctrl.open_bracket("Rion opening", False)
ctrl.set_number_of_frames(unreal.FrameNumber(NFR - 1), False)
bad = 0
for n in names:
    P, R, S = out[n]
    if not ctrl.set_bone_track_keys(n, P, R, S, False):
        bad += 1; print("FAILED", n)
ctrl.close_bracket(False)
eal.save_asset(DST)
print("saved", DST, "len", seq.get_play_length(), "failed", bad)
print("TIMES hold_start=%.3f lower_start=%.3f total=%.3f idle_len=%.4f" % (HOLD_START, LOWER_START, TOTAL, IDLE_LEN))
# [AI] 끝
