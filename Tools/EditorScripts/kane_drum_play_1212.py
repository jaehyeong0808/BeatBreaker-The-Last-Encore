# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-12 copy of kane_drum_play_1208: seat higher + IK arms so the sticks land on the heads)
# (2026-12-08) Kane plays the (smaller) kit: rebuilds /Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit.
# Same seated pose as kane_drum_sit (legs from MM_Idle_Mixamo bent onto the throne), but the arms now play a simple
# rock beat that loops with the 7.567 s clip (16 beats, about 127 BPM):
#   right hand  hi-hat on every beat (front, a little higher)
#   left hand   snare on beats 2 and 4 (front, lower)
#   right foot  kick pedal on beats 1 and 3 (small heel/ankle tap)
# Strokes: quick rebound up after the hit, hold, accelerating down-stroke into the next hit.
# Sound: AnimNotify_PlaySound on every hit with Kane-only copies of the drum layer sounds (SW_KaneKit_*), which carry a
# distance attenuation (full within 4 m, silent beyond 18 m), so the beat is heard only near the stage.
# HIP_H = hips height above the riser (seat height + ~8). Seat after the 0.58 kit scale: 43.5 cm.

SRC = "/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo"
DST = "/Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit"
HIP_H = float("__HIP__") if "__HIP__"[0] != "_" else 64.0   # 2026-12-12: was 51.5 (sat too low, toms at his face)
BEATS = 16

M = unreal.MathLibrary
eal = unreal.EditorAssetLibrary
src = unreal.load_asset(SRC)
seq = unreal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC, DST)
ctrl = seq.controller
nkeys = unreal.AnimationLibrary.get_num_keys(src)
fps = 30.0
L = (nkeys - 1) / fps
BEAT = L / BEATS
print("keys", nkeys, "len", L, "beat %.4f s = %.1f BPM" % (BEAT, 60.0 / BEAT))

HAT = [i * BEAT for i in range(BEATS)]
SNARE = [i * BEAT for i in range(BEATS) if i % 2 == 1]
KICK = [i * BEAT for i in range(BEATS) if i % 2 == 0]


def stroke(t, hits):
    """1 at the moment of a hit, 0 when the stick is fully raised."""
    prev = max([h for h in hits if h <= t] or [hits[-1] - L])
    nxt = min([h for h in hits if h > t] or [hits[0] + L])
    T = nxt - prev
    tau = t - prev
    up = min(0.16, 0.4 * T)
    down = min(0.15, 0.4 * T)
    if tau < up:
        h = math.sin(0.5 * math.pi * tau / up)
    elif t > nxt - down:
        a = (t - (nxt - down)) / down
        h = 1.0 - a * a
    else:
        h = 1.0
    return 1.0 - h


def V(x, y, z): return unreal.Vector(x, y, z)
def qmul(a, b): return M.multiply_quat_quat(a, b)
def norm(v):
    l = math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z) or 1.0
    return V(v.x / l, v.y / l, v.z / l)
def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)


LEGS = {s: [s + "UpLeg", s + "Leg", s + "Foot"] for s in ("Left", "Right")}
ARMS = {s: [s + "Shoulder", s + "Arm", s + "ForeArm"] for s in ("Left", "Right")}
SPINE = ["Spine", "Spine1", "Spine2"]
FING = {s: [[s + "Hand" + fn + str(i) for i in (1, 2, 3)] for fn in ("Index", "Middle", "Ring", "Pinky")] for s in ("Left", "Right")}
THUMB = {s: [s + "HandThumb1", s + "HandThumb2"] for s in ("Left", "Right")}
NAMES = (["Hips"] + SPINE + sum(LEGS.values(), []) + sum(ARMS.values(), []) + ["LeftHand", "RightHand"]
         + sum(sum(FING.values(), []), []) + sum(THUMB.values(), []))
out = {n: ([], [], []) for n in NAMES}

# Hit points in Kane's mesh space (+Y forward, +X = his left), Kane on TP_KaneDrums yaw 90 (he faces world -X).
# (v3) snare moved / shrunk by kane_snare_fix_1212: head centre (11295,-447) z216. The tom in front (11287,-488) z261.
_eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
_A = {x.get_actor_label(): x for x in _eas.get_all_level_actors()}
_tp = _A["TP_KaneDrums"].get_actor_location()
def to_mesh(wx, wy, wz): return V(wy - _tp.y, -(wx - _tp.x), wz - _tp.z)
TARGET = {"Left": to_mesh(11299, -449, 216), "Right": to_mesh(11304, -489, 259)}   # snare: a little in from the centre; tom: its near half (centre was out of reach)


# ---- (v3) real stick grip, from the hand's own axes in the reference pose:
#  f = wrist -> middle knuckle, t = toward the index / thumb side, n = palm side.
#  The stick lies across the curled fingers (its origin = the grip point, 10 cm from the butt, tip 31 cm ahead),
#  running from the heel of the hand on the pinky side out between thumb and index; palms face down (matched grip).
def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
def mul(a, s): return V(a.x * s, a.y * s, a.z * s)
def sub(a, b): return V(a.x - b.x, a.y - b.y, a.z - b.z)
def ortho(v, ax): return norm(sub(v, mul(ax, dot(v, ax))))
def cross(a, b): return M.cross_vector_vector(a, b)
def _aa(axis, deg):
    a = norm(axis); h = math.radians(deg) * 0.5; s = math.sin(h)
    return unreal.Quat(a.x * s, a.y * s, a.z * s, math.cos(h))
_p = lambda n: unreal.AnimationLibrary.get_bone_pose_for_frame(src, n, 0, False)
# (v4, 2026-12-12 user: "스틱을 쥐고 있는게 부자연스러워 ... 실제 드럼을 칠때 어떻게 잡는지 찾아보고 그대로")
# Matched (American) grip as drum teachers describe it: the stick is pinched between the thumb pad and the first
# joint of the index finger at its balance point (~10-13 cm from the butt); middle, ring and little fingers wrap it
# loosely from underneath; the thumb lies flat along the stick toward the tip; the stick runs diagonally across the
# palm from the heel on the little-finger side out between thumb and index; palms about 45 deg (between palms-down
# German and thumbs-up French); relaxed wrist. v3 had the fingers curling the wrong way (the palm normal came from the
# reference pose's finger tips): the fingers lay straight under the stick.
# Here the palm normal is fixed by handedness (left -F x T, right F x T) and the grip is SOLVED: the stick line is
# placed where the curled fingers form a tube, each finger's curl is scaled until its three segments sit around the
# stick (stick radius + finger radius), and the thumb tip is aimed at the top of the stick just past the index.
FN = ("Index", "Middle", "Ring", "Pinky")
BASE_CURL = {"Index": (48.0, 72.0, 38.0), "Middle": (66.0, 90.0, 52.0), "Ring": (72.0, 94.0, 56.0), "Pinky": (78.0, 96.0, 60.0)}
WRAP_R = 2.3            # stick radius 1.3 + finger half-thickness ~1.0


def chain_pts(side, fn, c, bend):
    """hand-space points of a finger (knuckle, two middle joints, tip) with curls c (deg) about `bend`"""
    h = side + "Hand"
    bones = [h + fn + str(i) for i in (1, 2, 3, 4)]
    pos = _p(bones[0]).translation
    acc_ref = unreal.Quat(0, 0, 0, 1); acc_new = unreal.Quat(0, 0, 0, 1)
    pts = [pos]
    for j in range(3):
        r = _p(bones[j]).rotation
        ax = acc_ref.inversed().rotate_vector(bend)
        acc_new = qmul(acc_new, qmul(_aa(ax, c[j]), r)); acc_ref = qmul(acc_ref, r)
        pos = add(pos, acc_new.rotate_vector(_p(bones[j + 1]).translation))
        pts.append(pos)
    return pts


def line_dist(p, g, s):
    d = sub(p, g)
    return math.sqrt(max(0.0, dot(d, d) - dot(d, s) ** 2))


def seg_err(pts, g, s):
    e = 0.0
    for j in range(3):
        m = mul(add(pts[j], pts[j + 1]), 0.5)
        e += (line_dist(m, g, s) - WRAP_R) ** 2
    return e


HAX = {}
for _s in ("Left", "Right"):
    h = _s + "Hand"
    F = norm(_p(h + "Middle1").translation)
    Tt = ortho(sub(_p(h + "Index1").translation, _p(h + "Middle1").translation), F)
    N = norm(cross(F, Tt)) if _s == "Right" else mul(norm(cross(F, Tt)), -1.0)
    BEND = norm(cross(F, N))
    S_L = norm(add(mul(Tt, 0.78), mul(F, 0.62)))                # diagonal across the palm, out toward the index
    k = {fn: 1.0 for fn in FN}
    cur = lambda fn: tuple(x * k[fn] for x in BASE_CURL[fn])
    pts = chain_pts(_s, "Middle", cur("Middle"), BEND)
    g = mul(add(add(pts[0], pts[1]), add(pts[2], pts[3])), 0.25)
    U1 = ortho(N, S_L); U2 = norm(cross(S_L, U1))
    for it in range(3):
        for fn in FN:                                           # curl of each finger around the line
            best = None
            for kk in [0.55 + 0.05 * i for i in range(21)]:
                k[fn] = kk
                e = seg_err(chain_pts(_s, fn, cur(fn), BEND), g, S_L)
                if best is None or e < best[0]:
                    best = (e, kk)
            k[fn] = best[1]
        best = None                                             # the line inside the fist
        allp = {fn: chain_pts(_s, fn, cur(fn), BEND) for fn in FN}
        for i in range(-8, 9):
            for j in range(-8, 9):
                gg = add(g, add(mul(U1, 0.25 * i), mul(U2, 0.25 * j)))
                e = sum(seg_err(allp[fn], gg, S_L) for fn in FN)
                if best is None or e < best[0]:
                    best = (e, gg)
        g = best[1]
    allp = {fn: chain_pts(_s, fn, cur(fn), BEND) for fn in FN}
    # balance point = the line next to the index finger's first joint
    ip = allp["Index"][1]
    GRIP = add(g, mul(S_L, dot(sub(ip, g), S_L)))
    # thumb: tip on top of the stick, 2 cm toward the tip from the index joint, opposite the index finger
    mid_i = mul(add(allp["Index"][1], allp["Index"][2]), 0.5)
    away = mul(ortho(sub(mid_i, GRIP), S_L), -1.0)
    th_target = add(add(GRIP, mul(S_L, 2.5)), mul(away, 2.0))
    t1, t2, t3, t4 = [_p(h + "Thumb" + str(i)) for i in (1, 2, 3, 4)]
    tb = norm(cross(norm(t2.translation), N))
    v = add(t2.translation, t2.rotation.rotate_vector(add(t3.translation, t3.rotation.rotate_vector(t4.translation))))
    th_q = qmul(M.quat_find_between_vectors(norm(t1.rotation.rotate_vector(v)), norm(sub(th_target, t1.translation))), t1.rotation)
    HAX[_s] = dict(F=F, T=Tt, N=N, S=S_L, GRIP=GRIP, BEND=BEND, CURL={fn: cur(fn) for fn in FN}, THUMB1=th_q)
    print(_s, "grip", GRIP, "curl k", {fn: round(k[fn], 2) for fn in FN})
    for fn in FN:
        pp = allp[fn]
        print("   %-6s seg dist %s  tip toward palm %.1f" % (fn, ["%.1f" % line_dist(mul(add(pp[j], pp[j + 1]), 0.5), g, S_L) for j in range(3)], dot(sub(pp[3], pp[0]), N)))
    print("   butt end from grip 10 cm; hand width from index to pinky knuckle %.1f, line from grip to pinky %.1f" % (
        line_dist(_p(h + "Index1").translation, _p(h + "Pinky1").translation, S_L), dot(sub(allp["Pinky"][1], GRIP), S_L)))
TIP = 31.0
P_HIT = {"Left": 13.0, "Right": 9.0}       # stick below horizontal at the hit (deg); raised: tip up
P_UP = -24.0


def hand_rot(side, st_dir, palm):
    """component-space hand rotation: stick axis -> st_dir, palm normal as close as possible to `palm`"""
    hx = HAX[side]
    q1 = M.quat_find_between_vectors(hx["S"], st_dir)
    n1 = ortho(q1.rotate_vector(hx["N"]), st_dir)
    q2 = M.quat_find_between_vectors(n1, ortho(palm, st_dir))
    return qmul(q2, q1)


def twist_about(q, axis):
    """twist part of q about axis (q = swing * twist, both in q's input frame)"""
    a = norm(axis); d = q.x * a.x + q.y * a.y + q.z * a.z
    t = unreal.Quat(a.x * d, a.y * d, a.z * d, q.w)
    l = math.sqrt(t.x * t.x + t.y * t.y + t.z * t.z + t.w * t.w) or 1.0
    return unreal.Quat(t.x / l, t.y / l, t.z / l, t.w / l)


def slerp_id(q, f):
    """rotation of fraction f of q (from identity)"""
    w = max(-1.0, min(1.0, q.w)); ang = 2.0 * math.acos(w); s = math.sqrt(max(1e-12, 1.0 - w * w))
    if ang < 1e-5:
        return unreal.Quat(0, 0, 0, 1)
    return _aa(V(q.x / s, q.y / s, q.z / s), math.degrees(ang * f))


# move the stick props into the new grip (relative to the hand bones)
for _s in ("Left", "Right"):
    _st = _A["KaneStick_" + _s[0]]
    hx = HAX[_s]
    rot = M.make_rot_from_xz(hx["S"], hx["N"])
    _st.root_component.set_editor_property("relative_location", hx["GRIP"])
    _st.root_component.set_editor_property("relative_rotation", rot)
print("targets", TARGET)

for f in range(nkeys):
    t = f / fps
    loc = {n: unreal.AnimationLibrary.get_bone_pose_for_frame(src, n, f, False) for n in NAMES}
    newq = {n: loc[n].rotation for n in NAMES}
    newp = {n: loc[n].translation for n in NAMES}
    hq = loc["Hips"].rotation
    hp = loc["Hips"].translation
    dz = HIP_H - hp.z
    newp["Hips"] = V(hp.x, hp.y - 4.0, HIP_H)

    kick = stroke(t, KICK)
    for side, (u, l, ft) in LEGS.items():
        uq = qmul(hq, loc[u].rotation); up = add(hp, hq.rotate_vector(loc[u].translation))
        lq = qmul(uq, loc[l].rotation); lp = add(up, uq.rotate_vector(loc[l].translation))
        fq = qmul(lq, loc[ft].rotation); fp = add(lp, lq.rotate_vector(loc[ft].translation))
        up2 = V(up.x, up.y - 4.0, up.z + dz)
        thigh = loc[l].translation.length(); shin = loc[ft].translation.length()
        out_x = 1.0 if (up.x - hp.x) > 0 else -1.0
        knee_z = max(fp.z, 6.0) + shin * math.cos(math.radians(8))
        # right foot: the knee lifts a little before each kick and drops on it
        lift = (1.0 - kick) * 3.0 if side == "Right" else 0.0
        sa = max(-0.3, min(0.95, (up2.z - knee_z - lift) / thigh))
        ca = math.sqrt(1 - sa * sa)
        d = norm(V(out_x * 0.42 * ca, ca, -sa))      # (v3) knees a bit apart, like a drummer (was 0.30)
        t0 = norm(uq.rotate_vector(loc[l].translation))
        uq2 = qmul(M.quat_find_between_vectors(t0, d), uq)
        lq_tmp = qmul(uq2, loc[l].rotation)
        s0 = norm(lq_tmp.rotate_vector(loc[ft].translation))
        e = norm(V(out_x * 0.05, math.sin(math.radians(8)), -math.cos(math.radians(8))))
        lq2 = qmul(M.quat_find_between_vectors(s0, e), lq_tmp)
        newq[u] = qmul(hq.inversed(), uq2)
        newq[l] = qmul(uq2.inversed(), lq2)
        newq[ft] = qmul(lq2.inversed(), fq)

    # ---- arms (2026-12-12): two-bone IK so the stick TIPS land on real drum heads of the kit
    sp = newp["Hips"]; sq = hq
    for n in SPINE:
        sp = add(sp, sq.rotate_vector(loc[n].translation)); sq = qmul(sq, loc[n].rotation)
    for side, (sh, a, fa) in ARMS.items():
        hit = stroke(t, SNARE if side == "Left" else HAT)
        hand = side + "Hand"
        shq = qmul(sq, loc[sh].rotation); shp = add(sp, sq.rotate_vector(loc[sh].translation))
        aq = qmul(shq, loc[a].rotation); S0 = add(shp, shq.rotate_vector(loc[a].translation))
        la = loc[fa].translation.length(); lb = loc[hand].translation.length()
        T_hit = TARGET[side]
        # (v3) wrist stroke: at the hit the tip is on the head with the stick a little below horizontal; raised, the
        # tip is ~28 cm up with the stick pointing up (the wrist cocks back, the hand itself rises only ~12 cm)
        k = 1.0 - hit
        ke = k * k * (3.0 - 2.0 * k)
        # the right hand plays the high tom (head at his chin height): it comes in from the right of his face with a
        # smaller stroke, so the fist never rises in front of the face
        RAISE = {"Left": 28.0, "Right": 20.0}[side]
        T = V(T_hit.x, T_hit.y - 5.0 * ke, T_hit.z + 0.8 + RAISE * ke)
        # heading: left = from between the shoulder and his centre (the sticks make a V toward the kit);
        # right = from outside his right shoulder
        inward = -1.0 if side == "Left" else 1.0          # toward his centre line (mesh X)
        base = V(S0.x + (inward * 9.0 if side == "Left" else -16.0), S0.y, S0.z)
        hd = norm(V(T.x - base.x, T.y - base.y, 0.0))
        p_up = P_UP if side == "Left" else -12.0
        pitch = math.radians(P_HIT[side] + (p_up - P_HIT[side]) * ke)
        st_dir = V(hd.x * math.cos(pitch), hd.y * math.cos(pitch), -math.sin(pitch))
        palm = norm(V(inward * 0.9, -0.1, -1.0))          # (v4) American grip: palms ~45 deg, between down and in
        Rh = hand_rot(side, st_dir, palm)
        g = Rh.rotate_vector(HAX[side]["GRIP"])
        H = V(T.x - st_dir.x * TIP - g.x, T.y - st_dir.y * TIP - g.y, T.z - st_dir.z * TIP - g.z)
        dv = V(H.x - S0.x, H.y - S0.y, H.z - S0.z); d = max(abs(la - lb) + 1.0, min(la + lb - 0.5, dv.length()))
        u = norm(dv)
        pole = V(1.0 if side == "Left" else -1.0, -0.2, -1.0)          # elbows out and down
        pd = pole.x * u.x + pole.y * u.y + pole.z * u.z
        v = norm(V(pole.x - u.x * pd, pole.y - u.y * pd, pole.z - u.z * pd))
        x = (la * la - lb * lb + d * d) / (2.0 * d); y = math.sqrt(max(0.0, la * la - x * x))
        E = V(S0.x + u.x * x + v.x * y, S0.y + u.y * x + v.y * y, S0.z + u.z * x + v.z * y)
        Hs = V(S0.x + u.x * d, S0.y + u.y * d, S0.z + u.z * d)
        a0 = norm(aq.rotate_vector(loc[fa].translation))
        aq2 = qmul(M.quat_find_between_vectors(a0, norm(V(E.x - S0.x, E.y - S0.y, E.z - S0.z))), aq)
        faq_tmp = qmul(aq2, loc[fa].rotation)
        f0 = norm(faq_tmp.rotate_vector(loc[hand].translation))
        faq2 = qmul(M.quat_find_between_vectors(f0, norm(V(Hs.x - E.x, Hs.y - E.y, Hs.z - E.z))), faq_tmp)
        # hand: the grip rotation; half of its twist about the forearm goes to the forearm (no twist bones: this
        # keeps the wrist from wringing)
        qh = qmul(faq2.inversed(), Rh)
        tw = twist_about(qh.inversed(), loc[hand].translation).inversed()
        half = slerp_id(tw, 0.5)
        faq3 = qmul(faq2, half)
        newq[sh] = loc[sh].rotation
        newq[a] = qmul(shq.inversed(), aq2)
        newq[fa] = qmul(aq2.inversed(), faq3)
        newq[hand] = qmul(faq3.inversed(), Rh)
        # fingers wrap the stick, the thumb lies along it toward the tip
        # (v4) solved grip (reference-pose finger rotations, same as chain_pts)
        hx = HAX[side]
        for chain in FING[side]:
            fn = chain[0][len(side) + 4:-1]
            pg = unreal.Quat(0.0, 0.0, 0.0, 1.0)
            for j, b in enumerate(chain):
                r0 = _p(b).rotation
                ax = pg.inversed().rotate_vector(hx["BEND"])
                newq[b] = qmul(_aa(ax, hx["CURL"][fn][j] + 3.0 * (1.0 - ke)), r0)   # squeeze a little on the hit
                pg = qmul(pg, r0)
        t1, t2 = THUMB[side]
        newq[t1] = hx["THUMB1"]
        newq[t2] = _p(t2).rotation
        if f == 0:
            print(side, "reach %.0f of %.0f" % (dv.length(), la + lb), "shoulder", S0, "hand", H, "tip", T)
    for n in NAMES:
        P, R, S = out[n]
        P.append(newp[n]); R.append(newq[n]); S.append(loc[n].scale3d)

ctrl.open_bracket("Kane drum play", False)
for n in NAMES:
    P, R, S = out[n]
    if not ctrl.set_bone_track_keys(n, P, R, S, False):
        print("FAILED", n)
ctrl.close_bracket(False)

# ---- sounds: Kane-only copies with attenuation
SFX = "/Game/BeatBreaker/Audio/Sfx/"
ATT = SFX + "ATT_KaneKit"
if not eal.does_asset_exist(ATT):
    att = unreal.AssetToolsHelpers.get_asset_tools().create_asset("ATT_KaneKit", SFX[:-1], unreal.SoundAttenuation, None)
else:
    att = unreal.load_asset(ATT)
st = att.get_editor_property("attenuation")
st.set_editor_property("attenuate", True)
st.set_editor_property("spatialize", True)
st.set_editor_property("distance_algorithm", unreal.AttenuationDistanceModel.NATURAL_SOUND)
st.set_editor_property("attenuation_shape", unreal.AttenuationShape.SPHERE)
st.set_editor_property("attenuation_shape_extents", V(400.0, 0, 0))
st.set_editor_property("falloff_distance", 1400.0)
att.set_editor_property("attenuation", st)
eal.save_loaded_asset(att)
snd = {}
for k in ("Kick", "Snare", "Hat"):
    p = SFX + "SW_KaneKit_" + k
    if not eal.does_asset_exist(p):
        eal.duplicate_asset(SFX + "SW_BB_Drum" + k, p)
    w = unreal.load_asset(p)
    w.set_editor_property("attenuation_settings", att)
    eal.save_loaded_asset(w)
    snd[k] = w

AL = unreal.AnimationLibrary
for tr in list(AL.get_animation_notify_track_names(seq)):
    AL.remove_animation_notify_track(seq, tr)
AL.add_animation_notify_track(seq, "Drums")
n = 0
for k, times, vol in (("Kick", KICK, 0.9), ("Snare", SNARE, 0.75), ("Hat", HAT, 0.45)):
    for tm in times:
        ev = AL.add_animation_notify_event(seq, "Drums", max(0.0, tm), unreal.AnimNotify_PlaySound)
        ev.set_editor_property("sound", snd[k])
        ev.set_editor_property("volume_multiplier", vol)
        ev.set_editor_property("pitch_multiplier", 1.0)
        n += 1
eal.save_asset(DST)
print("saved", DST, "hip", HIP_H, "notifies", n)
# [AI] 끝
