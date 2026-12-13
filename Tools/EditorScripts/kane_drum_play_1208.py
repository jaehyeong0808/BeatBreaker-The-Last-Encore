# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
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
HIP_H = float("__HIP__") if "__HIP__"[0] != "_" else 51.5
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
NAMES = ["Hips"] + SPINE + sum(LEGS.values(), []) + sum(ARMS.values(), []) + ["LeftHand", "RightHand"]
out = {n: ([], [], []) for n in NAMES}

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

    sq = hq
    for n in SPINE:
        sq = qmul(sq, loc[n].rotation)
    for side, (sh, a, fa) in ARMS.items():
        out_x = 1.0 if side == "Left" else -1.0
        hit = stroke(t, SNARE if side == "Left" else HAT)
        shq = qmul(sq, loc[sh].rotation)
        aq = qmul(shq, loc[a].rotation)
        a0 = norm(aq.rotate_vector(loc[fa].translation))
        # upper arm: down and a little forward; lifts slightly with the stick (elbow follows the stroke)
        da = norm(V(out_x * 0.32, 0.40 + 0.08 * (1.0 - hit), -0.85))
        aq2 = qmul(M.quat_find_between_vectors(a0, da), aq)
        faq_tmp = qmul(aq2, loc[fa].rotation)
        hand = side + "Hand"
        ht = loc[hand].translation
        f0 = norm(faq_tmp.rotate_vector(ht))
        if side == "Left":      # snare: in front, low
            df = norm(V(-out_x * 0.30, 0.90, 0.30 - 0.80 * hit))
        else:                   # hi-hat: crosses a little toward the middle, higher
            df = norm(V(-out_x * 0.45, 0.85, 0.40 - 0.70 * hit))
        faq2 = qmul(M.quat_find_between_vectors(f0, df), faq_tmp)
        newq[a] = qmul(shq.inversed(), aq2)
        newq[fa] = qmul(aq2.inversed(), faq2)
        # wrist: flicks down into the hit (about the hand's local X axis)
        hq_l = loc[hand].rotation
        fa_ = math.radians(-25.0 * hit + 10.0 * (1.0 - hit))
        flick = unreal.Quat(math.sin(fa_ * 0.5), 0.0, 0.0, math.cos(fa_ * 0.5))
        newq[hand] = qmul(hq_l, flick)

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
