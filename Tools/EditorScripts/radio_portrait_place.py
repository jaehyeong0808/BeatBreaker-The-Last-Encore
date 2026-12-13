# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-12) Radio call portrait for Kane (feedback: "왼쪽에 케인의 모습, 실제 무전기를 입에 대고 무전하는 것처럼").
# Comms-window style: the HUD shows a live picture of the caller on the left while the player keeps walking.
#  1. Two loops built from MM_Idle_Mixamo with a two-bone IK right arm:
#       BB_Kane_RadioTalk   - radio at the mouth, small head movements while talking
#       BB_Kane_RadioListen - radio lowered in front of the chest, head a little tilted, listening
#  2. A small set under the map (z -3000, away from Eve's live studio): Kane stand-in, radio prop in his right hand,
#     backstage-like backdrop, key / rim / fill lights, and a BBRadioPortrait that films it during calls.
#  3. Trig_Radio1: Leon's answer becomes a radio line too (Kane stays on screen, listening; radio clicks between them).

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
M = unreal.MathLibrary
AN = "/Game/BeatBreaker/Characters/Anims/"
SRC = AN + "Retargeted/MM_Idle_Mixamo"
src = unreal.load_asset(SRC)
nkeys = unreal.AnimationLibrary.get_num_keys(src)
FPS = 30.0
LEN = (nkeys - 1) / FPS

def V(x, y, z): return unreal.Vector(x, y, z)
def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)
def sub(a, b): return V(a.x - b.x, a.y - b.y, a.z - b.z)
def mul(a, s): return V(a.x * s, a.y * s, a.z * s)
def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
def norm(v):
    l = math.sqrt(dot(v, v)) or 1.0
    return mul(v, 1.0 / l)
def qmul(a, b): return M.multiply_quat_quat(a, b)
def _aa(axis, deg):
    a = norm(axis); h = math.radians(deg) * 0.5; s = math.sin(h)
    return (a.x * s, a.y * s, a.z * s, math.cos(h))

# mesh space: +Y forward, +X = Kane's LEFT, so his right is -X
FWD, UP, RIGHT = V(0, 1, 0), V(0, 0, 1), V(-1, 0, 0)
SPINE = ["spine", "spine1", "spine2"]
ARM = ["rightshoulder", "rightarm", "rightforearm"]
FINGERS = [["righthand" + fn + str(i) for i in (1, 2, 3)] for fn in ("index", "middle", "ring", "pinky")]
CURL = (62.0, 85.0, 55.0)                       # per joint: a loose fist around the radio
NAMES = ["hips"] + SPINE + ["neck", "head"] + ARM + ["righthand"] + sum(FINGERS, []) + ["righthandthumb1", "righthandthumb2"]

def noise(t, f, ph):
    """smooth loopable wobble in [-1, 1] (integer cycles over the clip)"""
    k = max(1, round(f * LEN))
    return math.sin(2 * math.pi * k * t / LEN + ph)

def ortho(v, axis):
    return norm(sub(v, mul(axis, dot(v, axis))))

# hand-local axes from the reference frame 0: f = wrist -> middle knuckle, t = toward the index (thumb side),
# n = palm side (the relaxed idle fingers bend toward it)
_p = lambda n: unreal.AnimationLibrary.get_bone_pose_for_frame(src, n, 0, False)
F_L = norm(_p("righthandmiddle1").translation)
T_L = ortho(sub(_p("righthandindex1").translation, _p("righthandmiddle1").translation), F_L)
_tip = add(add(_p("righthandmiddle1").translation, _p("righthandmiddle1").rotation.rotate_vector(_p("righthandmiddle2").translation)),
           qmul(_p("righthandmiddle1").rotation, _p("righthandmiddle2").rotation).rotate_vector(_p("righthandmiddle3").translation))
N_L = ortho(sub(_tip, _p("righthandmiddle1").translation), F_L)
if dot(N_L, N_L) < 0.5:
    N_L = norm(M.cross_vector_vector(F_L, T_L))
BEND_L = norm(M.cross_vector_vector(F_L, N_L))       # rotating f about this moves it toward the palm
# grip centre in hand space (inside the curled fingers) and the radio frame (long axis along the thumb side)
GRIP_L = add(mul(F_L, 7.5), mul(N_L, 2.5))
print("hand axes f", F_L, "t", T_L, "n", N_L)

def hand_rotation(f_des, t_des):
    """component-space hand rotation taking the hand's f / t axes onto f_des / t_des"""
    q1 = M.quat_find_between_vectors(F_L, f_des)
    t1 = ortho(q1.rotate_vector(T_L), f_des)
    q2 = M.quat_find_between_vectors(t1, ortho(t_des, f_des))
    return qmul(q2, q1)

def cross(a, b): return M.cross_vector_vector(a, b)
_FSIGN = 1.0 if dot(cross(N_L, T_L), F_L) > 0 else -1.0
def hand_rotation_nt(n_des, t_des):
    """(v2) hand rotation from the palm normal and the thumb axis: n_des = where the palm (and the radio's front) faces"""
    t = norm(t_des); n = ortho(n_des, t)
    return hand_rotation(mul(cross(n, t), _FSIGN), t)

# (2026-12-12 v2) the radio sits in the palm: its back against the palm, its front (grille + screen) facing +N,
# its long axis along the thumb (T). The fist holds the LOWER part; the grille is 6 cm above the grip centre.
GRILLE_UP = 6.0

def build(dst, mode):
    seq = unreal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(SRC, dst)
    out = {n: ([], [], []) for n in NAMES}
    for f in range(nkeys):
        t = f / FPS
        loc = {n: unreal.AnimationLibrary.get_bone_pose_for_frame(src, n, f, False) for n in NAMES}
        newq = {n: loc[n].rotation for n in NAMES}
        if mode == "talk":
            nod = 2.2 * noise(t, 1.9, 0.0) + 1.2 * noise(t, 3.7, 1.3)
            turn = 1.5 * noise(t, 0.6, 2.0)
            tilt = 0.0
        else:
            nod = 4.0 + 0.8 * noise(t, 0.4, 0.5)      # chin down a little, listening
            turn = 6.0 + 1.0 * noise(t, 0.3, 1.0)     # head turned a little toward the radio (his right)
            tilt = 5.0
        hp, hq = loc["hips"].translation, loc["hips"].rotation
        sp, sq = hp, hq
        for n in SPINE:
            sp = add(sp, sq.rotate_vector(loc[n].translation)); sq = qmul(sq, loc[n].rotation)
        npos = add(sp, sq.rotate_vector(loc["neck"].translation)); nq = qmul(sq, loc["neck"].rotation)
        headq_cs = qmul(nq, loc["head"].rotation)
        extra = qmul(unreal.Quat(*_aa(UP, -turn)), qmul(unreal.Quat(*_aa(RIGHT, -nod)), unreal.Quat(*_aa(FWD, tilt))))
        newq["head"] = qmul(nq.inversed(), qmul(extra, headq_cs))
        hpos = add(npos, nq.rotate_vector(loc["head"].translation))
        mouth = add(add(hpos, mul(FWD, 10.0)), mul(UP, 2.0))
        if mode == "talk":
            # (v2) like a real walkie-talkie: grille a hand's width in front of the mouth and a little to his right,
            # the radio upright with its top leaning out to the right (the stubby antenna passes beside the eye, not
            # across the face), the front facing the mouth, the fist below it at chin height clear of the chin
            gr = add(add(add(mouth, mul(RIGHT, 5.5)), mul(FWD, 8.0 + 0.25 * nod)), mul(UP, -1.0 - 0.25 * nod))
            t_des = norm(add(add(UP, mul(RIGHT, 0.33)), mul(FWD, 0.12)))
            n_des = sub(mouth, gr)
        else:
            # (v2) lowered in front of the chest, well clear of the hoodie (chest surface ~20 cm in front of spine2),
            # tilted back so the front faces up toward his face
            # (v2b) just lowered from the mouth to the upper chest, in front of the right collarbone, the head tilted
            # toward it: stays in the portrait frame and ~10 cm clear of the hoodie
            sway = 0.6 * noise(t, 0.4, 0.2)
            gr = add(add(add(mouth, mul(RIGHT, 9.0)), mul(FWD, 15.0)), mul(UP, -19.0 + sway))
            t_des = norm(add(add(UP, mul(FWD, 0.35)), mul(RIGHT, 0.2)))
            n_des = sub(hpos, gr)
        Gh = hand_rotation_nt(n_des, t_des)
        grip = sub(gr, mul(norm(t_des), GRILLE_UP))
        wrist = sub(grip, Gh.rotate_vector(GRIP_L))
        # ---- two-bone IK to the wrist point
        shq = qmul(sq, loc["rightshoulder"].rotation); shp = add(sp, sq.rotate_vector(loc["rightshoulder"].translation))
        aq = qmul(shq, loc["rightarm"].rotation); S0 = add(shp, shq.rotate_vector(loc["rightarm"].translation))
        la = loc["rightforearm"].translation.length(); lb = loc["righthand"].translation.length()
        dv = sub(wrist, S0); d = max(abs(la - lb) + 1.0, min(la + lb - 0.5, dv.length()))
        u = norm(dv)
        pole = V(-0.8, -0.35, -1.0)        # elbow out to his right and down
        v = norm(sub(pole, mul(u, dot(pole, u))))
        x = (la * la - lb * lb + d * d) / (2.0 * d); y = math.sqrt(max(0.0, la * la - x * x))
        E = add(S0, add(mul(u, x), mul(v, y)))
        Hs = add(S0, mul(u, d))
        a0 = norm(aq.rotate_vector(loc["rightforearm"].translation))
        aq2 = qmul(M.quat_find_between_vectors(a0, norm(sub(E, S0))), aq)
        faq_tmp = qmul(aq2, loc["rightforearm"].rotation)
        f0 = norm(faq_tmp.rotate_vector(loc["righthand"].translation))
        faq2 = qmul(M.quat_find_between_vectors(f0, norm(sub(Hs, E))), faq_tmp)
        newq["rightshoulder"] = loc["rightshoulder"].rotation
        newq["rightarm"] = qmul(shq.inversed(), aq2)
        newq["rightforearm"] = qmul(aq2.inversed(), faq2)
        newq["righthand"] = qmul(faq2.inversed(), Gh)
        # ---- fingers curl around the radio (local rotation about the bend axis seen from each parent)
        for chain in FINGERS:
            pg = unreal.Quat(0.0, 0.0, 0.0, 1.0)      # parent global in HAND space (the hand frame = identity)
            for k, b in enumerate(chain):
                ax = pg.inversed().rotate_vector(BEND_L)
                newq[b] = qmul(unreal.Quat(*_aa(ax, CURL[k])), loc[b].rotation)
                pg = qmul(pg, loc[b].rotation)
        # (v2) thumb along the radio's side, pointing up it (it stuck out toward his face)
        th_dir = norm(loc["righthandthumb1"].rotation.rotate_vector(loc["righthandthumb2"].translation))
        th_want = norm(add(add(mul(T_L, 0.85), mul(N_L, 0.35)), mul(F_L, 0.25)))
        newq["righthandthumb1"] = qmul(M.quat_find_between_vectors(th_dir, th_want), loc["righthandthumb1"].rotation)
        if f == 0:
            print(mode, "reach %.0f of %.0f" % (dv.length(), la + lb))
        for n in NAMES:
            P, R, S = out[n]
            P.append(loc[n].translation); R.append(newq[n]); S.append(loc[n].scale3d)
    ctrl = seq.controller
    ctrl.open_bracket("radio " + mode, False)
    for n in NAMES:
        P, R, S = out[n]
        if not ctrl.set_bone_track_keys(n, P, R, S, False):
            print("FAILED", n)
    ctrl.close_bracket(False)
    eal.save_asset(dst)
    return seq

TALK = build(AN + "Story/BB_Kane_RadioTalk", "talk")
LISTEN = build(AN + "Story/BB_Kane_RadioListen", "listen")

# ---------------- the set ----------------
FOLDER = "Story/RadioPortrait"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("RadioCall_"):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

BASE = V(12136.0, 1552.0, -3000.0)          # Kane stands here, facing +Y (actor yaw 0)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")
EMIS = unreal.load_asset("/Game/BeatBreaker/Materials/M_BB_EmissiveColor")
STEEL = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel")

def emissive_mi(name, rgb):
    path = "/Game/BeatBreaker/Story/" + name
    mi = unreal.load_asset(path)
    if mi is None:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/BeatBreaker/Story", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, EMIS)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*rgb))
    eal.save_loaded_asset(mi)
    return mi

def mesh_actor(label, mesh, loc, size, mat, rot=None):
    a = spawn(unreal.StaticMeshActor, label, loc, rot)
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(mesh)
    c.set_material(0, mat)
    a.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a.set_actor_enable_collision(False)
    return a

shown = []
# Kane
src_k = A["Kane_StandIn"].skeletal_mesh_component
fig = spawn(unreal.SkeletalMeshActor, "RadioCall_Kane", BASE)
fm = fig.skeletal_mesh_component
fm.set_skeletal_mesh_asset(src_k.skeletal_mesh_asset)
for i, m in enumerate(src_k.get_materials()):
    fm.set_material(i, m)
fm.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
ad = fm.get_editor_property("animation_data"); ad.set_editor_property("anim_to_play", TALK); ad.set_editor_property("saved_looping", True)
ad.set_editor_property("saved_playing", True); fm.set_editor_property("animation_data", ad)
fm.set_editor_property("visible_in_ray_tracing", False)
fig.set_actor_enable_collision(False)
# only the scene capture sees it: without this the pose froze (OnlyTickPoseWhenRendered); same for Eve's live studio
for _sk in (fm, A["Studio_Eve"].skeletal_mesh_component):
    _sk.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
shown.append(fig)

# radio in his right hand, defined in the HAND BONE's own frame: gripped in the curled fingers, long axis along the
# thumb side (so it stands up when he holds it to his mouth), screen facing out (away from his face, to the camera)
R_Z = T_L
R_Y = ortho(N_L, R_Z)          # (v2) front faces out of the palm (its back rests in the palm)
radio_rot = M.make_rot_from_yz(R_Y, R_Z)
MI_SCREEN = emissive_mi("MI_Radio_Screen", (0.4, 2.2, 0.8, 1.0))
MI_LED = emissive_mi("MI_Radio_Led", (5.0, 0.2, 0.1, 1.0))
def radio_part(label, mesh, local, size, mat):
    """local = offset in the radio's frame (y = screen side, z = up the radio), from the grip centre"""
    center = add(GRIP_L, radio_rot.quaternion().rotate_vector(V(*local)))
    rel = unreal.Transform(center, radio_rot, V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a = mesh_actor("RadioCall_" + label, mesh, BASE, size, mat)
    a.attach_to_component(fm, "righthand", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
    a.set_actor_relative_transform(rel, False, False)
    shown.append(a)
    return a
# (v2) the fist holds the lower part (z -2.5..4); grille above the fingers at the mouth, screen above it, stubby antenna
radio_part("RadioBody", CUBE, (0.0, 0.0, 5.0), (6.0, 3.4, 15.0), STEEL)
radio_part("RadioGrille", CUBE, (0.0, 1.75, GRILLE_UP), (4.4, 0.3, 3.6), STEEL)
radio_part("RadioScreen", CUBE, (0.0, 1.75, 10.2), (4.0, 0.3, 2.2), MI_SCREEN)
radio_part("RadioAntenna", CYL, (1.7, -0.5, 15.5), (1.4, 1.4, 6.0), STEEL)
radio_part("RadioLed", CUBE, (-1.7, 0.0, 12.8), (1.0, 1.0, 0.6), MI_LED)

# backdrop: a dark backstage wall with a couple of lit strips (soft, out of focus at this distance)
MI_STRIP_C = emissive_mi("MI_Radio_StripCyan", (0.15, 0.7, 1.4, 1.0))
MI_STRIP_A = emissive_mi("MI_Radio_StripAmber", (1.6, 0.6, 0.12, 1.0))
shown.append(mesh_actor("RadioCall_Wall", CUBE, add(BASE, V(0, -170, 150)), (600, 10, 400), STEEL))
shown.append(mesh_actor("RadioCall_StripC", CUBE, add(BASE, V(-60, -160, 205)), (260, 2, 3), MI_STRIP_C))
shown.append(mesh_actor("RadioCall_StripA", CUBE, add(BASE, V(95, -160, 150)), (14, 2, 30), MI_STRIP_A))
shown.append(mesh_actor("RadioCall_Truss", CUBE, add(BASE, V(-120, -120, 120)), (8, 8, 260), STEEL))

def light(label, off, rgb, cd, radius):
    a = spawn(unreal.PointLight, label, add(BASE, V(*off)))
    lc = a.point_light_component
    lc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    lc.set_cast_shadows(False)
    return a
light("RadioCall_Key", (-90, 140, 210), (255, 226, 200), 160.0, 500.0)
light("RadioCall_Rim", (90, -80, 220), (150, 90, 255), 260.0, 420.0)
light("RadioCall_Fill", (60, 120, 110), (110, 150, 255), 40.0, 400.0)

# camera: in front, a little to his LEFT (v2: the radio is at his right cheek, so the face stays clear), head and shoulders
eye = add(BASE, V(30.0, 180.0, 165.0))
look = add(BASE, V(-3.0, 0.0, 155.0))
cam_rot = M.find_look_at_rotation(eye, look)
por = spawn(unreal.BBRadioPortrait, "RadioCall_Portrait_Kane", eye, cam_rot)
por.set_editor_property("speaker", "케인")
por.set_editor_property("show_only", shown)
por.set_editor_property("figure", fig)
por.set_editor_property("talk_anim", TALK)
por.set_editor_property("listen_anim", LISTEN)
por.set_editor_property("capture_fov", 21.0)   # horizontal, on a 400x480 portrait: head and chest
por.set_editor_property("capture_exposure", 6.0)
por.set_editor_property("resolution", unreal.IntPoint(400, 480))

# ---------------- Leon's answer in Trig_Radio1 becomes a radio line ----------------
trig = A["Trig_Radio1"]
lines = list(trig.get_editor_property("lines"))
for l in lines:
    if l.get_editor_property("speaker") == "리온":
        l.set_editor_property("style", unreal.BBLineStyle.RADIO)
trig.set_editor_property("lines", lines)

# the monitor goes back to "off" after the live link (BBLiveMonitor::SwitchOff clears the feed)
mon = A["LiveMonitor_Eve"]
mon.set_editor_property("show_when_ended", [])   # the cover was already hidden in the level: "off" = the feed cleared to black, as before the link

les.save_current_level()
print("radio portrait set:", len(shown), "filmed actors; Trig_Radio1 lines", [str(l.get_editor_property("style")) for l in lines])
# [AI] 끝
