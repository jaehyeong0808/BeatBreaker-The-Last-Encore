# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Cutscene 04 (흐름 7장 끝 "케인전 이후 기록실로") in L_E_Backstage — re-runnable. Plan approved 2026-12-12.
#   fight won -> red lights go out one by one, shutters roll up -> Kane sinks to one knee -> Leon walks over and plays
#   the recording on his phone -> longer flashback (alarm, "리온, 제어 장치에서 손 떼!") -> Eve's memo -> Kane looks up
#   -> Leon offers a hand, Kane stands up on his own -> silence -> Kane climbs the stairs, taps his badge, the archive
#   door slides open (reader turns green) -> Kane walks in -> play camera, objective.
# Uses the existing Act_KaneDefeated (flow lines kept). Disables the old instant pieces: Act_KaneFinisher (kick after
# the result screen) and Act_KaneToArchive (Kane teleport) - Kane now walks; the last line puts him at TP_KaneArchive.
import unreal, math

FOLDER = "Story/CS04"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name().startswith("L_E_Backstage"):
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")

A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("CS04_") or lab in ("Leon_CS04", "Act_CS04_Init", "Act_CS04_Unlock"):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

def anim(p):
    a = unreal.load_asset(p)
    if a is None:
        raise RuntimeError("missing " + p)
    return a

MX = "/Game/BeatBreaker/Characters/Anims/Story/CS03/MX_"
IDLE = anim("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
PHONE_ANIM = anim("/Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening")
RAISE, HELD, LOWER = 0.9, 3.0, 22.17
PRESS = anim("/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_PressButton")   # finger on the button at 0.6 s
URGENT = anim("/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_UrgentShout")
def opt_anim(name, fallback):
    a = unreal.load_asset(MX + name)
    return a if a else anim(MX + fallback)
KNEEL_IDLE = opt_anim("K_KneelTired", "K_KneelIdle1")    # beaten, one knee, head down, heavy breathing (loop)
STAND_UP = opt_anim("K_StandUpTired", "K_StandUp")      # pushes himself up from that kneel
STAIRS = unreal.load_asset(MX + "K_StairsUpLoop")        # Mixamo "Ascending Stairs", in place, climb taken out (kane_kneel_build)
LOOK_UP_IN = anim(MX + "K_KneelLookUpIn")                 # 0.8 s: head comes up while still on one knee
LOOK_UP = anim(MX + "K_KneelLookUp")                      # loop, head up
STAIR_CYCLE = STAIRS.get_play_length() if STAIRS else 1.0
L_OFFER = anim(MX + "L_Talk_AskOneHand")  # hand goes out ~0.5-2.5 s and comes back
ALARM_LONG = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_AlarmLong")   # venue alarm, 7 s (sfx_alarm_make)
WALK = anim("/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Walk_Fwd_Mixamo")
JOG = anim("/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Jog_Fwd_Mixamo")

def V(x, y, z):
    return unreal.Vector(x, y, z)

def spawn(cls, label, loc, yaw=0.0):
    a = eas.spawn_actor_from_class(cls, V(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

def ang(frm, to):
    return math.degrees(math.atan2(to[1] - frm[1], to[0] - frm[0]))

# ---------------- marks (stand-in actor yaw = facing - 90) ----------------
K_KNEEL = (12960, -1700, 117)
L_START = (12715, -1880, 117)
L_NEAR = (12855, -1782, 117)
P = {
    "K_Kneel": K_KNEEL, "L_Start": L_START, "L_Near": L_NEAR,
    "K_Light": (12930, -1480, 117), "K_StairMid": (12790, -1040, 140), "K_Block": (12850, -835, 234),
    "K_StairFoot": (12940, -1090, 117), "K_Reader": (12951, -903, 211), "K_Top": (12925, -845, 234),
    "K_Door": (12871, -735, 234), "K_Inside": (12871, -560, 234),
}
TO_LEON = ang(K_KNEEL, L_NEAR)
FACE = {
    "K_Kneel": TO_LEON + 45.0,        # not looking at Leon at first
    "L_Start": ang(L_START, K_KNEEL), "L_Near": ang(L_NEAR, K_KNEEL),
    "K_Light": 90.0, "K_StairMid": 90.0, "K_Block": 90.0, "K_StairFoot": 90.0, "K_Reader": 0.0, "K_Top": 100.0,
    "K_Door": 90.0, "K_Inside": 90.0,
}
M = {k: spawn(unreal.TargetPoint, "CS04_M_" + k, v, FACE[k] - 90.0) for k, v in P.items()}
M["K_FaceLeon"] = spawn(unreal.TargetPoint, "CS04_M_K_FaceLeon", L_NEAR)
M["K_Stairs"] = spawn(unreal.TargetPoint, "CS04_M_K_Stairs", (12930, -1300, 117))
M["K_LookAway"] = spawn(unreal.TargetPoint, "CS04_M_K_LookAway", (K_KNEEL[0] + 300, K_KNEEL[1] - 120, 117))
# walk to the stairs (~4.3 m at walking pace), then the climb: 4 steps of 23.4 cm, paced by the stairs clip
WALK1 = 3.0
CLIMB = (STAIR_CYCLE / 2.0) * 4 if STAIRS else 2.2   # (Mixamo cycle = 2 steps)
# where the player stands when control comes back (pawn yaw = facing): Leon's spot, looking at the stairs
player_mark = spawn(unreal.TargetPoint, "CS04_M_PlayerEnd", (L_NEAR[0], L_NEAR[1], 217), 80.0)

# ---------------- cameras ----------------
def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("CS04_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c

def around(center, deg, dist, z):
    return (center[0] + math.cos(math.radians(deg)) * dist, center[1] + math.sin(math.radians(deg)) * dist, z)

MID = ((K_KNEEL[0] + L_NEAR[0]) / 2, (K_KNEEL[1] + L_NEAR[1]) / 2)
LEON_FACE = FACE["L_Near"]
C = {
    # floor of the rehearsal room is z 117, the landing at the badge door z 234 (heads ~ floor + 170)
    "Wide": cam("Wide", (12470, -2290, 560), (12905, -1480, 250), 66),
    "KaneLow": cam("KaneLow", around(K_KNEEL, FACE["K_Kneel"] + 20, 210, 150), (K_KNEEL[0], K_KNEEL[1], 190), 38),
    # over Leon's RIGHT shoulder (right of facing = facing + 90), looking down at Kane
    "OverLeon": cam("OverLeon", (L_NEAR[0] + math.cos(math.radians(LEON_FACE + 180)) * 175 + math.cos(math.radians(LEON_FACE + 90)) * 150,
                                 L_NEAR[1] + math.sin(math.radians(LEON_FACE + 180)) * 175 + math.sin(math.radians(LEON_FACE + 90)) * 150, 300),
                    (K_KNEEL[0], K_KNEEL[1], 195), 42),
    "Phone": cam("Phone", around(L_NEAR, LEON_FACE + 35, 125, 262), (L_NEAR[0], L_NEAR[1], 250), 40),
    "KaneClose": cam("KaneClose", around(K_KNEEL, TO_LEON + 28, 170, 215), (K_KNEEL[0], K_KNEEL[1], 200), 32),
    "Two": cam("Two", around(MID, TO_LEON - 90, 430, 280), (MID[0], MID[1], 235), 42),
    "Room": cam("Room", (12660, -1820, 330), (12880, -1150, 250), 58),
    "Door": cam("Door", (12872, -1165, 330), (12895, -840, 345), 56),
    "Reader": cam("Reader", (12898, -818, 386), (12996, -900, 338), 50),   # from the landing, Kane's right side: hand, card and device in frame
}
FB_KANE = A["FB_Kane"]
FB_LEON, FB_EVE = A["FB_Leon"], A["FB_Eve"]
# ---- flashback staging (2026-12-12: the three used to stand still and talk) ----
# Leon is at a stage control console, back to Kane, pressing buttons; Kane runs in and shouts; Leon looks back for a
# moment, then turns to the console again. Eve is not in this memory. The console is tagged BBFlashback (only seen in
# flashbacks). Marks are used again by the archive terminal scene (archive_scene_1212.py).
FB_L_POS, FB_K_POS = (11300.0, 60.0, 117.0), (11020.0, -240.0, 117.0)
_d = (0.68, 0.73)                                             # Kane -> Leon, Leon now faces this way (to the console)
FB_L_FACE = math.degrees(math.atan2(_d[1], _d[0]))
M["FB_L_Panel"] = spawn(unreal.TargetPoint, "CS04_FB_M_LeonPanel", FB_L_POS, FB_L_FACE - 90.0)
M["FB_K_Start"] = spawn(unreal.TargetPoint, "CS04_FB_M_KaneStart", FB_K_POS, FB_L_FACE - 90.0)
_kr = (FB_L_POS[0] - _d[0] * 300, FB_L_POS[1] - _d[1] * 300)   # Kane runs ~1.1 m in and stops 3 m from Leon (FBCam_Leon stays clear of him)
M["FB_K_Run"] = spawn(unreal.TargetPoint, "CS04_FB_M_KaneRun", (_kr[0], _kr[1], 117.0), FB_L_FACE - 90.0)
# his close-up from where he now stands (FBCam_Kane was set for his old spot)
C["FB_Kane"] = cam("FB_Kane", (_kr[0] + _d[0] * 190 - _d[1] * 75, _kr[1] + _d[1] * 190 + _d[0] * 75, 282), (_kr[0], _kr[1], 267), 36)
_cc = (FB_L_POS[0] + _d[0] * 80, FB_L_POS[1] + _d[1] * 80)
M["FB_Console"] = spawn(unreal.TargetPoint, "CS04_FB_M_Console", (_cc[0], _cc[1], 117.0))
def fb_box(label, fwd, up, size, mat):
    a = spawn(unreal.StaticMeshActor, label, (_cc[0] + _d[0] * fwd, _cc[1] + _d[1] * fwd, 117.0 + up))
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    c.set_material(0, mat)
    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=FB_L_FACE), False)
    a.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a.set_actor_enable_collision(False)
    a.tags = ["BBFlashback"]
    a.set_actor_hidden_in_game(True)
    return a

# ---------------- stand-in Leon, phone, work light, green reader ----------------
leon = spawn(unreal.SkeletalMeshActor, "Leon_CS04", L_START, FACE["L_Start"] - 90.0)
lm = leon.skeletal_mesh_component
lm.set_skeletal_mesh_asset(unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon"))
mi = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/MI_Leon")
if mi:
    lm.set_material(0, mi)
lm.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
ad = lm.get_editor_property("animation_data"); ad.set_editor_property("anim_to_play", IDLE); ad.set_editor_property("saved_looping", True); lm.set_editor_property("animation_data", ad)
leon.set_actor_enable_collision(False)
kane = A["Kane_StandIn"]

PHONE_MESH = unreal.load_asset("/Game/BeatBreaker/Cutscene/Opening/SM_BB_Phone")
PHONE_REL = unreal.Transform(V(1.6034, -9.5543, -2.8135), unreal.Rotator(roll=180.0, pitch=0.0, yaw=-111.161), V(1, 1, 1))
phone = spawn(unreal.StaticMeshActor, "CS04_Phone_Leon", (0, 0, 0))
phone.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
phone.static_mesh_component.set_static_mesh(PHONE_MESH)
phone.set_actor_enable_collision(False)
phone.attach_to_component(lm, "LeftHand", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
phone.set_actor_relative_transform(PHONE_REL, False, False)

# The work light comes back once the red rig is off (copy of KaneIntro_Key; that one stays for cutscene 03).
key = A["KaneIntro_Key"].point_light_component
work = spawn(unreal.PointLight, "CS04_WorkLight", (12930, -1600, 470))
wl = work.point_light_component
wl.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
wl.set_intensity(key.intensity * 0.8)
wl.set_editor_property("light_color", key.get_editor_property("light_color"))
wl.set_attenuation_radius(max(key.attenuation_radius, 1400.0))
wl.set_editor_property("intensity_units", key.get_editor_property("intensity_units"))
wl.set_cast_shadows(True)

# ---- the badge reader itself (2026-12-12: the wall had only a text and a glow - Kane tapped thin air) ----
# A wall box on the corridor's east wall (x 13014.3, facing -X) next to the archive door, at Kane's hand height
# (BB_Kane_PressButton: fingertip 59 cm ahead, 131 cm up at 0.6 s; Kane stands on the landing, z 234).
WALL_X = 13014.3
RD_Y, RD_Z = -900.0, 343.0   # between the two wall texts (2026-12-12: was 338, the body covered the text below); Kane taps from the 4th step (z 211)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
EMIS = unreal.load_asset("/Game/BeatBreaker/Materials/M_BB_EmissiveColor")
STEEL = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel")
ALU = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/Materials/Brushed_aluminium")

def emissive_mi(name, rgb):
    path = "/Game/BeatBreaker/Story/" + name
    mi = unreal.load_asset(path)
    if mi is None:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/BeatBreaker/Story", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, EMIS)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*rgb))
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi

MI_RED = emissive_mi("MI_CS04_ReaderRed", (6.0, 0.25, 0.15, 1.0))
MI_GREEN = emissive_mi("MI_CS04_ReaderGreen", (0.3, 6.0, 0.8, 1.0))
MI_PAD = emissive_mi("MI_CS04_ReaderPad", (1.2, 1.4, 1.6, 1.0))
MI_CARD = emissive_mi("MI_CS04_BadgeCard", (0.55, 0.6, 0.7, 1.0))
MI_FBPANEL = emissive_mi("MI_CS04_FBConsole", (0.25, 0.9, 1.6, 1.0))
fb_box("CS04_FB_Console", 0.0, 55.0, (40.0, 110.0, 110.0), STEEL)
fb_box("CS04_FB_ConsoleTop", -2.0, 111.0, (44.0, 104.0, 3.0), MI_FBPANEL)
fb_box("CS04_FB_ConsoleLed", -21.0, 96.0, (1.0, 90.0, 4.0), MI_RED)

def box(label, center, size, mat, attach=None):
    a = spawn(unreal.StaticMeshActor, label, center)
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(CUBE)
    c.set_material(0, mat)
    a.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a.set_actor_enable_collision(False)
    c.set_editor_property("cast_shadow", False)
    return a

reader = box("CS04_Reader_Body", (WALL_X - 2.0, RD_Y, RD_Z), (4.0, 13.0, 21.0), STEEL)
box("CS04_Reader_Bezel", (WALL_X - 4.2, RD_Y, RD_Z + 4.0), (0.6, 11.0, 8.4), ALU)
scr_red = box("CS04_Reader_ScreenRed", (WALL_X - 4.6, RD_Y, RD_Z + 4.0), (0.4, 9.6, 7.0), MI_RED)
scr_green = box("CS04_Reader_ScreenGreen", (WALL_X - 4.7, RD_Y, RD_Z + 4.0), (0.4, 9.6, 7.0), MI_GREEN)
box("CS04_Reader_Pad", (WALL_X - 4.3, RD_Y, RD_Z - 5.5), (0.4, 7.5, 5.0), MI_PAD)
led_red = box("CS04_Reader_LedRed", (WALL_X - 4.5, RD_Y, RD_Z - 9.2), (0.4, 6.0, 0.7), MI_RED)
led_green = box("CS04_Reader_LedGreen", (WALL_X - 4.6, RD_Y, RD_Z - 9.2), (0.4, 6.0, 0.7), MI_GREEN)

# red glow of the locked reader -> a small green glow on the device when Kane's badge goes through
green = spawn(unreal.PointLight, "CS04_ReaderGreen", (WALL_X - 22.0, RD_Y, RD_Z + 3.0))
gl = green.point_light_component
gl.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
rl = A["H_BadgeReader_Glow"].point_light_component
gl.set_editor_property("intensity_units", rl.get_editor_property("intensity_units"))
gl.set_intensity(max(rl.intensity * 0.25, 1.0))
gl.set_attenuation_radius(160.0)
gl.set_cast_shadows(False)
gl.set_editor_property("light_color", unreal.Color(r=60, g=255, b=110, a=255))
redg = A["H_BadgeReader_Glow"]
redg.set_actor_location(V(WALL_X - 22.0, RD_Y, RD_Z + 3.0), False, False)   # the red glow comes from the device too

red_text = A["H_BadgeReader_Text"]   # "RION - ACCESS SUSPENDED" (red, cutscene 03)
gtext = eas.duplicate_actor(red_text, None, V(0, 0, 0))
gtext.set_actor_label("CS04_ReaderText_OK")
gtext.set_folder_path(FOLDER)
gtext.set_actor_location(red_text.get_actor_location(), False, False)
tc = gtext.text_render
tc.set_text(unreal.Text("KANE - ACCESS GRANTED"))   # (the TextRender font has no Hangul: "출입 승인" showed boxes)
tc.set_text_render_color(unreal.Color(r=70, g=255, b=120, a=255))

# Kane's badge: a card in his right hand, shown only while he taps it
card = box("CS04_Kane_Badge", (0, 0, 0), (5.4, 0.3, 8.6), MI_CARD)
card.attach_to_component(kane.skeletal_mesh_component, "RightHand",
                         unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
card.set_actor_relative_transform(unreal.Transform(V(0.0, 9.0, 2.5), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), V(0.054, 0.003, 0.086)), False, False)

init = spawn(unreal.BBFlagAction, "Act_CS04_Init", (13156, -1690, 520))
init.set_editor_property("trigger_flag", "cs04_never")
init.set_editor_property("show_actors", [leon, phone, gtext, scr_green, led_green, card])   # hidden until a cue / the unlock shows them

unlock = spawn(unreal.BBFlagAction, "Act_CS04_Unlock", (13156, -1690, 580))
unlock.set_editor_property("trigger_flag", "archive_unlocked")
unlock.set_editor_property("lock_player", False)
unlock.set_editor_property("lights_on", [green])
unlock.set_editor_property("lights_off", [A["H_BadgeReader_Glow"]])
unlock.set_editor_property("light_fade_time", 0.25)
unlock.set_editor_property("show_actors", [gtext, scr_green, led_green])
unlock.set_editor_property("hide_actors", [red_text, scr_red, led_red])

# archive door: two leaves sliding apart (like the backstage door)
gate = A["Gate_ArchiveBadge"]
gate.set_editor_property("slide", True)
gate.set_editor_property("slide_pair", True)
gate.set_editor_property("move_time", 1.2)
at = gate.get_actor_location()
gate.set_actor_location(at + V(0, 0, 1), False, False)
gate.set_actor_location(at, False, False)

# ---------------- lines ----------------
def cue(actor=None, delay=0.0, move=None, move_time=0.0, move_anim=None, face_move=True, a=None, start=0.0, end=0.0,
        loop=False, hold=False, face=None, turn=0.35, show=None, hide=None, flag=None, sound=None, vol=1.0, rate=1.0):
    c = unreal.BBCue()
    c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move)
    c.set_editor_property("move_time", move_time)
    c.set_editor_property("move_anim", move_anim)
    c.set_editor_property("face_move", face_move)
    c.set_editor_property("anim", a)
    c.set_editor_property("anim_start", start)
    c.set_editor_property("anim_end", end)
    c.set_editor_property("loop", loop)
    c.set_editor_property("hold", hold)
    c.set_editor_property("play_rate", rate)
    c.set_editor_property("face_target", face)
    c.set_editor_property("turn_time", turn)
    c.set_editor_property("show", show)
    c.set_editor_property("hide", hide)
    if flag:
        c.set_editor_property("set_flag", flag)
    c.set_editor_property("sound", sound)
    c.set_editor_property("sound_volume", vol)
    return c

S = unreal.BBLineStyle
def line(speaker, text, shot=None, dur=0.0, cues=(), style=S.PRESENT, nosub=False, cine=True, player_view=False, blend=0.0,
         tag="", flash=False):
    l = unreal.BBLine()
    l.set_editor_property("speaker", speaker)
    l.set_editor_property("text", text)
    l.set_editor_property("style", style)
    l.set_editor_property("duration", dur)
    l.set_editor_property("shot", shot)
    l.set_editor_property("shot_blend", blend)
    l.set_editor_property("player_view", player_view)
    l.set_editor_property("hide_player", shot is not None)
    l.set_editor_property("cues", list(cues))
    l.set_editor_property("cinematic", cine)
    l.set_editor_property("no_subtitle", nosub)
    if tag:
        l.set_editor_property("tag", tag)
    l.set_editor_property("flashback", flash)
    return l

L = [
    # 1. lights out, shutters up (gates open on kane_defeated). Kane already went down on one knee when he lost
    #    (Fight_Kane opponent_defeat = the liver-shot knockdown); here he stays down, breathing hard.
    line("", "(전투가 끝난다 — 빨간 조명이 하나씩 꺼지고 셔터가 올라간다)", C["Wide"], 3.6, [
        cue(kane, move=M["K_Kneel"], a=KNEEL_IDLE, loop=True),
        cue(leon, move=M["L_Start"]), cue(leon, show=leon, a=IDLE, loop=True)], nosub=True),
    # 2. Kane on one knee, head down, not looking at Leon
    line("", "(케인이 지쳐 무릎을 짚는다)", C["KaneLow"], 3.0, nosub=True),
    # 3. Leon walks over and brings the phone up
    line("리온", "연습 구역에서 찾은 기록이야. 들어 봐.", C["OverLeon"], 4.4, [
        cue(leon, move=M["L_Near"], move_time=1.9, a=PHONE_ANIM, start=RAISE, end=HELD, hold=True),
        cue(leon, delay=1.9 + 0.32, show=phone)]),
    # 4-5. longer flashback: the venue alarm on the old stage, then Kane's voice (one 7 s alarm across both)
    #      2026-12-12: Leon is busy at the console (back turned), Kane runs in; no Eve in this memory
    line("", "(경고음 — 3년 전, 그날의 무대)", A["FBCam_Wide"], 2.8, [cue(None, sound=ALARM_LONG, vol=0.5),
        cue(FB_EVE, hide=FB_EVE),
        cue(FB_LEON, move=M["FB_L_Panel"], a=PRESS, loop=True, rate=1.35),
        cue(FB_KANE, move=M["FB_K_Start"]), cue(FB_KANE, delay=0.6, move=M["FB_K_Run"], move_time=1.5, move_anim=JOG, a=IDLE, loop=True)],
        nosub=True, flash=True),
    line("케인", "리온, 제어 장치에서 손 떼!", C["FB_Kane"], 3.4, [cue(FB_KANE, a=URGENT, hold=True)],
         style=S.PAST_RECORD, tag="사고 당일 음성 기록", flash=True),
    # Leon looks back over his shoulder at Kane... and turns back to the console, still pressing
    line("", "(리온이 돌아본다 — 그리고 다시 제어 장치로 손을 뻗는다)", A["FBCam_Leon"], 2.6, [
        cue(FB_LEON, a=IDLE, loop=True), cue(FB_LEON, face=FB_KANE, turn=0.35),
        cue(FB_LEON, delay=1.3, face=M["FB_Console"], turn=0.45),
        cue(FB_LEON, delay=1.75, a=PRESS, loop=True, rate=1.35)], nosub=True, flash=True),
    # 6. Eve's memo, phone close
    line("이브", "기록실에… 원본이 있어.", C["Phone"], 3.4, style=S.RECENT_MEMO, tag="최근 음성 메모 — 이브"),
    # 7. Kane lifts his head toward Leon; Leon lowers the phone
    line("케인", "…이브 목소리야. 그리고 앞의 건 내 목소리고.", C["KaneClose"], 3.8, [
        cue(kane, delay=0.2, a=LOOK_UP_IN, hold=True), cue(kane, delay=0.2 + LOOK_UP_IN.get_play_length() - 0.03, a=LOOK_UP, loop=True),
        cue(kane, delay=0.3, face=M["K_FaceLeon"], turn=0.9),
        cue(leon, delay=0.8, a=PHONE_ANIM, start=LOWER), cue(leon, delay=1.72, hide=phone)]),
    # ... it is not what he remembers, but he is not convinced: his eyes drop away from Leon again
    line("케인", "그때 난 네가 장치를 망가뜨리는 줄 알았어. 그런데 이 소리는… 내가 기억하는 거랑 달라.", C["OverLeon"], 5.4, [
        cue(kane, delay=3.6, face=M["K_LookAway"], turn=1.4)]),
    # 8. Leon offers a hand; Kane does not take it and gets up on his own
    line("리온", "내 말을 믿지 않아도 돼. 기록은 같이 확인하자.", C["Two"], 4.8, [
        cue(leon, delay=0.3, a=L_OFFER), cue(kane, delay=2.0, a=STAND_UP)]),
    # 9. silence, Kane turns to the stairs
    line("", "……", C["Two"], 2.2, [cue(kane, delay=0.9, face=M["K_Stairs"], turn=0.8)], nosub=True),
    # 10. Kane walks to the stairs and climbs to the 4th step, by the reader
    line("", "(케인이 말없이 계단을 올라간다)", C["Room"], WALK1 + CLIMB + 0.6, [
        cue(kane, move=M["K_StairFoot"], move_time=WALK1),
        cue(kane, delay=WALK1, move=M["K_Reader"], move_time=CLIMB, move_anim=STAIRS),
        cue(leon, delay=1.0, face=M["K_Stairs"], turn=1.0)], nosub=True),
    # 11. badge on the reader -> door slides open, reader turns green
    line("", "(케인이 기록실 출입 단말기에 자신의 출입증을 댄다 — 문이 열린다)", C["Reader"], 3.6, [
        cue(kane, delay=0.1, a=PRESS),
        cue(card, delay=0.3, show=card), cue(card, delay=1.25, hide=card),
        cue(None, delay=0.75, flag="archive_unlocked")], nosub=True),
    # 12. Kane steps onto the landing and walks in
    line("", "(케인이 기록실 안으로 들어간다)", C["Door"], 3.9, [
        cue(kane, delay=0.2, move=M["K_Top"], move_time=0.7, move_anim=STAIRS),
        # 2026-12-12: walk (he glided: the chained move snapped him to idle - fixed in BBStorySubsystem::EndCueMove too)
        cue(kane, delay=0.9, move=M["K_Door"], move_time=1.1, move_anim=WALK),
        cue(kane, delay=2.0, move=M["K_Inside"], move_time=1.6, move_anim=WALK)], nosub=True),
    # 13. back to play; Kane waits at the archive terminal
    line("", "(조작 복귀)", None, 1.5, [
        cue(leon, hide=leon), cue(kane, move=A["TP_KaneArchive"], a=IDLE, loop=True)], nosub=True, cine=False, player_view=True, blend=1.4),
]
act = A["Act_KaneDefeated"]
act.set_editor_property("delay", 0.2)
act.set_editor_property("lines", L)
act.set_editor_property("lights_off", [A["BBL_02Kane_redrig_spill"], A["BBL_02Kane_redrig_spill.001"], A["BBL_02Kane_redrig_spill.002"]])
act.set_editor_property("lights_on", [work])
act.set_editor_property("light_fade_time", 0.7)
act.set_editor_property("light_stagger", 0.55)
act.set_editor_property("player_target", player_mark)
act.set_editor_property("flags_to_set", ["archive_unlocked"])   # also set by the cue; kept for Tab-skip
act.set_editor_property("objective", "케인과 함께 사고 기록을 확인하세요")
act.set_editor_property("lock_player", True)

fk = A["Fight_Kane"]
fk.set_editor_property("opponent_defeat", anim(MX + "K_DefeatFall"))   # beaten: down on one knee (was Paired_PushShove_Vic)
fk.set_editor_property("opponent_defeat_start", 0.0)

for lab in ("Act_KaneFinisher", "Act_KaneToArchive"):
    A[lab].set_editor_property("trigger_flag", "cs04_never")

les.save_current_level()
print("CS04 placed:", len(L), "lines,", sum(len(l.get_editor_property("cues")) for l in L), "cues; Kane faces", round(FACE["K_Kneel"]), "Leon", round(LEON_FACE))
# [AI] 끝
