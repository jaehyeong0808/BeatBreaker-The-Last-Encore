# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math, sys, importlib
# (2026-12-12 feedback 6, user: "케인이 몸으로 받칠때 좀더 무겁게 힘줘서 받치고 있단걸 보여주도록")
# Rebuilds BB_Kane_HoldGear (same name: the scene cues keep working) as a heavy brace, on MM_Idle_Mixamo with IK:
#   staggered stance (left foot forward, right foot far back and turned out), knees bent, hips low and back,
#   the whole back leaning into the load, shoulders hunched, head down and turned away with effort;
#   both palms flat on the underside of the leaning tower truss, elbows bent and out.
#   2.6 s loop locked to FX_Tower's push/give keys (pitch TILT at 0 s, TILT-1.6 at 1.3 s, IN_OUT): at 0 s the tower
#   leans hardest and Kane is driven down (deep crouch, arms bent), at 1.3 s he has heaved it back a little.
#   On top: a fast tremble in arms / back / head.
# The hands follow the truss face exactly (same numbers as collapse_flashback_1212: TILT, CONTACT_FWD, CONTACT_H).
sys.path.append("C:/UE/BeatBreaker_1210_test/Asset_Test/Tools/ZoneA")
import fb_anim_common_1212 as C
importlib.reload(C)
from fb_anim_common_1212 import V, add, sub, mul, dot, cross, qmul, norm, ortho, aa, between, ease, two_bone, aim_chain

DST = "/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_HoldGear"
PERIOD = 2.6
TILT, GIVE = 22.0, 1.6
CONTACT_FWD, CONTACT_H, HALF = 48.0, 140.0, 15.0    # palm contact at TILT: forward of Kane's mark, above the floor
HAND_SPREAD = 15.0
SPINE = ["Spine", "Spine1", "Spine2"]
SHARE = [0.45, 0.33, 0.22]
FN = ("Index", "Middle", "Ring", "Pinky")


def tower_pitch(t):
    t = t % PERIOD
    h = PERIOD * 0.5
    return TILT - GIVE * (ease(t / h) if t < h else 1.0 - ease((t - h) / h))


def face_fwd(pitch, h):
    """forward distance (from Kane) of the truss underside at height h, given the tower base position fixed at TILT"""
    T = math.radians(TILT)
    s0 = (CONTACT_H + HALF * math.sin(T)) / math.cos(T)
    BXr = CONTACT_FWD + 2.0 + s0 * math.sin(T) + HALF * math.cos(T)       # tower base forward of Kane
    p = math.radians(pitch)
    s = (h + HALF * math.sin(p)) / math.cos(p)
    return BXr - s * math.sin(p) - HALF * math.cos(p) - 2.0


clip = C.Clip(C.IDLE, DST, PERIOD)
L = lambda b, f: clip.local(b, f)
RX = 1.0 if L("RightShoulder", 0).translation.x > 0 else -1.0
names = set(["Hips"] + SPINE + ["Neck", "Head"])
for s in ("Left", "Right"):
    names |= {s + "Shoulder", s + "Arm", s + "ForeArm", s + "Hand", s + "UpLeg", s + "Leg", s + "Foot"}
    names |= {s + "Hand" + fn + str(i) for fn in FN for i in (1, 2, 3)}
names = {n for n in names if n in clip.bones}
TW = 23            # tremble cycles per loop (~8.8 Hz)
frames = []
for f in range(clip.n):
    t = f / C.FPS
    pitch = tower_pitch(t)
    load = (pitch - (TILT - GIVE)) / GIVE          # 1 = tower leaning hardest, 0 = heaved back
    tr = math.sin(2 * math.pi * TW * t / PERIOD)
    tr2 = math.sin(2 * math.pi * (TW + 4) * t / PERIOD + 1.3)
    fr = {}
    hip = L("Hips", 0)                               # one idle frame: the breathing is replaced by effort
    crouch = 9.0 + 6.0 * load
    hp = add(hip.translation, V(0, -9.0 - 3.0 * load, -crouch))
    hq = qmul(aa(V(1, 0, 0), -(10.0 + 3.0 * load)), hip.rotation)
    fr["Hips"] = (hp, hq)
    # ---- legs: feet planted in a staggered stance
    for side in ("Left", "Right"):
        u, l, ft = side + "UpLeg", side + "Leg", side + "Foot"
        lu, ll, lf = L(u, 0), L(l, 0), L(ft, 0)
        hip0 = L("Hips", 0)
        # idle foot position / rotation (component), to keep the sole flat
        uq0 = qmul(hip0.rotation, lu.rotation); up0 = add(hip0.translation, hip0.rotation.rotate_vector(lu.translation))
        lq0 = qmul(uq0, ll.rotation); lp0 = add(up0, uq0.rotate_vector(ll.translation))
        fq0 = qmul(lq0, lf.rotation); fp0 = add(lp0, lq0.rotate_vector(lf.translation))
        out = 1.0 if up0.x > hip0.translation.x else -1.0
        if side == "Left":
            foot = V(fp0.x + out * 8.0, fp0.y + 20.0, fp0.z); yaw = 0.0
        else:
            foot = V(fp0.x + out * 10.0, fp0.y - 36.0, fp0.z); yaw = 22.0
        A0 = add(hp, hq.rotate_vector(lu.translation))
        la, lb_ = ll.translation.length(), lf.translation.length()
        E, Hs, reach = two_bone(A0, la, lb_, foot, V(out * 0.35, 1.0, 0.0))
        qa, qb = aim_chain(hq, lu, ll, lf, A0, E, Hs)
        fq = qmul(aa(V(0, 0, 1), -out * yaw), fq0)
        fr[u] = (lu.translation, qmul(hq.inversed(), qa))
        fr[l] = (ll.translation, qmul(qa.inversed(), qb))
        fr[ft] = (lf.translation, qmul(qb.inversed(), fq))
        if f == 0:
            print(side, "leg reach %.2f" % reach)
    # ---- back: leaning into the load
    pq, pp = hq, hp
    lean = 15.0 + 4.0 * load + 0.7 * tr2
    for b, k in zip(SPINE, SHARE):
        lb = L(b, 0)
        pos = add(pp, pq.rotate_vector(lb.translation))
        comp = qmul(aa(V(0, 0, 1), 1.0 * tr * k), qmul(aa(V(1, 0, 0), -lean * k), qmul(pq, lb.rotation)))
        fr[b] = (lb.translation, qmul(pq.inversed(), comp))
        pq, pp = comp, pos
    chest_q, chest_p = pq, pp
    # head: turned to his left and tipped up at the load above him (the face shows the strain), shaking
    nq, np_ = chest_q, chest_p
    for b, down, side_turn in (("Neck", 1.0, 6.0), ("Head", -7.0 + 4.0 * load, 16.0)):
        if b not in names:
            continue
        lb = L(b, 0)
        pos = add(np_, nq.rotate_vector(lb.translation))
        comp = qmul(aa(V(0, 0, 1), RX * side_turn + 1.2 * tr2), qmul(aa(V(1, 0, 0), -down + 0.8 * tr), qmul(nq, lb.rotation)))
        fr[b] = (lb.translation, qmul(nq.inversed(), comp))
        nq, np_ = comp, pos
    # ---- arms: palms flat on the truss underside, fingers up along it
    p = math.radians(pitch)
    ux = face_fwd(pitch, CONTACT_H)
    palm_dir = V(0, math.cos(p), math.sin(p))       # into the truss (forward and up)
    up_dir = V(0, -math.sin(p), math.cos(p))        # along the truss, upward
    for side in ("Left", "Right"):
        sh, a, fa, hd = side + "Shoulder", side + "Arm", side + "ForeArm", side + "Hand"
        lsh, la_, lfa, lhd = L(sh, 0), L(a, 0), L(fa, 0), L(hd, 0)
        out = RX if side == "Right" else -RX
        # shoulders hunched up and forward
        shq = qmul(aa(V(0, 1, 0), out * (8.0 + 3.0 * load)), qmul(chest_q, lsh.rotation))
        shp = add(chest_p, chest_q.rotate_vector(lsh.translation))
        A0 = add(shp, shq.rotate_vector(la_.translation))
        la, lb_ = lfa.translation.length(), lhd.translation.length()
        m1 = L(hd + "Middle1", 0).translation; i1 = L(hd + "Index1", 0).translation
        F = norm(m1); T = ortho(sub(i1, m1), F)
        N = norm(cross(F, T)) if side == "Right" else mul(norm(cross(F, T)), -1.0)
        fdir = norm(add(up_dir, V(out * 0.35, 0, 0)))  # fingers up, splayed outward a little
        q1 = between(F, fdir)
        q2 = between(ortho(q1.rotate_vector(N), fdir), ortho(palm_dir, fdir))
        Rh = qmul(q2, q1)
        palm_c = mul(m1, 0.55)
        # contact point on the truss face (palm), shaking with the load
        cpt = V(out * HAND_SPREAD, ux - 1.0 + 0.4 * tr, CONTACT_H + 0.5 * tr2)
        cpt = add(cpt, mul(palm_dir, -2.0))          # palm surface on the face, not inside it
        H = sub(cpt, Rh.rotate_vector(palm_c))
        E, Hs, reach = two_bone(A0, la, lb_, H, V(out * 1.0, -0.2, -0.6))
        qa, qb = aim_chain(shq, la_, lfa, lhd, A0, E, Hs)
        fr[sh] = (lsh.translation, qmul(chest_q.inversed(), shq))
        fr[a] = (la_.translation, qmul(shq.inversed(), qa))
        fr[fa] = (lfa.translation, qmul(qa.inversed(), qb))
        fr[hd] = (lhd.translation, qmul(qb.inversed(), Rh))
        bend = norm(cross(F, N))
        for fn in FN:                                # fingers flat, a little bent back by the push
            pg = unreal.Quat(0, 0, 0, 1)
            for j in (1, 2, 3):
                b = hd + fn + str(j)
                if b not in names:
                    continue
                r0 = L(b, 0).rotation
                ax = pg.inversed().rotate_vector(bend)
                fr[b] = (L(b, 0).translation, qmul(aa(ax, (-6.0, 4.0, 3.0)[j - 1]), r0))
                pg = qmul(pg, r0)
        if f in (0, 39):
            print("f", f, side, "arm reach %.2f" % reach, "contact fwd %.1f" % ux, "shoulder", A0)
    frames.append(fr)
clip.write(frames, names, "Kane heavy hold")
T = math.radians(TILT)
s0 = (CONTACT_H + HALF * math.sin(T)) / math.cos(T)
print("TOWER BASE FORWARD OF KANE %.1f" % (CONTACT_FWD + 2.0 + s0 * math.sin(T) + HALF * math.cos(T)))
# [AI] 끝
