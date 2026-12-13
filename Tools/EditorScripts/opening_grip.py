# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Opening cutscene: designs Rion's phone grip (left hand) and writes Tools/ZoneA/opening_grip.json.
# Pure Python (no unreal module) - run with any Python 3:  python opening_grip.py <grip_base.json> [out.json]
#   grip_base.json = world bone transforms of the hold pose, measured in PIE (see 41장).
# Grip: phone in front of the chest facing the eyes, its back resting on the left fingers, the fingers wrapping
# the right edge, the thumb along the left edge on the front. Arm = two-bone IK from the shoulder; part of the
# hand's twist goes into the forearm. Output: local rotations (x,y,z,w) of the arm/hand/finger bones for the
# raised pose, and the phone transform relative to the LeftHand bone.
import json, math, sys, os

# ---------------------------------------------------------------- tunables (cm / degrees, Rion's frame)
EYE_OFS = (9.0, 0.0, 9.0)          # eyes relative to the Head bone (forward, right, up)
PHONE_FROM_EYE = (31.0, -5.0, -23.0)  # phone centre relative to the eyes
FINGER_DIR = (0.93, 0.36)          # finger direction = a*phone_right + b*phone_up
KNUCKLE_AT = (1.4, -0.4, -3.0)    # middle knuckle in phone space (x right, y up, z out of the screen). 12-11: deep enough that the thumb taps with a bent tip joint (~24 deg, the relaxed tapping posture), z -3.0 keeps the palm off the glass
CURL = {                           # per finger: (proximal, middle, distal) bend toward the palm
    "Index": (-4, 6, 14), "Middle": (-4, 8, 16), "Ring": (-3, 7, 13), "Pinky": (-3, 6, 10)}
FINGER_TIP_SIDE = (4.0, 0.9)     # fingertips curl round the right edge: (x, z) in phone space; None = use CURL as is
THUMB_TIP =(-5.0, -0.5, 0.0)      # thumb tip target in phone space
ELBOW_POLE = (-0.15, -0.75, -1.0)  # elbow bends out/down
FOREARM_TWIST_SHARE = 0.5

# ---------------------------------------------------------------- math (UE convention: q*v*q^-1, Qworld = Qparent*Qlocal)
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz]
def qinv(q): return [-q[0], -q[1], -q[2], q[3]]
def qnorm(q):
    l = math.sqrt(sum(x*x for x in q)); return [x / l for x in q]
def qrot(q, v): return qmul(qmul(q, [v[0], v[1], v[2], 0.0]), qinv(q))[:3]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, s): return [x * s for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]]
def ln(v): return math.sqrt(dot(v, v))
def nrm(v): l = ln(v); return [x / l for x in v]
def fromto(a, b):
    a = nrm(a); b = nrm(b); c = cross(a, b); d = dot(a, b)
    if d < -0.9999:
        ax = nrm(cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0])); return [ax[0], ax[1], ax[2], 0.0]
    return qnorm([c[0], c[1], c[2], 1.0 + d])
def qaxis(axis, deg):
    h = math.radians(deg) * 0.5; s = math.sin(h); a = nrm(axis)
    return [a[0]*s, a[1]*s, a[2]*s, math.cos(h)]
def from_axes(X, Y, Z):
    m = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2; return qnorm([(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, 0.25 * s])
    if m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2; return qnorm([0.25 * s, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s, (m[2][1] - m[1][2]) / s])
    if m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2; return qnorm([(m[0][1] + m[1][0]) / s, 0.25 * s, (m[1][2] + m[2][1]) / s, (m[0][2] - m[2][0]) / s])
    s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2; return qnorm([(m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, 0.25 * s, (m[1][0] - m[0][1]) / s])
def qpow(q, t):
    q = q if q[3] >= 0 else mul(q, -1) + []
    q = [q[0], q[1], q[2], q[3]]
    ang = 2 * math.acos(max(-1.0, min(1.0, q[3])))
    if ang < 1e-6: return [0, 0, 0, 1]
    ax = nrm(q[:3]); return qaxis(ax, math.degrees(ang) * t)

# ---------------------------------------------------------------- data
base = json.load(open(sys.argv[1]))
B = base["bones"]
def P(n): return B[n]["w"][:3]
def Q(n): return qnorm(B[n]["w"][3:7])
def par(n): return B[n]["p"]
def tloc(n): return qrot(qinv(Q(par(n))), sub(P(n), P(par(n))))   # local translation of n in its parent

actor = base["actor"]; yawq = qnorm(actor[3:7])
fwd = qrot(yawq, [1, 0, 0]); right = qrot(yawq, [0, 1, 0]); up = [0, 0, 1]
def frame(v): return add(add(mul(fwd, v[0]), mul(right, v[1])), mul(up, v[2]))

eye = add(P("Head"), frame(EYE_OFS))
Pc = add(eye, frame(PHONE_FROM_EYE))                      # phone centre
N = nrm(sub(eye, Pc))                                       # screen normal (phone +Z)
U = nrm(sub(up, mul(N, dot(N, up))))                        # phone top (phone -Y)
R = cross(N, U)                                             # phone right (phone +X)
Qphone = from_axes(R, mul(U, -1), N)
def ph(v): return add(Pc, add(add(mul(R, v[0]), mul(U, v[1])), mul(N, v[2])))   # phone space (x right, y up, z out)

# hand frame: -Y = fingers, -Z = palm (faces the phone back = N), +X = thumb side
F = nrm(add(mul(R, FINGER_DIR[0]), mul(U, FINGER_DIR[1])))
Yh = mul(F, -1); Zh = mul(N, -1); Xh = cross(Yh, Zh)
Qh = from_axes(Xh, Yh, Zh)
mid1 = tloc("LeftHandMiddle1")
W = sub(ph(KNUCKLE_AT), qrot(Qh, mid1))                     # wrist so the middle knuckle sits behind the phone

# ---------------------------------------------------------------- arm IK
S = P("LeftArm"); L1 = ln(tloc("LeftForeArm")); L2 = ln(tloc("LeftHand"))
D = sub(W, S); d = ln(D)
if d > L1 + L2 - 0.5:
    W = add(S, mul(nrm(D), L1 + L2 - 0.5)); D = sub(W, S); d = ln(D); print("WARNING wrist out of reach, clamped")
a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(0.0, L1 * L1 - a * a))
dn = nrm(D); pole = frame(ELBOW_POLE); pole = nrm(sub(pole, mul(dn, dot(pole, dn))))
E = add(add(S, mul(dn, a)), mul(pole, h))

Qs = Q("LeftShoulder"); Qa0 = Q("LeftArm"); Qf0 = Q("LeftForeArm")
dirA0 = qrot(Qa0, nrm(tloc("LeftForeArm")))
Qa = qmul(fromto(dirA0, sub(E, S)), Qa0)
Qf1 = qmul(Qa, qmul(qinv(Qa0), Qf0))
dirF1 = qrot(Qf1, nrm(tloc("LeftHand")))
Qf = qmul(fromto(dirF1, sub(W, E)), Qf1)
# move part of the wrist twist into the forearm
rel = qmul(qinv(Qf), Qh)
axisF = nrm(tloc("LeftHand"))                              # forearm bone axis in its own frame
proj = dot(rel[:3], axisF)
tw = qnorm([axisF[0] * proj, axisF[1] * proj, axisF[2] * proj, rel[3]])
Qf = qmul(Qf, qpow(tw, FOREARM_TWIST_SHARE))

out = {"leftarm": qmul(qinv(Qs), Qa), "leftforearm": qmul(qinv(Qa), Qf), "lefthand": qmul(qinv(Qf), Qh)}

# ---------------------------------------------------------------- fingers (absolute bend in the hand frame)
Qh0 = Q("LeftHand")
pos = {"LeftHand": W}; qw = {"LeftHand": Qh}
tips = {}
def finger_pose(f, bends):
    cum = 0.0; parent = "LeftHand"; P_ = {"LeftHand": W}; QW = {"LeftHand": Qh}; L = {}
    for k in (1, 2, 3):
        n = "LeftHand%s%d" % (f, k); child = "LeftHand%s%d" % (f, k + 1)
        rel0 = qmul(qinv(Qh0), Q(n))                           # joint frame relative to the hand (old pose)
        cur = qrot(rel0, nrm(tloc(child)))                     # its bone direction in hand space
        cum += bends[k - 1]
        straight = [cur[0], cur[1], 0.0]                       # remove the old curl, keep the splay
        want = qrot(qaxis([1, 0, 0], cum), nrm(straight))
        relN = qmul(fromto(cur, want), rel0)
        QW[n] = qmul(Qh, relN)
        P_[n] = add(P_[parent], qrot(QW[parent], tloc(n)))
        L[n.lower()] = qmul(qinv(QW[parent]), QW[n])
        parent = n
    return L, P_, QW, add(P_[parent], qrot(QW[parent], tloc("LeftHand%s4" % f)))
def phone_xz(p):
    v = sub(p, Pc); return dot(v, R), dot(v, N)
for f in ["Index", "Middle", "Ring", "Pinky"]:
    bends = CURL[f]
    if FINGER_TIP_SIDE is not None:
        # real grip: the fingertips hug the right side of the phone. Search the knuckle / middle / tip bends
        # (tip joint follows the middle one, 0.75x) that bring the tip there.
        best = None
        for m in range(-10, 61, 2):
            for p in range(0, 131, 3):
                bb = (m, p, 0.75 * p)
                x, z = phone_xz(finger_pose(f, bb)[3])
                e = (x - FINGER_TIP_SIDE[0]) ** 2 + (z - FINGER_TIP_SIDE[1]) ** 2 + 0.00002 * (m * m + p * p)
                if best is None or e < best[0]: best = (e, bb)
        bends = best[1]
        print("finger", f, "bends (%.0f, %.0f, %.0f)" % bends)
    L, P_, QW, tip = finger_pose(f, bends)
    out.update(L); pos.update(P_); qw.update(QW); tips[f] = tip

# thumb: aim the whole chain (old bends kept) at the left edge, front side
t1 = "LeftHandThumb1"
rel0 = qmul(qinv(Qh0), Q(t1)); qt1 = qmul(Qh, rel0)
pos[t1] = add(W, qrot(Qh, tloc(t1)))
# old tip in the thumb1 frame
q2 = qmul(qinv(Q(t1)), Q("LeftHandThumb2")); q3 = qmul(qinv(Q(t1)), Q("LeftHandThumb3"))
tip_l = add(add(tloc("LeftHandThumb2"), qrot(q2, tloc("LeftHandThumb3"))), qrot(q3, tloc("LeftHandThumb4")))
cur = qrot(qt1, tip_l); target = sub(ph(THUMB_TIP), pos[t1])
qt1 = qmul(fromto(cur, target), qt1)
out[t1.lower()] = qmul(qinv(Qh), qt1)
tips["Thumb"] = add(pos[t1], qrot(qt1, tip_l))

# ---------------------------------------------------------------- thumb tap on the play button (▶ of LAST_ENCORE.wav)
# Three thumb poses (local rotations of Thumb1..3): rest (beside the left edge), hover (above the button),
# press (pad on the glass). Each pose bends the IP joint (Thumb3) fully and the MCP joint (Thumb2) half, the
# amount solved so that the pad reaches the target; the CMC joint (Thumb1) aims the chain and rolls the pad
# toward the glass - like a real thumb, which bends at all three joints instead of swinging stiffly.
def in_phone(p):
    v = sub(p, Pc); return [round(dot(v, R), 2), round(dot(v, U), 2), round(dot(v, N), 2)]
PLAY_BTN_PX = (93.0, 573.0)       # play disc centre in the 640x1110 screen widget (BBPhoneScreenWidget)
GLASS_Z = 0.52                    # glass surface (phone space z)
THUMB_R = 0.75                    # bone line -> pad skin
HOVER_Z = 0.8                     # pad above the glass before / after the tap (a real tap lifts the thumb only ~1 cm)
ARC_Z = 1.2                       # pad height at the top of the swing from the left edge to the button
THUMB_REST = (-4.2, 0.8, 1.8)     # rest = "ready" thumb: pad ~1.3 cm over the left edge, between the bubble and the card, pointing
                                  # up-right (12-11: resting it upright beside the phone made the tap a big windshield-wiper sweep)
PRESS_SINK = 0.05                 # the pad flattens a little on the glass
HOVER_BACK = 0.3                  # hover sits a little back toward the thumb base (the tip lifts up-and-back when the MCP opens)
PAD_ROLL = 0.85                   # how much the pad turns toward the glass (0..1)
btn = ((PLAY_BTN_PX[0] - 320.0) / 100.0, (555.0 - PLAY_BTN_PX[1]) / 100.0)
t2n, t3n, t4n = "LeftHandThumb2", "LeftHandThumb3", "LeftHandThumb4"
q2_0 = qmul(qinv(Q(t1)), Q(t2n)); q3_0 = qmul(qinv(Q(t2n)), Q(t3n))
pad_l = add(mul(tloc(t4n), 0.7), [-THUMB_R, 0.0, 0.0])          # pad = -X side of the distal segment
def thumb_chain(f):
    q2 = qmul(q2_0, qaxis([0, 0, 1], -0.5 * f)); q3 = qmul(q3_0, qaxis([0, 0, 1], -f))
    p = add(tloc(t2n), qrot(q2, add(tloc(t3n), qrot(q3, pad_l))))
    n = qrot(qmul(q2, q3), [-1.0, 0.0, 0.0])
    return q2, q3, p, n
Qt1_rest = qt1
def solve_thumb(target, roll_w):
    B = pos[t1]; d = ln(sub(target, B))
    lo, hi = -35.0, 95.0                                        # extension .. flexion (deg at the IP joint)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if ln(thumb_chain(mid)[2]) > d: lo = mid
        else: hi = mid
    f = 0.5 * (lo + hi); q2, q3, p, n = thumb_chain(f)
    reach_err = ln(p) - d
    Q1 = qmul(fromto(qrot(Qt1_rest, p), sub(target, B)), Qt1_rest)
    a = nrm(sub(target, B)); nw = qrot(Q1, n); want = mul(N, -1.0)
    pn = sub(nw, mul(a, dot(nw, a))); pw = sub(want, mul(a, dot(want, a)))
    if ln(pn) > 1e-4 and ln(pw) > 1e-4:
        pn = nrm(pn); pw = nrm(pw)
        ang = math.degrees(math.atan2(dot(cross(pn, pw), a), dot(pn, pw)))
        ang = max(-70.0, min(70.0, ang)) * roll_w
        Q1 = qmul(qaxis(a, ang), Q1)
    tip = add(B, qrot(Q1, p))
    return {t1.lower(): qmul(qinv(Qh), Q1), t2n.lower(): q2, t3n.lower(): q3}, f, reach_err, tip
b1 = in_phone(pos[t1]); bd = [b1[0] - btn[0], b1[1] - btn[1]]; bl = math.hypot(*bd)
hover_xy = (btn[0] + HOVER_BACK * bd[0] / bl, btn[1] + HOVER_BACK * bd[1] / bl)
arc_xy = (0.5 * (THUMB_REST[0] + hover_xy[0]), 0.5 * (THUMB_REST[1] + hover_xy[1]))
thumb = {}
for name, target, rw in (("rest", THUMB_REST, 0.5), ("arc", arc_xy + (GLASS_Z + ARC_Z,), 0.7), ("hover", hover_xy + (GLASS_Z + HOVER_Z,), PAD_ROLL), ("press", (btn[0], btn[1], GLASS_Z - PRESS_SINK), PAD_ROLL)):
    pose_, f, err, tip = solve_thumb(ph(target), rw)
    thumb[name] = pose_
    if name == "rest":
        out.update(pose_); tips["Thumb"] = tip
    print("thumb", name, "IP flex %.1f deg" % f, "reach err %.2f cm" % err, "pad at", in_phone(tip), "button", [round(btn[0], 2), round(btn[1], 2)])

# phone relative to the hand bone
rel_loc = qrot(qinv(Qh), sub(Pc, W)); rel_rot = qmul(qinv(Qh), Qphone)

def in_phone(p):
    v = sub(p, Pc); return [round(dot(v, R), 2), round(dot(v, U), 2), round(dot(v, N), 2)]
report = {
    "reach": round(d, 1), "upper": round(L1, 1), "fore": round(L2, 1),
    "elbow_rel_shoulder": [round(x, 1) for x in sub(E, S)], "wrist_world": [round(x, 1) for x in W],
    "phone_world": [round(x, 1) for x in Pc], "eye_dist": round(ln(sub(eye, Pc)), 1),
    "tips_in_phone(x right,y up,z out)": {k: in_phone(v) for k, v in tips.items()},
    "knuckles_in_phone": {f: in_phone(pos["LeftHand%s1" % f]) for f in ["Index", "Middle", "Ring", "Pinky"]},
    "wrist_in_phone": in_phone(W),
}
print(json.dumps(report, indent=1))
res = {"local": {k: [round(x, 6) for x in v] for k, v in out.items()},
       "thumb": {k: {b: [round(x, 6) for x in q] for b, q in v.items()} for k, v in thumb.items()},
       "tap_tilt_axis": [round(x, 6) for x in qrot(qinv(Qh), U)],   # phone long axis in LeftHand local: + angle pushes the left edge back
       "phone_rel_loc": [round(x, 4) for x in rel_loc], "phone_rel_quat": [round(x, 6) for x in rel_rot]}
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "opening_grip.json")
json.dump(res, open(dst, "w"), indent=1)
print("wrote", dst)
# [AI] 끝
