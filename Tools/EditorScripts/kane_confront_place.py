# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Cutscene 03 (흐름 6장 "케인과의 대립") in L_E_Backstage — re-runnable.
# Rebuilt in the engine from the plan agreed on 2026-12-11 (team file 03 used only for beat order / camera ideas):
#   badge door at the top of the stairs -> Kane's voice -> Leon turns, Kane steps into the work light below ->
#   dialogue across the height difference -> phones -> Kane climbs and blocks the door -> shove -> Leon stumbles
#   into the rehearsal room -> Kane presses the panel, rolling shutter comes down, red lights -> both walk to
#   their marks -> back to the play camera, fight starts.
# Leon is played by a stand-in (Leon_CS) while the player pawn is hidden; at the last line the play camera returns
# to the pawn, which Act_KanePush has already put on TP_LionFight.
import unreal

FOLDER = "Story/CS03"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name().startswith("L_E_Backstage"):
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")

A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("CS03_") or lab in ("Leon_CS", "Act_CS03_Init"):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

def anim(p):
    return unreal.load_asset(p)

FIGHT = "/Game/BeatBreaker/Characters/Anims/Fight/"
IDLE = anim("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
PHONE_ANIM = anim("/Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening")
PUSH_ATT = anim(FIGHT + "Paired_PushShove_Att_Mixamo")
PRESS_ANIM = anim("/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_PressButton")   # make_press_anim.py: finger on the button at 0.6 s
PUSH_VIC = anim(FIGHT + "Paired_PushShove_Vic_Mixamo")
STUMBLE = anim("/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Jog_Bwd_Mixamo")   # HitReact_* are additive (T-pose alone)
STANCE = anim(FIGHT + "H2H_Idle_Mixamo")
SND_SHOVE = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_PunchL_0")
# Body language per line (2026-12-12, Mixamo anims chosen by Claude; mixamo03_import / mixamo03_mirror)
MX = "/Game/BeatBreaker/Characters/Anims/Story/CS03/MX_"
K_ARMS = anim(MX + "K_Angry_Idle")          # standing angrily, arms crossed (loop)
K_GESTURE = anim(MX + "K_AngryGesture")     # angry forward gesture
K_LOOKAWAY = anim(MX + "K_LookAway")        # sarcastic look away
K_POINT = anim(MX + "K_AngryPoint")         # quick angry point forward
K_YELL = anim(MX + "K_Yelling")             # yelling in anger (active 1.0-6.8 s)
K_SHAKE = anim(MX + "K_HeadShake")          # thoughtful head shake "no"
L_STARTLE = anim(MX + "L_Reacting_SurprisedL")   # surprised, head snaps LEFT (mirrored Mixamo "Reacting")
L_ASK1 = anim(MX + "L_Talk_AskOneHand")
L_EXPLAIN = anim(MX + "L_Talk_Explain")     # general conversation (hands active 2.0-7.0 s)
L_SAD = anim(MX + "L_SadIdle")
L_LOOKDOWN = anim(MX + "L_LookDown")
L_ASK2 = anim(MX + "L_Talk_AskTwoHands")
for _n, _a in list(globals().items()):
    if _n.startswith(("K_", "L_")) and _a is None:
        raise RuntimeError("missing anim " + _n)

def spawn(cls, label, loc, yaw=0.0):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

# ---------------- marks (stand-in actor yaw = facing - 90) ----------------
def facing_yaw(frm, to):
    return unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*frm), unreal.Vector(*to)).yaw - 90.0

P = {
    "L_Badge": (12935, -915, 195),
    "K_Dark": (12960, -1700, 117),
    "K_Light": (12930, -1480, 117),
    "K_StairMid": (12790, -1040, 140),
    "K_Block": (12850, -835, 234),
    "L_Step": (12895, -900, 200),
    "L_FallA": (12880, -1140, 117),
    "L_Fall": (12860, -1320, 117),
    "K_StairFoot": (12960, -1215, 117),
    "K_Panel": (13090, -1190, 117),
    "L_Fight": (12720, -1820, 117),
}
YAW = {
    "L_Badge": -90.0,
    "K_Dark": 0.0, "K_Light": 0.0, "K_StairMid": 0.0,
    "K_Block": facing_yaw(P["K_Block"], P["L_Step"]),
    "L_Step": facing_yaw(P["L_Step"], P["K_Block"]),
    "L_FallA": 0.0, "L_Fall": 0.0,
    "K_StairFoot": 30.0, "K_Panel": 0.0,
    "L_Fight": facing_yaw(P["L_Fight"], (13195, -1976, 117)),
}
M = {}
for k, v in P.items():
    M[k] = spawn(unreal.TargetPoint, "CS03_M_" + k, v, YAW[k])
M["K_Fight"] = A["TP_KaneFight"]

# ---------------- cameras ----------------
def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*pos), unreal.Vector(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(*pos), rot)
    c.set_actor_label("CS03_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c

C = {
    "Badge": A["Cam_Inspect_ArchiveBadge"],
    "OverLeonDown": cam("OverLeonDown", (12955, -850, 392), (12930, -1480, 250), 44),
    "KaneFromStairs": cam("KaneFromStairs", (12890, -1020, 300), (12930, -1480, 270), 28),
    "LeonFromBelow": cam("LeonFromBelow", (12905, -1330, 235), (12935, -915, 350), 28),
    "LeonPhone": cam("LeonPhone", (13000, -1040, 345), (12935, -915, 352), 42),
    "RoomWide": cam("RoomWide", (12660, -1760, 330), (12900, -1150, 250), 55),
    "StairsUp": cam("StairsUp", (12880, -1150, 260), (12870, -870, 360), 45),
    "OverLeonToKane": cam("OverLeonToKane", (12955, -1015, 382), (12862, -838, 392), 36),
    "OverKaneToLeon": cam("OverKaneToLeon", (12765, -815, 405), (12935, -915, 350), 34),
    "LeonClose": cam("LeonClose", (12740, -860, 400), (12935, -915, 362), 22),
    "PushWide": cam("PushWide", (12830, -1260, 300), (12872, -867, 310), 60),
    "FallRoom": cam("FallRoom", (12660, -1240, 210), (12875, -1235, 190), 70),
    "Shutter": cam("Shutter", (12820, -1780, 240), (12950, -1185, 300), 52),
    "ArenaWide": cam("ArenaWide", (12430, -2280, 480), (12950, -1700, 200), 62),
    "OverLeonFight": cam("OverLeonFight", (12630, -1765, 335), (13195, -1976, 280), 34),
    "OverKaneFight": cam("OverKaneFight", (13290, -2015, 335), (12720, -1820, 270), 34),
}

# ---------------- stand-in Leon, phones, control panel ----------------
leon = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(*P["L_Badge"]), unreal.Rotator(0, 0, YAW["L_Badge"]))
leon.set_actor_label("Leon_CS")
leon.set_folder_path(FOLDER)
lm = leon.skeletal_mesh_component
lm.set_skeletal_mesh_asset(unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon"))
lm.set_material(0, unreal.load_asset("/Game/BeatBreaker/Characters/Leon/MI_Leon")) if unreal.load_asset("/Game/BeatBreaker/Characters/Leon/MI_Leon") else None
lm.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
ad = lm.get_editor_property("animation_data"); ad.set_editor_property("anim_to_play", IDLE); ad.set_editor_property("saved_looping", True); lm.set_editor_property("animation_data", ad)
leon.set_actor_enable_collision(False)
kane = A["Kane_StandIn"]

PHONE_MESH = unreal.load_asset("/Game/BeatBreaker/Cutscene/Opening/SM_BB_Phone")
PHONE_REL = unreal.Transform(unreal.Vector(1.6034, -9.5543, -2.8135), unreal.Rotator(roll=180.0, pitch=0.0, yaw=-111.161), unreal.Vector(1, 1, 1))
def phone(label, owner):
    ph = spawn(unreal.StaticMeshActor, label, (0, 0, 0))
    ph.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    ph.static_mesh_component.set_static_mesh(PHONE_MESH)
    ph.set_actor_enable_collision(False)
    ph.attach_to_component(owner.skeletal_mesh_component, "LeftHand", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
    ph.set_actor_relative_transform(PHONE_REL, False, False)
    return ph
phone_leon = phone("CS03_Phone_Leon", leon)
phone_kane = phone("CS03_Phone_Kane", kane)

CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
def box(label, loc, scale, mat=None):
    b = spawn(unreal.StaticMeshActor, label, loc)
    b.static_mesh_component.set_static_mesh(CUBE)
    b.set_actor_scale3d(unreal.Vector(*scale))
    if mat:
        b.static_mesh_component.set_material(0, mat)
    return b
mic_path = "/Game/BeatBreaker/Story/CS03/MI_CS03_PanelRed"
mic = unreal.load_asset(mic_path)
if not mic:
    mic = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_CS03_PanelRed", "/Game/BeatBreaker/Story/CS03", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mic.set_editor_property("parent", unreal.load_asset("/Game/BeatBreaker/Materials/M_BB_EmissiveColor"))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mic, "Color", unreal.LinearColor(4.0, 0.15, 0.05, 1.0))
    unreal.EditorAssetLibrary.save_asset(mic_path)
dark_path = "/Game/BeatBreaker/Story/CS03/MI_CS03_PanelDark"
dark = unreal.load_asset(dark_path)
if not dark:
    dark = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_CS03_PanelDark", "/Game/BeatBreaker/Story/CS03", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    dark.set_editor_property("parent", unreal.load_asset("/Game/BeatBreaker/Materials/M_BB_EmissiveColor"))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(dark, "Color", unreal.LinearColor(0.012, 0.013, 0.016, 1.0))
    unreal.EditorAssetLibrary.save_asset(dark_path)
box("CS03_ControlPanel", (13082, -1124, 245), (0.32, 0.06, 0.42), dark)
box("CS03_ControlPanel_Button", (13078, -1128, 250), (0.08, 0.03, 0.08), mic)
box("CS03_ControlPanel_Strip", (13082, -1128, 232), (0.22, 0.02, 0.025), mic)

init = spawn(unreal.BBFlagAction, "Act_CS03_Init", (12870, -1274, 460))
init.set_editor_property("trigger_flag", "cs03_never")
init.set_editor_property("show_actors", [leon, phone_leon, phone_kane])   # hidden until a cue shows them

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

def line(speaker, text, shot=None, dur=0.0, cues=(), style=unreal.BBLineStyle.PRESENT, nosub=False, cine=True, player_view=False, blend=0.0):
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
    return l

RAISE, HELD, LOWER = 0.9, 3.0, 22.17   # A_Rion_Opening: left hand at the pocket 0.9-1.2, rises to the face by 2.1; lowers 22.2-23.1

L = [
    line("???", "거기서 뭐 하는 거야?", C["Badge"], 2.3, [
        cue(leon, hide=leon), cue(leon, move=M["L_Badge"]), cue(kane, move=M["K_Dark"], a=K_ARMS, loop=True)]),
    # Leon flinches and his head snaps toward the voice (left), then the body follows.
    line("", "(돌아보면 — 어두운 리허설장 안에 케인이 서 있다)", C["OverLeonDown"], 3.0, [
        cue(leon, show=leon, a=L_STARTLE), cue(leon, delay=1.9, face=kane, turn=0.8),
        cue(kane, delay=0.9, move=M["K_Light"], move_time=1.6, a=K_ARMS, loop=True)], nosub=True),
    # Kane: arms crossed, cold question.
    line("케인", "네가 전원을 켰어?", C["KaneFromStairs"], 2.6, [cue(kane, face=leon, turn=0.4)]),
    # Leon: one open hand, a hesitant question.
    line("리온", "케인… 너도 여기 있었어?", C["LeonFromBelow"], 3.3, [cue(leon, delay=0.1, a=L_ASK1)]),
    # Kane: uncrosses and throws an angry forward gesture.
    line("케인", "왜 돌아왔냐고.", C["KaneFromStairs"], 2.4, [cue(kane, a=K_GESTURE)]),
    line("리온", "이브가 연락했어. 여기로 오라고.", C["LeonPhone"], 3.4, [
        cue(leon, a=PHONE_ANIM, start=RAISE, end=HELD, hold=True), cue(leon, delay=0.32, show=phone_leon)]),   # phone appears at the pocket, then comes up
    line("", "(케인도 자신의 휴대폰을 꺼낸다 — 같은 메시지다)", C["KaneFromStairs"], 2.8, [
        cue(kane, a=PHONE_ANIM, start=RAISE, end=HELD, hold=True), cue(kane, delay=0.32, show=phone_kane)], nosub=True),
    line("케인", "나도 받았어. 그런데 와 보니까 네가 또 장치를 만지고 있네.", C["RoomWide"], 4.2, [
        cue(kane, delay=0.2, a=PHONE_ANIM, start=LOWER), cue(kane, delay=1.12, hide=phone_kane),   # gone once the hand is back at the pocket
        cue(leon, delay=0.7, a=PHONE_ANIM, start=LOWER), cue(leon, delay=1.62, hide=phone_leon),
        cue(kane, delay=1.7, a=K_LOOKAWAY)]),   # "...네가 또 장치를 만지고 있네" - sarcastic look away
    # Leon explains with both hands (middle of Mixamo "Talking", the part where the hands are up).
    line("리온", "안에서 사고 당시 녹음을 찾았어. 기록실에 원본이 있대.", C["LeonFromBelow"], 4.4, [
        cue(leon, a=L_EXPLAIN, start=2.6, end=7.2)]),
    line("", "(케인이 기록실 문 앞으로 올라와 길을 막는다)", C["RoomWide"], 2.6, [
        cue(kane, move=M["K_StairMid"], move_time=3.0)], nosub=True),
    line("케인", "그날도 네가 제어 장치 앞에 있었어. 네가 손댄 다음에 무대가 무너졌고.", C["StairsUp"], 4.6, [
        cue(kane, delay=0.4, move=M["K_Block"], move_time=1.7, a=K_POINT, face=leon),   # arrives, points at Leon
        cue(leon, delay=0.6, face=M["K_StairMid"], turn=0.8), cue(leon, delay=2.2, face=M["K_Block"], turn=0.6)]),
    # Leon: shoulders drop (sad idle, kept while Kane answers).
    line("리온", "나도 전부 기억나는 건 아니야. 그래서 확인하려는 거야.", C["OverKaneToLeon"], 3.8, [
        cue(leon, a=L_SAD, loop=True)]),
    # Kane: yelling in anger.
    line("케인", "난 그날을 한 번도 잊은 적 없어. 그런데 넌 기억이 안 난다는 말뿐이야?", C["OverLeonToKane"], 5.2, [
        cue(kane, a=K_YELL, start=1.0, end=6.8)]),
    # Leon: looks down and away.
    line("", "……", C["LeonClose"], 2.6, [cue(leon, a=L_LOOKDOWN)], nosub=True),
    # Leon: both hands open, asking.
    line("리온", "내 말만 믿으라는 게 아니야. 안에 있는 기록을 같이 보자는 거야.", C["OverKaneToLeon"], 4.4, [
        cue(leon, delay=0.2, a=L_ASK2)]),
    # Kane: slow head shake "no", then the order.
    line("케인", "네가 다시 만지게 둘 순 없어. 물러서.", C["OverLeonToKane"], 3.2, [cue(kane, a=K_SHAKE)]),
    line("", "(리온이 케인의 팔을 밀어내는 순간, 케인이 반사적으로 리온을 밀친다)", C["PushWide"], 1.9, [
        cue(leon, move=M["L_Step"], move_time=0.35),
        cue(kane, delay=0.3, a=PUSH_ATT), cue(leon, delay=0.36, a=PUSH_VIC, hold=True),
        cue(None, delay=0.75, sound=SND_SHOVE, vol=0.8)], nosub=True),
    line("", "(리온이 계단 아래 리허설장으로 밀려난다)", C["FallRoom"], 1.9, [
        cue(leon, move=M["L_FallA"]), cue(leon, move=M["L_Fall"], move_time=0.75, move_anim=STUMBLE, face_move=False)], nosub=True),
    line("", "(케인이 내려와 출입 제어판을 누른다 — 안전 셔터가 내려온다)", C["Shutter"], 6.4, [
        cue(kane, move=M["K_StairFoot"], move_time=2.4),
        cue(kane, delay=2.45, move=M["K_Panel"], move_time=0.9),
        cue(kane, delay=3.4, a=PRESS_ANIM),
        cue(None, delay=4.0, flag="kane_push"),
        # 2026-12-12 (feedback: guard came too suddenly): Leon first gets his breath back, head down, then looks up at Kane
        cue(leon, delay=0.2, a=L_SAD, loop=True),
        cue(leon, delay=2.6, face=kane, turn=1.0)], nosub=True),
    line("ECHO 시스템", "움직임 감지. 전투 구역 활성화.", C["ArenaWide"], 3.4, [
        cue(kane, move=M["K_Fight"], move_time=5.2, a=STANCE, loop=True),
        cue(leon, delay=0.6, move=M["L_Fight"], move_time=3.4, a=L_SAD, loop=True)], style=unreal.BBLineStyle.MACHINE),
    line("케인", "이번엔 도망가지 마.", C["OverLeonFight"], 2.8),
    # a silent beat on Leon's face: he does not want this fight
    line("", "……", C["OverKaneFight"], 2.0, [cue(leon, a=L_LOOKDOWN, end=1.9, hold=True)], nosub=True),
    # ...and only at the end of his answer he raises his guard
    line("리온", "도망치러 온 거 아니야.", C["OverKaneFight"], 3.2, [
        cue(leon, a=IDLE, loop=True), cue(leon, delay=1.5, a=STANCE, loop=True)]),
    line("", "(전투 시작)", None, 1.5, [cue(leon, hide=leon)], nosub=True, cine=False, player_view=True, blend=1.4),
]

act = A["Act_KaneAppear"]
act.set_editor_property("delay", 0.0)
act.set_editor_property("show_actors", [kane])
act.set_editor_property("move_actor", kane)
act.set_editor_property("move_target", M["K_Dark"])
act.set_editor_property("lines", L)
act.set_editor_property("flags_to_set", ["kane_fight_start"])
act.set_editor_property("objective", "케인을 제압하세요")
act.set_editor_property("lock_player", True)

push = A["Act_KanePush"]          # now only the shutter moment: red lights, work light off, player to the fight mark
push.set_editor_property("move_actor", None)
push.set_editor_property("move_target", None)
push.set_editor_property("anim_actor", None)
push.set_editor_property("actor_anim", None)
push.set_editor_property("lines", [])
push.set_editor_property("flags_to_set", [])
push.set_editor_property("objective", "")
push.set_editor_property("lines_delay", 0.0)
push.set_editor_property("delay", 0.5)   # lights start once the shutter is on its way down

for g in ("Gate_KaneStairs", "Gate_KaneSpine"):
    A[g].set_editor_property("roll_up", True)
    A[g].set_editor_property("move_time", 1.4)

# Stair shutter wider: the old 229 cm panel left a gap at the right of the stair opening (feedback 2026-12-11).
# 2026-12-12: light still leaked: both shutters now reach the 702 cm ceiling, and the corridor (spine) shutter reaches
# the north corner (wall at y -1118; it stopped 88 cm short).
_SH = (702.0 - 117.0) / 2.0 / 1.3 + 2.0
A["Gate_KaneStairs"].set_editor_property("extent", unreal.Vector(12, 120, _SH))
_sp = A["Gate_KaneSpine"]; _l = _sp.get_actor_location()
_sp.set_actor_location(unreal.Vector(_l.x, (-1110.0 - 1529.0) / 2.0, _l.z), False, False)
_sp.set_editor_property("extent", unreal.Vector(12, (1529.0 - 1110.0) / 2.0 / 1.3, _SH))
for g in ("Gate_KaneStairs", "Gate_KaneSpine"):
    # set_editor_property does not rerun OnConstruction (the Panel kept its old scale): nudge the actor.
    at = A[g].get_actor_location()
    A[g].set_actor_location(at + unreal.Vector(0, 0, 1), False, False)
    A[g].set_actor_location(at, False, False)

les.save_current_level()
print("CS03 placed:", len(L), "lines,", sum(len(l.get_editor_property("cues")) for l in L), "cues")
# [AI] 끝
