# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-12 v3, user: flashback / live link motions "cut", should be smooth and fit the situation)
# Seamless loops built from existing clips, so a looping cue never jumps at its wrap point:
#   BB_Leon_ConsoleLoop   flashback: Leon working the stage console - the press part of BB_Kane_PressButton played
#                         forward and back with an eased time curve (hand reaches, presses, lifts, presses again)
#   BB_Eve_BroadcastLoop  flashback: Eve on the emergency broadcast - the active middle of the "explain" talk clip,
#                         eased back and forth (hands keep talking, no wrap jump)
#   BB_Kane_HoldGear      flashback: Kane holding the collapsing gear up - the furthest-forward frame of the push clip,
#                         held with a slow strain (arms and back shake a little, breathing)
# Re-runnable.
AP = unreal.AnimPoseExtensions
opt = unreal.AnimPoseEvaluationOptions()
LOC = unreal.AnimPoseSpaces.LOCAL
W = unreal.AnimPoseSpaces.WORLD
eal = unreal.EditorAssetLibrary
FPS = 30.0
AN = "/Game/BeatBreaker/Characters/Anims/"
OUT = AN + "Story/"
PRESS = unreal.load_asset(AN + "Story/BB_Kane_PressButton")
EXPLAIN = unreal.load_asset(AN + "Story/CS03/MX_L_Talk_Explain")
PUSH = unreal.load_asset(AN + "Fight/Paired_PushShove_Att_Mixamo")
skel = PRESS.get_editor_property("skeleton")
ref = AP.get_reference_pose(skel)
bones = [str(b) for b in AP.get_bone_names(ref)]


def q(r):
    return (r.w, r.x, r.y, r.z)


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def axis_angle(ax, deg):
    h = math.radians(deg) * 0.5
    s = math.sin(h)
    return (math.cos(h), ax[0] * s, ax[1] * s, ax[2] * s)


def sample(anim, t):
    p = AP.get_anim_pose_at_time(anim, max(0.0, min(t, anim.get_play_length())), opt)
    out = {}
    for b in bones:
        tr = AP.get_bone_pose(p, b, LOC)
        v = tr.translation
        out[b] = [(v.x, v.y, v.z), q(tr.rotation)]
    return out


def write(name, src, frames):
    path = OUT + name
    a = unreal.load_asset(path)
    if a is None:
        a = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name, OUT[:-1], src)
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("build " + name), False)
    ctrl.set_frame_rate(unreal.FrameRate(30, 1), False)
    ctrl.set_number_of_frames(unreal.FrameNumber(len(frames) - 1), False)
    for b in bones:
        ctrl.set_bone_track_keys(b, [unreal.Vector(*f[b][0]) for f in frames], [unreal.Quat(f[b][1][1], f[b][1][2], f[b][1][3], f[b][1][0]) for f in frames],
                                 [unreal.Vector(1, 1, 1)] * len(frames), False)
    # the source clips' notifies (if any) make no sense in a loop
    try:
        unreal.AnimationLibrary.remove_all_animation_notify_tracks(a)
    except Exception:
        pass
    ctrl.close_bracket(False)
    a.set_editor_property("enable_root_motion", False)
    eal.save_asset(a.get_path_name())
    print(name, "frames", len(frames), "len %.2f" % a.get_play_length())
    return a


def pingpong(anim, t0, t1, period, cycles=1):
    """eased back-and-forth between t0 and t1: the loop's first and last frame match and the motion slows at both ends"""
    n = int(round(period * cycles * FPS))
    fr = []
    for i in range(n + 1):
        u = (i / FPS) / period
        k = 0.5 - 0.5 * math.cos(2 * math.pi * u)
        fr.append(sample(anim, t0 + (t1 - t0) * k))
    return fr


def hand_forward(anim, t):
    p = AP.get_anim_pose_at_time(anim, t, opt)
    l = AP.get_bone_pose(p, "LeftHand", W).translation
    r = AP.get_bone_pose(p, "RightHand", W).translation
    return (l.y + r.y) * 0.5, (l.z + r.z) * 0.5


# ---- Leon at the console: the press phase (finger on the button at ~0.6 s)
write("BB_Leon_ConsoleLoop", PRESS, pingpong(PRESS, 0.38, 0.66, 0.95, cycles=1))

# ---- Eve broadcasting: hands busy between 2.6 and 5.6 s of the explain clip
write("BB_Eve_BroadcastLoop", EXPLAIN, pingpong(EXPLAIN, 2.6, 5.6, 4.2, cycles=1))

# ---- Kane holding the gear: furthest forward + up frame of the push
L = PUSH.get_play_length()
best = max(((hand_forward(PUSH, L * i / 60.0)[0] + 0.3 * hand_forward(PUSH, L * i / 60.0)[1], L * i / 60.0) for i in range(61)))
t_hold = best[1]
print("push clip %.2f s, hold frame %.2f s" % (L, t_hold))
base = sample(PUSH, t_hold)
fr = []
period = 2.4
n = int(round(period * FPS))
for i in range(n + 1):
    u = i / FPS
    f = {b: [v[0], v[1]] for b, v in base.items()}
    strain = math.sin(2 * math.pi * u / period)                  # slow push / give
    shake = 0.35 * math.sin(2 * math.pi * u * 7.0 / period)      # small tremble (whole cycles inside the loop)
    for b, ax, deg in (("Spine1", (1, 0, 0), 1.6 * strain), ("Spine2", (1, 0, 0), 1.0 * strain + shake),
                       ("LeftArm", (0, 0, 1), 1.2 * shake), ("RightArm", (0, 0, 1), -1.2 * shake),
                       ("LeftForeArm", (0, 0, 1), 0.8 * strain), ("RightForeArm", (0, 0, 1), -0.8 * strain)):
        if b in f:
            f[b][1] = qmul(f[b][1], axis_angle(ax, deg))
    fr.append(f)
write("BB_Kane_HoldGear", PUSH, fr)
# [AI] 끝
