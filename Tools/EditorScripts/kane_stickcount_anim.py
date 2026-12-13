# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-13, handover 61) Kane's count-in with his drumsticks (user: "he claps his palms; a drummer clicks the sticks").
# MX_K_SitHighClap brought the palms together over his head. New clip BB_Kane_StickCount, built from the drum-throne pose
# (BB_Kane_DrumSit frame 0, sticks in hand): both hands come up in front of his forehead and the two sticks meet in an X
# four times, tips crossing ~30 cm in front of / above his head; between the hits the wrists open the sticks into a V.
# Arms by two-bone IK (elbows out and a little down), each hand turned so its stick points at the crossing point.
# Hits at 0.6 / 1.0 / 1.4 / 1.8 s (Fight_Eve CountAnimFirstHit 0.6, CountAnimHitPeriod 0.4: BBBeatFight rescales to the beat).
# Re-runnable (changes the clip in place).
AP = unreal.AnimPoseExtensions
W = unreal.AnimPoseSpaces.WORLD
LOC = unreal.AnimPoseSpaces.LOCAL
opt = unreal.AnimPoseEvaluationOptions()
eal = unreal.EditorAssetLibrary
SRC = "/Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit"
OUTDIR = "/Game/BeatBreaker/Characters/Anims/Story/CS10"
DST = OUTDIR + "/BB_Kane_StickCount"
FPS = 30
LENGTH = 2.7
HITS = [0.6, 1.0, 1.4, 1.8]
# stick attachment (KaneStick_R / _L relative rotation to the hand bone; the stick's +X runs from the grip to the tip)
STICK_ROT = {"Right": unreal.Rotator(roll=31.834979, pitch=-37.746438, yaw=-48.101323),
             "Left": unreal.Rotator(roll=-177.957669, pitch=-0.969958, yaw=-34.644742)}
# component space of the clip: Kane faces +Y, his right is -X, up +Z (head at z 120 on the throne)
RIGHT = (-1.0, 0.0, 0.0)
FWD = (0.0, 1.0, 0.0)
UP = (0.0, 0.0, 1.0)
CROSS = (0.0, 34.0, 150.0)     # where the sticks meet (in front of his forehead, his face stays visible below)
GRIP = 20.0                    # grip -> contact point along the stick (cm)


def V3(v):
    return (v.x, v.y, v.z)


def add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def ln(a):
    return math.sqrt(dot(a, a))


def nrm(a):
    l = ln(a)
    return (a[0] / l, a[1] / l, a[2] / l)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def qt(q):
    return (q.w, q.x, q.y, q.z)


def uq(q):
    return unreal.Quat(q[1], q[2], q[3], q[0])


def from_to(v1, v2):
    a, b = nrm(v1), nrm(v2)
    ax = cross(a, b)
    s = ln(ax)
    if s < 1e-7:
        return (1.0, 0.0, 0.0, 0.0)
    ang = math.atan2(s, dot(a, b))
    ax = (ax[0] / s, ax[1] / s, ax[2] / s)
    h = math.sin(ang * 0.5)
    return (math.cos(ang * 0.5), ax[0] * h, ax[1] * h, ax[2] * h)


def set_world_rot(p, b, q):
    t = AP.get_bone_pose(p, b, W)
    n = unreal.Transform()
    n.set_editor_property("translation", t.translation)
    n.set_editor_property("rotation", uq(q))
    n.set_editor_property("scale3d", t.scale3d)
    r = AP.set_bone_pose(p, n, b, W)
    return r if r is not None else p


def pos(p, b):
    return V3(AP.get_bone_pose(p, b, W).translation)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def raise_amount(t):
    if t < 1.95:
        return smooth((t - 0.05) / 0.4)
    return 1.0 - smooth((t - 1.95) / 0.65)


def hit_amount(t):
    s = 0.0
    for h in HITS:
        x = t - h
        if -0.16 <= x < 0:
            s = max(s, (1 + x / 0.16) ** 2)       # accelerating into the click
        elif x >= 0:
            s = max(s, math.exp(-x / 0.055))      # quick rebound
    return s


def stick_dir(p, side):
    hq = AP.get_bone_pose(p, side + "Hand", W).rotation
    return V3(hq.rotate_vector(STICK_ROT[side].quaternion().rotate_vector(unreal.Vector(1, 0, 0))))


def ik_arm(p, side, target, pole, want_dir):
    S, E, Wr = pos(p, side + "Arm"), pos(p, side + "ForeArm"), pos(p, side + "Hand")
    a, b = ln(sub(E, S)), ln(sub(Wr, E))
    d = max(abs(a - b) + 1.0, min(ln(sub(target, S)), a + b - 0.5))
    u = nrm(sub(target, S))
    x = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(0.0, a * a - x * x))
    pp = nrm(sub(pole, (u[0] * dot(pole, u), u[1] * dot(pole, u), u[2] * dot(pole, u))))
    En = add(add(S, u, x), pp, h)
    Tn = add(S, u, d)
    qa = qt(AP.get_bone_pose(p, side + "Arm", W).rotation)
    p = set_world_rot(p, side + "Arm", qmul(from_to(sub(E, S), sub(En, S)), qa))
    E2, W2 = pos(p, side + "ForeArm"), pos(p, side + "Hand")
    qf = qt(AP.get_bone_pose(p, side + "ForeArm", W).rotation)
    p = set_world_rot(p, side + "ForeArm", qmul(from_to(sub(W2, E2), sub(Tn, E2)), qf))
    qh = qt(AP.get_bone_pose(p, side + "Hand", W).rotation)
    p = set_world_rot(p, side + "Hand", qmul(from_to(stick_dir(p, side), want_dir), qh))
    return p


src = unreal.load_asset(SRC)
base = AP.get_anim_pose_at_time(src, 0.0, opt)
rest = {s: (pos(base, s + "Hand"), stick_dir(base, s)) for s in ("Right", "Left")}
# the count pose: the sticks meet at CROSS (a hair apart front / back so they touch, not pass through)
inward = {"Right": (1.0, 0.0, 0.0), "Left": (-1.0, 0.0, 0.0)}
HIT, OPEN = {}, {}
for s, side_f in (("Right", 0.9), ("Left", -0.9)):
    d_hit = nrm(add(add((inward[s][0] * 0.72, 0, 0), FWD, 0.35), UP, 0.6))
    c = add(CROSS, FWD, side_f)
    HIT[s] = (sub(c, (d_hit[0] * GRIP, d_hit[1] * GRIP, d_hit[2] * GRIP)), d_hit)
    d_open = nrm(add(add((inward[s][0] * 0.52, 0, 0), FWD, 0.35), UP, 0.78))
    OPEN[s] = (add(add(HIT[s][0], (-inward[s][0], 0, 0), 2.0), UP, -1.5), d_open)
POLE = {"Right": nrm((-1.0, 0.0, -0.5)), "Left": nrm((1.0, 0.0, -0.5))}

skel = src.get_editor_property("skeleton")
bones = [str(b) for b in AP.get_bone_names(AP.get_reference_pose(skel))]
n = int(round(LENGTH * FPS)) + 1
keys = {b: ([], [], []) for b in bones}
worst = 0.0
for i in range(n):
    t = i / FPS
    r, s = raise_amount(t), hit_amount(t)
    p = base
    for side in ("Right", "Left"):
        tgt = lerp(OPEN[side][0], HIT[side][0], s)
        dr = nrm(lerp(OPEN[side][1], HIT[side][1], s))
        tgt = lerp(rest[side][0], tgt, r)
        dr = nrm(lerp(rest[side][1], dr, r))
        p = ik_arm(p, side, tgt, POLE[side], dr)
        worst = max(worst, ln(sub(pos(p, side + "Hand"), tgt)))
    # the throne pose looks down at the drums: lift the head to the sticks / the stage while counting
    for b, deg in (("Neck", 8.0), ("Head", 14.0)):
        th = math.radians(deg * r)
        q = from_to(FWD, nrm(add(FWD, UP, math.tan(th))))
        p = set_world_rot(p, b, qmul(q, qt(AP.get_bone_pose(p, b, W).rotation)))
    for b in bones:
        lt = AP.get_bone_pose(p, b, LOC)
        keys[b][0].append(lt.translation)
        keys[b][1].append(lt.rotation)
        keys[b][2].append(unreal.Vector(1, 1, 1))
    if abs(t - HITS[0]) < 1e-6:
        tips = {sd: add(pos(p, sd + "Hand"), stick_dir(p, sd), GRIP) for sd in ("Right", "Left")}
        print("first hit: contact points R (%.1f,%.1f,%.1f) L (%.1f,%.1f,%.1f) gap %.1f cm" % (tips["Right"] + tips["Left"] + (ln(sub(tips["Right"], tips["Left"])),)))

if not eal.does_directory_exist(OUTDIR):
    eal.make_directory(OUTDIR)
a = unreal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC, DST)
unreal.AnimationLibrary.remove_all_animation_notify_tracks(a)     # the drum loop's hit sounds must not play during the count
unreal.AnimationLibrary.remove_all_curve_data(a)
ctrl = a.get_editor_property("controller")
ctrl.open_bracket(unreal.Text("stick count"), False)
ctrl.set_frame_rate(unreal.FrameRate(FPS, 1), False)
ctrl.set_number_of_frames(unreal.FrameNumber(n - 1), False)
for b in bones:
    ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], False)
ctrl.close_bracket(False)
eal.save_loaded_asset(a, False)
print("BB_Kane_StickCount", a.get_play_length(), "s, keys", unreal.AnimationLibrary.get_num_keys(a), "IK miss max %.2f cm" % worst)

# Fight_Eve uses it for the count (Kane on the throne)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
fe = [x for x in eas.get_all_level_actors() if x.get_actor_label() == "Fight_Eve"]
if fe:
    fe[0].set_editor_property("count_anim", a)
    fe[0].set_editor_property("count_anim_first_hit", HITS[0])
    fe[0].set_editor_property("count_anim_hit_period", HITS[1] - HITS[0])
    les.save_current_level()
    print("Fight_Eve count anim ->", a.get_name())
# [AI] 끝
