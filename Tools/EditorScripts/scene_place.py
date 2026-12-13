# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# BeatBreaker cutscene pass (2026-12-04), L_E_Backstage. Re-runnable: rebuilds the "Scene4" outliner folder, edits lines in place.
#  1. Flashback set on the main stage (the night of the accident): Leon / Kane / Eve figures + red warning lights, tagged BBFlashback
#     (hidden in game, shown only while a flashback line plays) and four sepia cameras. Present-day stand-ins: BBHideInFlashback.
#  2. Flashback lines: archive terminal, Kane defeated, restored record, record replay.
#  3. Reunion on the main stage: Leon stands at TP_RionReunion, per-line cameras (Eve was never in view before), gestures.
#  4. Eve's live link on a real monitor (BBLiveMonitor) with a hidden studio set under the map, plus per-line cameras.
import unreal, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
FOLDER = "Scene4"
V = unreal.Vector
R = lambda yaw=0.0, pitch=0.0, roll=0.0: unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)

les.set_current_level_by_name("L_E_Backstage")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def find(label):
    a = acts.get(label)
    if not a:
        raise RuntimeError("missing actor " + label)
    return a


assets = {}
for p in eal.list_assets("/Game/BeatBreaker", recursive=True, include_folder=False):
    assets.setdefault(p.split(".")[-1], p)


def asset(name):
    if name not in assets:
        raise RuntimeError("missing asset " + name)
    return unreal.load_asset(assets[name])


def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def aim(frm, to):
    d = to - frm
    return R(math.degrees(math.atan2(d.y, d.x)), math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))))


def cam(label, loc, target, fov=40.0, sepia=False):
    c = spawn(unreal.CameraActor, label, loc, aim(loc, target))
    cc = c.get_component_by_class(unreal.CameraComponent)
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    if sepia:
        pp = cc.get_editor_property("post_process_settings")
        for k, v in (("color_saturation", unreal.Vector4(0.28, 0.28, 0.28, 1.0)),
                     ("color_gain", unreal.Vector4(1.12, 0.96, 0.74, 1.0)),
                     ("color_contrast", unreal.Vector4(1.12, 1.12, 1.12, 1.0)),
                     ("film_grain_intensity", 0.55),
                     ("vignette_intensity", 0.85),
                     ("scene_fringe_intensity", 2.2),
                     ("bloom_intensity", 1.2)):
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, v)
        cc.set_editor_property("post_process_settings", pp)
        cc.set_editor_property("post_process_blend_weight", 1.0)
    return c


def unit(v):
    l = math.hypot(v.x, v.y)
    return V(v.x / l, v.y / l, 0) if l > 1e-3 else V(1, 0, 0)


def right_of(f):
    return V(-f.y, f.x, 0)


def figure(label, mesh, loc, facing_yaw, anim_name, tags, hidden=True):
    a = spawn(unreal.SkeletalMeshActor, label, loc, R(facing_yaw - 90.0))
    sk = a.get_component_by_class(unreal.SkeletalMeshComponent)
    sk.set_editor_property("skeletal_mesh_asset", asset(mesh))
    sk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    d = unreal.SingleAnimationPlayData()
    d.set_editor_property("anim_to_play", asset(anim_name))
    d.set_editor_property("saved_looping", True)
    d.set_editor_property("saved_playing", True)
    sk.set_editor_property("animation_data", d)
    a.tags = tags
    if hidden:
        a.set_actor_hidden_in_game(True)
    return a


def point_light(label, loc, rgb, cd, radius, tags=(), hidden=False):
    a = spawn(unreal.PointLight, label, loc)
    lc = a.get_component_by_class(unreal.PointLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    a.tags = list(tags)
    if hidden:
        a.set_actor_hidden_in_game(True)
    return a


def ensure_mi(name, parent, scalars=None, color=None):
    path = "/Game/BeatBreaker/Story/" + name
    if eal.does_asset_exist(path):
        mi = unreal.load_asset(path)
    else:
        mi = at.create_asset(name, "/Game/BeatBreaker/Story", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, unreal.load_asset(parent))
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    if color:
        mel.set_material_instance_vector_parameter_value(mi, "Color", color)
    eal.save_loaded_asset(mi)
    return mi


def set_lines(actor, edits):
    """edits: {index: dict(shot=, blend=, flashback=, player_view=, anim_actor=, anim=, face=)}"""
    lines = list(actor.get_editor_property("lines"))
    for i, e in edits.items():
        l = lines[i]
        l.set_editor_property("shot", e.get("shot"))
        l.set_editor_property("shot_blend", e.get("blend", 0.0))
        l.set_editor_property("flashback", e.get("flashback", False))
        l.set_editor_property("player_view", e.get("player_view", False))
        l.set_editor_property("anim_actor", e.get("anim_actor"))
        l.set_editor_property("anim", e.get("anim"))
        l.set_editor_property("face_target", e.get("face"))
        lines[i] = l
    actor.set_editor_property("lines", lines)


# ============ 1. flashback set ============
FLOOR = 117.0
FB = ["BBFlashback"]
k_loc, l_loc, e_loc = V(11020, -240, FLOOR), V(11300, 60, FLOOR), V(11080, 440, FLOOR)
k_face = math.degrees(math.atan2(l_loc.y - k_loc.y, l_loc.x - k_loc.x))
l_face = math.degrees(math.atan2(k_loc.y - l_loc.y, k_loc.x - l_loc.x))
figure("FB_Leon", "leon", l_loc, l_face, "TalkGesture_Dramatic01_Mixamo", FB)
figure("FB_Kane", "kane", k_loc, k_face, "TalkGesture_Dramatic02_Mixamo", FB)
figure("FB_Eve", "eve", e_loc, -62.0, "Standing_Idle_Mixamo", FB)
point_light("FB_Warn_1", V(11180, -260, FLOOR + 380), (255, 30, 18), 260.0, 1300.0, FB, True)
point_light("FB_Warn_2", V(11360, 300, FLOOR + 420), (255, 45, 20), 220.0, 1300.0, FB, True)
point_light("FB_Warn_3", V(10850, 40, FLOOR + 520), (255, 70, 30), 180.0, 1500.0, FB, True)
point_light("FB_Key", V(10900, -150, FLOOR + 300), (255, 214, 170), 60.0, 1200.0, FB, True)

kf = unit(l_loc - k_loc)
fb_kane = cam("FBCam_Kane", k_loc + kf * 210 + right_of(kf) * 70 + V(0, 0, 168), k_loc + V(0, 0, 150), 36.0, True)
lk = unit(k_loc - l_loc)
fb_leon = cam("FBCam_Leon", l_loc + lk * 220 - right_of(lk) * 70 + V(0, 0, 170), l_loc + V(0, 0, 145), 36.0, True)
fb_wide = cam("FBCam_Wide", V(10300, -380, FLOOR + 430), V(11180, 20, FLOOR + 90), 52.0, True)
fb_three = cam("FBCam_Three", V(10860, -820, FLOOR + 200), V(11180, 80, FLOOR + 120), 50.0, True)

for lab in ("Kane_StandIn", "Eve_StandIn"):
    a = find(lab)
    tags = [str(t) for t in a.tags]
    if "BBHideInFlashback" not in tags:
        a.tags = tags + ["BBHideInFlashback"]

# ============ 2. flashback lines ============
F = lambda shot: dict(shot=shot, flashback=True, blend=0.0)
BACK = dict(player_view=True, blend=0.0)
set_lines(find("Spot_ArchiveTerminal"), {4: F(fb_kane), 5: F(fb_leon), 6: F(fb_wide), 7: BACK, 10: F(fb_three)})
set_lines(find("Act_KaneDefeated"), {2: F(fb_kane), 3: BACK})
set_lines(find("Spot_RestoredRecord"), {0: F(fb_kane), 1: BACK})
set_lines(find("Act_RecordReplay"), {3: F(fb_wide), 4: F(fb_wide), 5: F(fb_wide), 6: F(fb_wide), 7: F(fb_three), 8: F(fb_kane), 9: F(fb_wide), 10: BACK})

# ============ 3. reunion ============
tp_r = spawn(unreal.TargetPoint, "TP_RionReunion", V(11125, 160, FLOOR + 100), R(88.0))
find("Act_Reunion1").set_editor_property("player_target", tp_r)
L, E, K = V(11125, 160, FLOOR), V(11128, 585, FLOOR), V(10803, -78, FLOOR)
le = unit(E - L)
rr = right_of(le)
eve, kane = find("Eve_StandIn"), find("Kane_StandIn")
reu_over = cam("Reu_OverLeon", L - le * 170 + rr * 55 + V(0, 0, 178), E + V(0, 0, 135), 42.0)
reu_eve = cam("Reu_EveClose", E - le * 150 + rr * 40 + V(0, 0, 160), E + V(0, 0, 150), 34.0)
reu_leon = cam("Reu_LeonClose", L + le * 150 - rr * 40 + V(0, 0, 168), L + V(0, 0, 158), 34.0)
mid = (L + E) * 0.5
reu_two = cam("Reu_TwoShot", mid + rr * 700 + V(0, 0, 175), mid + V(0, 0, 125), 40.0)  # profile two-shot from the audience side
cen = (L + E + K) * (1.0 / 3.0)
ke_mid = (K + E) * 0.5
ke_perp = unit(V(-(E - K).y, (E - K).x, 0))  # side of the Kane-Eve line away from Leon
if (L.x - ke_mid.x) * ke_perp.x + (L.y - ke_mid.y) * ke_perp.y > 0:
    ke_perp = ke_perp * -1.0
reu_three = cam("Reu_Three", ke_mid + ke_perp * 900 + V(0, 0, 190), cen + V(0, 0, 110), 50.0)
kl = unit(L - K)
reu_kane = cam("Reu_KaneClose", K + kl * 150 + right_of(kl) * 35 + V(0, 0, 168), K + V(0, 0, 158), 34.0)
talk_e, talk_k = asset("TalkGesture_Dramatic01_Mixamo"), asset("TalkGesture_Dramatic02_Mixamo")
S = lambda shot, **kw: dict(shot=shot, **kw)
set_lines(find("Act_Reunion1"), {0: S(reu_over, blend=0.8), 1: S(reu_eve, anim_actor=eve, face=tp_r)})
set_lines(find("Act_Reunion2"), {0: S(reu_two), 1: S(reu_leon), 2: S(reu_eve), 3: S(reu_eve, anim_actor=eve, anim=talk_e), 4: S(reu_two),
                                 5: S(reu_leon), 6: S(reu_eve), 7: S(reu_eve), 8: S(reu_leon), 9: S(reu_eve), 10: S(reu_two)})
set_lines(find("Act_Reunion3"), {0: S(reu_three, blend=0.6), 1: S(reu_kane, anim_actor=kane, anim=talk_k, face=tp_r), 2: S(reu_three),
                                 3: S(reu_eve), 4: S(reu_leon), 5: S(reu_three), 6: S(reu_eve, anim_actor=eve, anim=talk_e), 7: S(reu_kane),
                                 8: S(reu_eve), 9: S(reu_leon), 10: S(reu_three), 11: S(reu_eve), 12: S(reu_kane), 13: S(reu_kane),
                                 14: S(reu_leon)})

# ============ 4. live link ============
SZ = -3000.0
studio_eve = figure("Studio_Eve", "eve", V(12136, 52, SZ), 0.0, "TalkGesture_Dramatic01_Mixamo", [], hidden=False)
bd_mi = ensure_mi("MI_BB_StudioBackdrop", "/Engine/BasicShapes/BasicShapeMaterial", color=unreal.LinearColor(0.05, 0.02, 0.08, 1))
bd = spawn(unreal.StaticMeshActor, "Studio_Backdrop", V(11990, 52, SZ + 150))
bd.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
bd.static_mesh_component.set_material(0, bd_mi)
bd.set_actor_scale3d(V(0.05, 6.0, 4.0))
point_light("Studio_Rim", V(12040, 230, SZ + 250), (170, 80, 255), 400.0, 700.0)
point_light("Studio_Key", V(12400, -40, SZ + 220), (255, 236, 220), 220.0, 800.0)
point_light("Studio_Fill", V(12300, 200, SZ + 120), (120, 120, 255), 60.0, 600.0)
cam_pos = V(12136 + 250, 52 - 10, SZ + 150)
spot = spawn(unreal.TargetPoint, "Studio_CamSpot", cam_pos, aim(cam_pos, V(12136, 52, SZ + 138)))

screen_mi = ensure_mi("MI_BB_LiveScreen_Monitor", "/Game/BeatBreaker/Materials/M_BB_LiveScreen", scalars={"SwapUV": 1.0, "FlipU": 0.0, "FlipV": 0.0})
cover = find("LiveLink_ScreenCover")
cl = cover.get_actor_location()
# 2026-12-05: inside the CRT face (x ~12109.5), not on the floating sign; the sign gets a hole (livemonitor_fit.py).
mon = spawn(unreal.BBLiveMonitor, "LiveMonitor_Eve", V(12114.0, 55.0, 447.5))
scr = [c for c in mon.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Screen"][0]
scr.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
scr.set_editor_property("relative_rotation", R(0.0, -90.0))
scr.set_editor_property("relative_scale3d", V(0.78, 1.30, 1.0))
mon.set_editor_property("on_flag", "records_reviewed")
mon.set_editor_property("off_flag", "livelink_done")
mon.set_editor_property("screen_material", screen_mi)
mon.set_editor_property("camera_spot", spot)
mon.set_editor_property("show_only", [studio_eve, bd])
mon.set_editor_property("capture_fov", 30.0)
mon.set_editor_property("static_sound", asset("SW_BB_MonitorStatic"))
mon.set_editor_property("connect_sound", asset("SW_BB_LiveConnect"))

ARCH_FLOOR = 234.0
live_mon = cam("Live_MonitorCam", V(cl.x + 300, cl.y + 50, ARCH_FLOOR + 175), V(cl.x, cl.y, cl.z), 38.0)
live_room = cam("Live_Room", V(12600, -120, ARCH_FLOOR + 200), V(12240, 120, ARCH_FLOOR + 150), 52.0)  # room: monitor + Leon
set_lines(find("Act_LiveLink"), {0: S(live_mon, blend=0.7), 1: S(live_mon), 2: S(live_room), 3: S(live_mon), 4: S(live_mon), 5: S(live_room),
                                 6: S(live_mon), 7: S(live_mon), 8: S(live_mon), 9: dict(player_view=True, blend=0.4)})
find("Act_LiveLink").set_editor_property("lines_delay", 0.3)

les.save_all_dirty_levels()
print("SCENE4 placed", len([a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]))
# [AI] 끝
