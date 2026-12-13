# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-13, handover 59) "arms sink into the body" (user screenshots: Leon's open-hand question, Eve looking down, Leon
# looking away, Eve's hand on her chest). The retargeted Mixamo motions were made for slimmer bodies than our characters
# with their jackets / hoodie / sweater. Instead of opening a few idles by a fixed angle (cs07_armsout, chapter 57) every
# clip the cutscene uses is checked frame by frame against an ellipse around the torso (per character: clothes included)
# and, where the elbow, forearm, wrist or knuckles are inside it, the upper arm is turned at the shoulder just far enough
# to bring that point out (sideways for a hanging arm, forward for a hand on the chest). The correction is spread over
# neighbouring frames (no popping). Only LeftArm / RightArm change.
# Output: /Game/.../Story/CS07/Clear/<clip>_<L|E|K>; cs07_reunion_place picks the version of the actor that plays it.
# Eve's PressButton also gets a pressing hand (index straight, the rest folded; the source's fingers were bent oddly).
# Leon's clavicles follow the idle (jacket front no longer folds into the T-shirt).
# Re-runnable.
AN = "/Game/BeatBreaker/Characters/Anims/"
C7 = AN + "Story/CS07/"
MX3 = AN + "Story/CS03/"
OUT = C7 + "Clear/"
eal = unreal.EditorAssetLibrary
AP = unreal.AnimPoseExtensions
opt = unreal.AnimPoseEvaluationOptions()
W = unreal.AnimPoseSpaces.WORLD
LOC = unreal.AnimPoseSpaces.LOCAL

# torso ellipse half-axes in cm (lateral, forward) for each test point, clothes included
PROF = {
    # forward: measured from the spine bones + FORWARD_OFFSET, so the front of the clothes is at b + 3 cm
    "L": {"elbow": (19.0, 11.0), "fore": (23.0, 12.5), "wrist": (27.0, 14.0), "knuck": (27.0, 14.0)},   # Leon: leather jacket
    "K": {"elbow": (19.5, 11.5), "fore": (23.5, 13.0), "wrist": (27.5, 14.5), "knuck": (27.5, 14.5)},   # Kane: heavy hoodie
    "E": {"elbow": (19.0, 10.5), "fore": (23.5, 12.0), "wrist": (27.0, 13.5), "knuck": (27.0, 13.5)},   # Eve: loose, thick sweater (sleeves too)
}
CLIPS = {
    "L": [AN + "Retargeted/MM_Idle_Mixamo", MX3 + "MX_L_Talk_AskOneHand", MX3 + "MX_L_Talk_AskTwoHands", MX3 + "MX_L_LookDown",
          MX3 + "MX_K_LookAway", C7 + "MX_L_HardNod"],
    "E": [AN + "Retargeted/MM_Idle_Mixamo", MX3 + "MX_L_LookDown", C7 + "MX_E_Rejected", MX3 + "MX_L_Talk_Explain",
          C7 + "MX_E_NervousLook", MX3 + "MX_L_Talk_AskOneHand", C7 + "MX_E_ThoughtfulNod", C7 + "MX_E_Relieved",
          C7 + "MX_E_Agreeing", AN + "Story/BB_Kane_PressButton", C7 + "MX_E_PointArmBent", C7 + "MX_E_Shrug", C7 + "MX_E_Thinking"],
    "K": [AN + "Retargeted/MM_Idle_Mixamo", MX3 + "MX_K_Angry_Idle", C7 + "MX_K_ThumbBehind", MX3 + "MX_L_Talk_AskOneHand"],
}
# relaxed fingers of the standing idle with the index straight (reference pose): a hand that presses a switch
FINGERS_FROM = {("E", "BB_Kane_PressButton"): (AN + "Retargeted/MM_Idle_Mixamo", 0.5)}
FORWARD_OFFSET = 3.0     # torso centre a little in front of the spine bones
SMOOTH = 4               # frames each side
MAXTURN = 28.0           # deg: crossed arms / a hand at the chin keep their gesture (only eased off the body)


def vec(t):
    return (t.x, t.y, t.z)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    l = math.sqrt(dot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-6 else (0.0, 0.0, 0.0)


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def qt(q):
    return (q.w, q.x, q.y, q.z)


def uq(q):
    return unreal.Quat(q[1], q[2], q[3], q[0])


def q_from_rv(rv):
    ang = math.sqrt(dot(rv, rv))
    if ang < 1e-7:
        return (1.0, 0.0, 0.0, 0.0)
    ax = (rv[0] / ang, rv[1] / ang, rv[2] / ang)
    s = math.sin(ang * 0.5)
    return (math.cos(ang * 0.5), ax[0] * s, ax[1] * s, ax[2] * s)


def rv_from_q(q):
    w = max(-1.0, min(1.0, q[0]))
    if w < 0:
        q = (-q[0], -q[1], -q[2], -q[3])
        w = -w
    ang = 2.0 * math.acos(w)
    s = math.sqrt(max(1e-12, 1.0 - w * w))
    if ang < 1e-7:
        return (0.0, 0.0, 0.0)
    return (q[1] / s * ang, q[2] / s * ang, q[3] / s * ang)


def from_to(v1, v2):
    a, b = norm(v1), norm(v2)
    ax = cross(a, b)
    s = math.sqrt(dot(ax, ax))
    if s < 1e-7:
        return (1.0, 0.0, 0.0, 0.0)
    ang = math.atan2(s, dot(a, b))
    return q_from_rv((ax[0] / s * ang, ax[1] / s * ang, ax[2] / s * ang))


def set_w(p, b, loc, rot):
    t = unreal.Transform()
    t.set_editor_property("translation", loc)
    t.set_editor_property("rotation", rot)
    r = AP.set_bone_pose(p, t, b, W)
    return r if r is not None else p


def pos(p, b):
    return vec(AP.get_bone_pose(p, b, W).translation)


def frame(p):
    hips, sp2 = pos(p, "Hips"), pos(p, "Spine2")
    lat = sub(pos(p, "LeftArm"), pos(p, "RightArm"))
    lat = norm((lat[0], lat[1], 0.0))
    fwd = (-lat[1], lat[0], 0.0)
    if fwd[1] < 0:
        fwd = (-fwd[0], -fwd[1], 0.0)
    return hips, sp2, lat, fwd


def worst(p, side, prof):
    hips, sp2, lat, fwd = frame(p)
    e, w = pos(p, side + "ForeArm"), pos(p, side + "Hand")
    k = pos(p, side + "HandMiddle1")
    pts = [("elbow", e), ("fore", ((e[0] + w[0]) / 2, (e[1] + w[1]) / 2, (e[2] + w[2]) / 2)), ("wrist", w), ("knuck", k)]
    best = None
    for kind, q in pts:
        if q[2] < hips[2] - 28.0 or q[2] > sp2[2] + 12.0:
            continue
        t = max(0.0, min(1.0, (q[2] - hips[2]) / max(sp2[2] - hips[2], 1.0)))
        c = (hips[0] + (sp2[0] - hips[0]) * t + fwd[0] * FORWARD_OFFSET, hips[1] + (sp2[1] - hips[1]) * t + fwd[1] * FORWARD_OFFSET, q[2])
        d = sub(q, c)
        a, b = prof[kind]
        x, y = dot(d, lat), dot(d, fwd)
        r = math.sqrt((x / a) ** 2 + (y / b) ** 2)
        if best is None or r < best[0]:
            best = (r, q, c)
    return best


def turn_arm(p, side, q):
    aw = AP.get_bone_pose(p, side + "Arm", W)
    return set_w(p, side + "Arm", aw.translation, uq(qmul(q, qt(aw.rotation))))


def solve(p, side, prof):
    total = (1.0, 0.0, 0.0, 0.0)
    for _ in range(6):
        wv = worst(p, side, prof)
        if wv is None or wv[0] >= 1.0:
            break
        r, q, c = wv
        d = sub(q, c)
        tgt = (c[0] + d[0] / max(r, 0.15) * 1.03, c[1] + d[1] / max(r, 0.15) * 1.03, q[2])
        if r < 0.15:   # right on the axis: push sideways
            tgt = q
        s = pos(p, side + "Arm")
        rq = from_to(sub(q, s), sub(tgt, s))
        p = turn_arm(p, side, rq)
        total = qmul(rq, total)
    return total


# curl (deg about the finger's local X, + = closing on the right hand) per joint: index straight, the others folded in
PRESS_RELAXED = True     # (handover 60) the folded "pressing hand" still looked odd: an open relaxed hand instead
PRESS_OPEN = 0.45        # 0 = flat reference hand, 1 = the idle's loose curl
PRESS_OPEN_INDEX = 0.2
# (handover 60, 2nd) "not fully open like her left hand": the pressing (right) hand goes past the reference hand's slight
# bind curl to straight fingers (negative = away from the idle's curl), thumb along the hand as on her left (idle)
PRESS_OPEN_RIGHT = -0.3
PRESS_CURL = {"Index": (4.0, 4.0, 2.0), "Middle": (62.0, 75.0, 45.0), "Ring": (66.0, 78.0, 45.0), "Pinky": (70.0, 80.0, 45.0)}


def qslerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        r = tuple(x + (y - x) * t for x, y in zip(a, b))
    else:
        th = math.acos(d)
        s = math.sin(th)
        r = tuple((math.sin((1 - t) * th) * x + math.sin(t * th) * y) / s for x, y in zip(a, b))
    l = math.sqrt(sum(x * x for x in r))
    return tuple(x / l for x in r)


# (handover 60, last) the retargeted finger motion of Eve's clips bends her fingers back (hand at the chin, hands raised) and
# her two hands never look alike: every Eve clip gets one still, relaxed hand on both sides instead - the mesh's own
# (symmetric) reference hand with a light curl toward the idle; thumb halfway to the idle's
SAME_HANDS = {"E": (0.15, 0.5)}


# (handover 60, the cause) Eve's mesh was bound with RIGHT-hand finger bones whose rest axes differ ~136 deg from the shared
# skeleton (Leon's): left hand ~10, Kane ~12, Leon 0 (measured). Any finger rotation authored for the skeleton therefore
# bends her right fingers back. Her fingers now take her own mesh's rest hand (a real right and left hand, mirrored).
EVE_MESH_ACTOR = "Eve_StandIn"
_bind = {}


def mesh_bind(b):
    if not _bind:
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        src = [a for a in eas.get_all_level_actors() if a.get_actor_label() == EVE_MESH_ACTOR][0]
        sk = src.get_component_by_class(unreal.SkeletalMeshComponent)
        mesh = sk.get_editor_property("skeletal_mesh_asset")
        tmp = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, -5000))
        c = tmp.skeletal_mesh_component
        c.set_skinned_asset_and_update(mesh, True)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_CUSTOM_MODE)
        for side in ("Left", "Right"):
            for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
                for j in range(1, 5):
                    n = side + "Hand" + f + str(j)
                    try:
                        _bind[n] = c.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE)
                    except Exception:
                        pass
        tmp.destroy_actor()
    return _bind.get(b)


# (handover 60, the real cause) measured in component space, Eve's mesh has its RIGHT forearm, hand and finger bones rigged
# with axes ~136-153 deg away from the shared skeleton (Leon's mesh = the skeleton's reference; left arm 3-7 deg). Rotations
# authored for the skeleton therefore turn her right hand upside down. Every arm bone of an Eve clip is re-expressed so
# her skin moves like Leon's would: W_eve = W_anim * inverse(W_ref_bind) * W_eve_bind, with her own bone offsets.
# Fingers: the idle's relaxed hand (a real right and left hand once converted).
MESH_FIX = {"E": "Eve_StandIn"}
_bindc = {}


def qconj(q):
    return (q[0], -q[1], -q[2], -q[3])


def eve_bind_all():
    if not _bindc:
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        src = [a for a in eas.get_all_level_actors() if a.get_actor_label() == EVE_MESH_ACTOR][0]
        mesh = src.get_component_by_class(unreal.SkeletalMeshComponent).get_editor_property("skeletal_mesh_asset")
        tmp = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, -5000))
        c = tmp.skeletal_mesh_component
        c.set_skinned_asset_and_update(mesh, True)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_CUSTOM_MODE)
        for side in ("Left", "Right"):
            names = [side + "Arm", side + "ForeArm", side + "Hand"] + [side + "Hand" + f + str(j) for f in ("Thumb", "Index", "Middle", "Ring", "Pinky") for j in range(1, 5)]
            for n in names:
                try:
                    _bindc[n] = (c.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_COMPONENT).rotation,
                                 c.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE).translation)
                except Exception:
                    pass
        tmp.destroy_actor()
    return _bindc


def arm_chain(side, bones):
    ch = [(side + "Arm", side + "Shoulder"), (side + "ForeArm", side + "Arm"), (side + "Hand", side + "ForeArm")]
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        for j in range(1, 5):
            n = side + "Hand" + f + str(j)
            if n in bones:
                ch.append((n, side + "Hand" if j == 1 else side + "Hand" + f + str(j - 1)))
    return ch


def mesh_fix(p, fingerpose, bones, refpose):
    bind = eve_bind_all()
    for side in ("Left", "Right"):
        ch = [x for x in arm_chain(side, bones) if x[0] in bind]
        if fingerpose is not None:
            for b, par in ch[3:]:
                r = AP.set_bone_pose(p, AP.get_bone_pose(fingerpose, b, LOC), b, LOC)
                p = r if r is not None else p
        wp = {b: qt(AP.get_bone_pose(p, b, W).rotation) for b, par in ch}
        wn = {}
        for b, par in ch:
            wl = qt(AP.get_bone_pose(refpose, b, W).rotation)
            we = qt(bind[b][0])
            wn[b] = qmul(qmul(wp[b], qconj(wl)), we)
            parw = wn[par] if par in wn else qt(AP.get_bone_pose(p, par, W).rotation)
            t = unreal.Transform()
            t.set_editor_property("translation", bind[b][1])
            t.set_editor_property("rotation", uq(qmul(qconj(parw), wn[b])))
            r = AP.set_bone_pose(p, t, b, LOC)
            p = r if r is not None else p
    return p


def same_finger(b, refpose, idlepose, k_fingers, k_thumb):
    t = mesh_bind(b)
    if t is not None:
        return t
    lt = AP.get_bone_pose(refpose, b, LOC)
    k = k_thumb if "Thumb" in b else k_fingers
    q = qslerp(qt(lt.rotation), qt(AP.get_bone_pose(idlepose, b, LOC).rotation), k)
    lt.set_editor_property("rotation", uq(q))
    return lt


def press_finger(b, refpose, idlepose):
    if PRESS_RELAXED and b.startswith("Right"):
        if "Thumb" in b:
            return AP.get_bone_pose(idlepose, b, LOC)
        lt = AP.get_bone_pose(refpose, b, LOC)
        if True:
            q = qslerp(qt(lt.rotation), qt(AP.get_bone_pose(idlepose, b, LOC).rotation), PRESS_OPEN_RIGHT)
            lt.set_editor_property("rotation", uq(q))
        return lt
    if PRESS_RELAXED and "Thumb" not in b:
        # an open, relaxed hand touching the panel: between the flat reference hand and the idle's loose curl (index straighter)
        lt = AP.get_bone_pose(refpose, b, LOC)
        k = PRESS_OPEN_INDEX if "Index" in b else PRESS_OPEN
        q = qslerp(qt(lt.rotation), qt(AP.get_bone_pose(idlepose, b, LOC).rotation), k)
        lt.set_editor_property("rotation", uq(q))
        return lt
    if "Thumb" in b:
        return AP.get_bone_pose(idlepose, b, LOC)
    lt = AP.get_bone_pose(refpose, b, LOC)
    for fname, curl in PRESS_CURL.items():
        if "Hand" + fname in b:
            j = int(b[-1]) - 1
            if 0 <= j < 3:
                sign = 1.0 if b.startswith("Right") else -1.0
                r = lt.rotation.rotator()
                r = unreal.Rotator(roll=r.roll + sign * curl[j], pitch=r.pitch, yaw=r.yaw)
                lt.set_editor_property("rotation", r.quaternion())
    return lt


# Leon: when the clavicles roll forward the jacket front folds into the T-shirt (white patches through the jacket, user
# screenshot 3): his clavicles follow the standing idle instead, the upper arms keep pointing where the motion has them
RELAX = {"L": ["LeftShoulder", "RightShoulder"]}
IDLE_CLIP = AN + "Retargeted/MM_Idle_Mixamo"


def eval_pose(src, t, code):
    p = AP.get_anim_pose_at_time(src, t, opt)
    rb = RELAX.get(code)
    if not rb:
        return p
    idle = unreal.load_asset(IDLE_CLIP)
    ip = AP.get_anim_pose_at_time(idle, t % idle.get_play_length(), opt)
    arms = {s: AP.get_bone_pose(p, s + "Arm", W).rotation for s in ("Left", "Right")}
    for b in rb:
        r = AP.set_bone_pose(p, AP.get_bone_pose(ip, b, LOC), b, LOC)
        p = r if r is not None else p
    for s in ("Left", "Right"):
        p = set_w(p, s + "Arm", AP.get_bone_pose(p, s + "Arm", W).translation, arms[s])
    return p


def bake(src_path, code):
    src = unreal.load_asset(src_path)
    name = src.get_name()
    dst = OUT + name + "_" + code
    # re-run: change the existing copy in place (deleting it would cut the cutscene's references to it)
    a = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(src_path, dst)
    if a is None:
        a = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name + "_" + code, OUT.rstrip("/"), src)
    if a is None:
        raise RuntimeError("could not duplicate " + src_path)
    prof = PROF[code]
    nk = unreal.AnimationLibrary.get_num_keys(src)
    L = src.get_play_length()
    times = [L * i / max(nk - 1, 1) for i in range(nk)]
    rvs = {"Left": [], "Right": []}
    before = {"Left": 9.0, "Right": 9.0}
    for t in times:
        p = eval_pose(src, t, code)
        for side in ("Left", "Right"):
            wv = worst(p, side, prof)
            if wv:
                before[side] = min(before[side], wv[0])
            rv = rv_from_q(solve(p, side, prof))
            ang = math.degrees(math.sqrt(dot(rv, rv)))
            if ang > MAXTURN:
                rv = tuple(x * MAXTURN / ang for x in rv)
            rvs[side].append(rv)
    # spread: the strongest correction nearby, then averaged (never less than needed at a peak, no popping)
    sm = {}
    for side in ("Left", "Right"):
        r = rvs[side]
        n = len(r)
        dil = [max(r[max(0, i - SMOOTH):i + SMOOTH + 1], key=lambda v: dot(v, v)) for i in range(n)]
        sm[side] = []
        for i in range(n):
            win = dil[max(0, i - SMOOTH):i + SMOOTH + 1]
            sm[side].append(tuple(sum(v[j] for v in win) / len(win) for j in range(3)))
    fsrc = FINGERS_FROM.get((code, name))
    same = SAME_HANDS.get(code)
    if same:
        fsrc = (IDLE_CLIP, 0.5)
    fpose = AP.get_anim_pose_at_time(unreal.load_asset(fsrc[0]), fsrc[1], opt) if fsrc else None
    skel = src.get_editor_property("skeleton")
    bones = [str(b) for b in AP.get_bone_names(AP.get_reference_pose(skel))]
    fbones = [b for b in bones if ("HandIndex" in b or "HandMiddle" in b or "HandRing" in b or "HandPinky" in b or "HandThumb" in b)] if fpose else []
    refpose = AP.get_reference_pose(skel)
    tracks = ["LeftArm", "RightArm"] + RELAX.get(code, []) + fbones
    mfix = code in MESH_FIX
    if mfix:
        tracks = ["LeftArm", "RightArm", "LeftForeArm", "RightForeArm", "LeftHand", "RightHand"] + fbones
    keys = {b: ([], [], []) for b in tracks}
    after = {"Left": 9.0, "Right": 9.0}
    maxdeg = 0.0
    for i, t in enumerate(times):
        p = eval_pose(src, t, code)
        for side in ("Left", "Right"):
            rv = sm[side][i]
            maxdeg = max(maxdeg, math.degrees(math.sqrt(dot(rv, rv))))
            p = turn_arm(p, side, q_from_rv(rv))
            wv = worst(p, side, prof)
            if wv:
                after[side] = min(after[side], wv[0])
        if mfix:
            p = mesh_fix(p, fpose, bones, refpose)
        for b in tracks:
            if mfix:
                lt = AP.get_bone_pose(p, b, LOC)
            elif b in fbones:
                lt = same_finger(b, refpose, fpose, same[0], same[1]) if same else press_finger(b, refpose, fpose)
            else:
                lt = AP.get_bone_pose(p, b, LOC)
            keys[b][0].append(lt.translation)
            keys[b][1].append(lt.rotation)
            keys[b][2].append(unreal.Vector(1, 1, 1))
    ctrl = a.get_editor_property("controller")
    ctrl.open_bracket(unreal.Text("clearance"), False)
    for b in tracks:
        ctrl.set_bone_track_keys(b, keys[b][0], keys[b][1], keys[b][2], False)
    ctrl.close_bracket(False)
    eal.save_loaded_asset(a, False)
    print("%-32s %s  worst r  L %.2f -> %.2f   R %.2f -> %.2f   max turn %.1f deg%s" % (
        name, code, before["Left"], after["Left"], before["Right"], after["Right"], maxdeg, "  +fingers" if fpose else ""))


if not eal.does_directory_exist(OUT):
    eal.make_directory(OUT)
for code, lst in CLIPS.items():
    for pth in lst:
        bake(pth, code)
# [AI] 끝
