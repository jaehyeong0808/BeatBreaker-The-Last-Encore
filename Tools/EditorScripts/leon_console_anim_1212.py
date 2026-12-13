# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math, sys, importlib
# (2026-12-12 feedback 6, user: "리온이 조작하는 동작이 있으면 좋겠어")
# Leon working the stage console in the accident flashback, built on MM_Idle_Mixamo with two-bone IK:
#   BB_Leon_ConsoleWork  2.4 s seamless loop: leaning over the panel, right hand tapping four buttons in a fast run
#                        (8 taps, a lift between them), left hand pushing a fader up and back with a flick; head on
#                        the right hand
#   BB_Leon_ConsoleSlam  1.5 s: the right hand comes up and slams the big button at 0.5 s (the moment the exit
#                        unlocks), holds, then flows into ConsoleWork's first frame (cue Work 1.5 s later)
# Hand targets come from the real console top (CS04_FB_ConsoleTop) seen from Leon's mark (CS04_FB_M_LeonPanel).
# Re-runnable.
sys.path.append("C:/UE/BeatBreaker_1210_test/Asset_Test/Tools/ZoneA")
import fb_anim_common_1212 as C
importlib.reload(C)
from fb_anim_common_1212 import V, add, sub, mul, dot, cross, qmul, norm, ortho, aa, between, ease, two_bone, aim_chain

OUT = "/Game/BeatBreaker/Characters/Anims/Story/"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
mark = A["CS04_FB_M_LeonPanel"].get_actor_transform()
top = A["CS04_FB_ConsoleTop"]
def to_mesh(w): return unreal.MathLibrary.inverse_transform_location(mark, w)
c = to_mesh(top.get_actor_location())
SURF = c.z + 1.5
print("console top in Leon space", c, "surface z %.1f" % SURF)

SHIFT = 10.0          # the whole body this much closer to the panel (feet included)
LEAN = 24.0           # forward bend of the spine (deg)
SPINE = ["Spine", "Spine1", "Spine2"]
SHARE = [0.4, 0.35, 0.25]
FN = ("Index", "Middle", "Ring", "Pinky")


def build(dst, seconds, pose_fn, label):
    clip = C.Clip(C.IDLE, OUT + dst, seconds)
    L = lambda b, f: clip.local(b, f)
    sx = RX
    frames = []
    names = set(["Hips"] + SPINE + ["Neck", "Head"])
    for s in ("Left", "Right"):
        names |= {s + "Shoulder", s + "Arm", s + "ForeArm", s + "Hand"} | {s + "Hand" + fn + str(i) for fn in FN for i in (1, 2, 3)}
    names = {n for n in names if n in clip.bones}
    for f in range(clip.n):
        t = f / C.FPS
        P = pose_fn(t)
        fr = {}
        hip = L("Hips", f)
        hp = add(hip.translation, V(0, SHIFT, 0))
        hq = hip.rotation
        fr["Hips"] = (hp, hq)
        pq, pp = hq, hp
        lean = LEAN + P.get("lean", 0.0)
        for b, k in zip(SPINE, SHARE):
            lb = L(b, f)
            pos = add(pp, pq.rotate_vector(lb.translation))
            comp = qmul(aa(V(1, 0, 0), -lean * k), qmul(pq, lb.rotation))
            fr[b] = (lb.translation, qmul(pq.inversed(), comp))
            pq, pp = comp, pos
        chest_q, chest_p = pq, pp
        # neck / head: look down at the active hand
        nq, np_ = chest_q, chest_p
        for b, down, yaw in (("Neck", 6.0, 0.4), ("Head", 12.0 + P.get("look_down", 0.0), 0.6)):
            if b not in names:
                continue
            lb = L(b, f)
            pos = add(np_, nq.rotate_vector(lb.translation))
            comp = qmul(aa(V(0, 0, 1), -sx * P.get("look_side", 8.0) * yaw), qmul(aa(V(1, 0, 0), -down), qmul(nq, lb.rotation)))
            fr[b] = (lb.translation, qmul(nq.inversed(), comp))
            nq, np_ = comp, pos
        for side in ("Left", "Right"):
            sh, a, fa, hd = side + "Shoulder", side + "Arm", side + "ForeArm", side + "Hand"
            lsh, la_, lfa, lhd = L(sh, f), L(a, f), L(fa, f), L(hd, f)
            shq = qmul(chest_q, lsh.rotation); shp = add(chest_p, chest_q.rotate_vector(lsh.translation))
            A0 = add(shp, shq.rotate_vector(la_.translation))
            out = 1.0 if A0.x > chest_p.x else -1.0            # this arm's outward direction (mesh X)
            la, lb_ = lfa.translation.length(), lhd.translation.length()
            # hand frame (hand bone space): F wrist->middle knuckle, T toward the index side, N palm side
            m1 = L(hd + "Middle1", f).translation; i1 = L(hd + "Index1", f).translation
            F = norm(m1); T = ortho(sub(i1, m1), F)
            N = norm(cross(F, T)) if side == "Right" else mul(norm(cross(F, T)), -1.0)
            tgt, fdir, palm, curl = P[side]
            fdir = norm(fdir); palm = ortho(palm, fdir)
            q1 = between(F, fdir)
            q2 = between(ortho(q1.rotate_vector(N), fdir), palm)
            Rh = qmul(q2, q1)
            H = sub(tgt, Rh.rotate_vector(m1))                  # knuckles on the target
            pole = V(out * 1.0, -0.4, -0.9)
            E, Hs, reach = two_bone(A0, la, lb_, H, pole)
            qa, qb = aim_chain(shq, la_, lfa, lhd, A0, E, Hs)
            fr[sh] = (lsh.translation, lsh.rotation)
            fr[a] = (la_.translation, qmul(shq.inversed(), qa))
            fr[fa] = (lfa.translation, qmul(qa.inversed(), qb))
            fr[hd] = (lhd.translation, qmul(qb.inversed(), Rh))
            bend = norm(cross(F, N))
            for fn in FN:
                pg = unreal.Quat(0, 0, 0, 1)
                for j in (1, 2, 3):
                    b = hd + fn + str(j)
                    if b not in names:
                        continue
                    r0 = L(b, f).rotation
                    ax = pg.inversed().rotate_vector(bend)
                    fr[b] = (L(b, f).translation, qmul(aa(ax, curl[fn][j - 1]), r0))
                    pg = qmul(pg, r0)
            if f == 0 or reach > 1.0:
                if f == 0 or f % 10 == 0:
                    print(label, "f", f, side, "reach %.2f" % reach)
        frames.append(fr)
    clip.write(frames, names, label)


# ---- targets in Leon's mesh space (+Y toward the panel, +Z up); side sign: right arm on +X or -X
probe = C.Clip(C.IDLE, OUT + "BB_Leon_ConsoleWork", 0.1)
RX = 1.0 if probe.local("RightShoulder", 0).translation.x > 0 else -1.0
print("right side mesh X sign", RX)
Y0 = c.y - 22.0 + 6.0            # near edge of the 44 cm deep top, a hand width in
BTN = [(RX * 12, Y0 + 2), (RX * 24, Y0 + 9), (RX * 33, Y0 + 1), (RX * 21, Y0 + 16)]
UP = 4.0                          # knuckles above the surface when the finger presses
PRESS = {"Index": (8, 10, 6), "Middle": (35, 55, 35), "Ring": (45, 65, 40), "Pinky": (50, 70, 45)}
FLAT = {"Index": (18, 22, 12), "Middle": (20, 25, 14), "Ring": (22, 26, 15), "Pinky": (24, 28, 16)}
FIST = {"Index": (70, 90, 60), "Middle": (75, 95, 60), "Ring": (78, 95, 60), "Pinky": (80, 95, 60)}


def right_tap(t):
    """8 taps in 2.4 s cycling the 4 buttons twice; lift arc between them"""
    k = int(t / 0.3) % 8
    u = (t - int(t / 0.3) * 0.3) / 0.3
    a, b = BTN[k % 4], BTN[(k + 1) % 4]
    e = ease(min(1.0, u / 0.75))
    x = a[0] + (b[0] - a[0]) * e; y = a[1] + (b[1] - a[1]) * e
    lift = 7.0 * math.sin(math.pi * min(1.0, u / 0.85)) ** 0.8
    return V(x, y, SURF + UP + lift)


def left_fader(t):
    u = (t % 2.4) / 2.4
    y = Y0 + 3 + 15.0 * (0.5 - 0.5 * math.cos(2 * math.pi * u))
    flick = 3.0 * max(0.0, math.sin(2 * math.pi * (u * 4.0))) ** 6
    return V(-RX * 24, y, SURF + 4.5 + flick)


FWD_R = V(-RX * 0.25, 1.0, -0.45)     # fingers forward, a little in, down
FWD_L = V(RX * 0.2, 1.0, -0.35)
DOWN = V(0, 0, -1)


def work(t):
    return {"Right": (right_tap(t), FWD_R, DOWN, PRESS),
            "Left": (left_fader(t), FWD_L, DOWN, FLAT),
            "lean": 1.5 * math.sin(2 * math.pi * t / 1.2), "look_side": 9.0, "look_down": 2.0 * math.sin(2 * math.pi * t / 0.6)}


BIG = V(RX * 20, Y0 + 8, SURF + 3.0)


def slam(t):
    p0 = right_tap(0.0)
    if t < 0.3:                                    # wind up
        e = ease(t / 0.3)
        r = add(mul(p0, 1 - e), mul(add(BIG, V(0, -8, 30)), e)); curl = FIST; lean = 4 * e
    elif t < 0.5:                                  # slam (accelerating)
        u = (t - 0.3) / 0.2
        e = u * u
        r = add(mul(add(BIG, V(0, -8, 30)), 1 - e), mul(BIG, e)); curl = FIST; lean = 4 + 3 * e
    elif t < 0.85:                                 # hold, a small bounce
        u = (t - 0.5) / 0.35
        r = add(BIG, V(0, 0, 2.0 * math.sin(math.pi * u) * (1 - u))); curl = FIST; lean = 7 - 2 * u
    else:                                          # back into the work loop's first frame
        e = ease((t - 0.85) / 0.65)
        r = add(mul(BIG, 1 - e), mul(p0, e)); curl = FIST if e < 0.4 else PRESS; lean = 5 * (1 - e)
    lf = left_fader(0.0)
    return {"Right": (r, FWD_R, DOWN, curl), "Left": (lf, FWD_L, DOWN, FLAT), "lean": lean,
            "look_side": 9.0, "look_down": 4.0 if t < 0.85 else 4.0 * (1 - ease((t - 0.85) / 0.65))}


build("BB_Leon_ConsoleWork", 2.4, work, "Leon console work")
build("BB_Leon_ConsoleSlam", 1.5, slam, "Leon console slam")
# [AI] 끝
