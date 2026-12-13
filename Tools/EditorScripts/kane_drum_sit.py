# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Kane drum-sit animation: copies MM_Idle_Mixamo (upper-body breathing) and bends the legs into
# a seated pose (thighs forward, shins down, feet flat), arms forward with a light alternating
# stick motion. Result: /Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit (leon_Skeleton).
# HIP_H = hips joint height above the floor the actor stands on (seat height ~ HIP_H - 10).
import unreal, math

SRC = "/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo"
DST = "/Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit"
HIP_H = float("__HIP__") if "__HIP__"[0] != "_" else 84.0
DRUM_HZ = 2.0      # stick hits per second per hand (alternating)

M = unreal.MathLibrary
eal = unreal.EditorAssetLibrary
src = unreal.load_asset(SRC)
seq = unreal.load_asset(DST) if eal.does_asset_exist(DST) else eal.duplicate_asset(SRC, DST)
ctrl = seq.controller
nkeys = unreal.AnimationLibrary.get_num_keys(src)
fps = 30.0
print("keys", nkeys, "len", seq.get_play_length())

def V(x, y, z): return unreal.Vector(x, y, z)
def qmul(a, b): return M.multiply_quat_quat(a, b)
def norm(v):
    l = math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z) or 1.0
    return V(v.x / l, v.y / l, v.z / l)
def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)

LEGS = {s: [s + "UpLeg", s + "Leg", s + "Foot"] for s in ("Left", "Right")}
ARMS = {s: [s + "Shoulder", s + "Arm", s + "ForeArm"] for s in ("Left", "Right")}
SPINE = ["Spine", "Spine1", "Spine2"]
NAMES = ["Hips"] + SPINE + sum(LEGS.values(), []) + sum(ARMS.values(), [])

out = {n: ([], [], []) for n in NAMES}
period = (nkeys - 1) / max(1, round((nkeys - 1) / (fps / DRUM_HZ)))

for f in range(nkeys):
    loc = {}
    for n in NAMES:
        loc[n] = unreal.AnimationLibrary.get_bone_pose_for_frame(src, n, min(f, nkeys - 1), False)
    newq = {n: loc[n].rotation for n in NAMES}
    newp = {n: loc[n].translation for n in NAMES}

    hq = loc["Hips"].rotation
    hp = loc["Hips"].translation
    dz = HIP_H - hp.z
    newp["Hips"] = V(hp.x, hp.y - 4.0, HIP_H)       # pelvis a little back on the seat

    # ---- legs
    for side, (u, l, ft) in LEGS.items():
        uq = qmul(hq, loc[u].rotation); up = add(hp, hq.rotate_vector(loc[u].translation))
        lq = qmul(uq, loc[l].rotation); lp = add(up, uq.rotate_vector(loc[l].translation))
        fq = qmul(lq, loc[ft].rotation); fp = add(lp, lq.rotate_vector(loc[ft].translation))
        up2 = V(up.x, up.y - 4.0, up.z + dz)
        thigh = loc[l].translation.length(); shin = loc[ft].translation.length()
        out_x = 1.0 if (up.x - hp.x) > 0 else -1.0
        knee_z = max(fp.z, 6.0) + shin * math.cos(math.radians(8))
        sa = max(-0.3, min(0.95, (up2.z - knee_z) / thigh))
        ca = math.sqrt(1 - sa * sa)
        d = norm(V(out_x * 0.30 * ca, ca, -sa))
        t0 = norm(uq.rotate_vector(loc[l].translation))
        uq2 = qmul(M.quat_find_between_vectors(t0, d), uq)
        lq_tmp = qmul(uq2, loc[l].rotation)
        s0 = norm(lq_tmp.rotate_vector(loc[ft].translation))
        e = norm(V(out_x * 0.05, math.sin(math.radians(8)), -math.cos(math.radians(8))))
        lq2 = qmul(M.quat_find_between_vectors(s0, e), lq_tmp)
        newq[u] = qmul(hq.inversed(), uq2)
        newq[l] = qmul(uq2.inversed(), lq2)
        newq[ft] = qmul(lq2.inversed(), fq)

    # ---- arms: upper arm down/forward, forearm forward over the snare, alternating hits
    sq = hq; sp = hp
    for n in SPINE:
        sp = add(sp, sq.rotate_vector(loc[n].translation)); sq = qmul(sq, loc[n].rotation)
    t = f / fps
    for side, (sh, a, fa) in ARMS.items():
        out_x = 1.0 if side == "Left" else -1.0
        shq = qmul(sq, loc[sh].rotation)
        aq = qmul(shq, loc[a].rotation)
        a0 = norm(aq.rotate_vector(loc[fa].translation))
        da = norm(V(out_x * 0.30, 0.45, -0.85))
        aq2 = qmul(M.quat_find_between_vectors(a0, da), aq)
        faq_tmp = qmul(aq2, loc[fa].rotation)
        hand = side + "Hand"
        ht = unreal.AnimationLibrary.get_bone_pose_for_frame(src, hand, f, False).translation
        f0 = norm(faq_tmp.rotate_vector(ht))
        ph = 2 * math.pi * f / period + (0.0 if side == "Left" else math.pi)
        hit = max(0.0, math.sin(ph)) ** 2
        df = norm(V(-out_x * 0.35, 0.90, 0.10 - 0.45 * hit))
        faq2 = qmul(M.quat_find_between_vectors(f0, df), faq_tmp)
        newq[a] = qmul(shq.inversed(), aq2)
        newq[fa] = qmul(aq2.inversed(), faq2)

    # slight forward lean
    lean = unreal.Quat.IDENTITY
    for n in NAMES:
        P, R, S = out[n]
        P.append(newp[n]); R.append(newq[n]); S.append(loc[n].scale3d)

ctrl.open_bracket("Kane drum sit", False)
for n in NAMES:
    P, R, S = out[n]
    ok = ctrl.set_bone_track_keys(n, P, R, S, False)
    if not ok:
        print("FAILED", n)
ctrl.close_bracket(False)
eal.save_asset(DST)
print("saved", DST, "hip", HIP_H)
# [AI] 끝
