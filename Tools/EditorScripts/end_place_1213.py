# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os
# (2026-12-13, handover 63) The ending after the 2-on-1, staged on OUR stage (user: the teammates' ending video was rendered in
# another program and its stage looked different; it comes straight after the 2-on-1, so stage and props must be the same).
# Story follows Tools/Reference/BeatBreaker_흐름.txt (마지막 공연 종료 → 짧은 대화 → 후일담) and the teammates' ending video:
#   the three stop centre stage · 케인 "이제야 끝났네." · 리온 "아니. 다시 시작할 수 있겠지." · wide of the three ·
#   "얼마 후" · LUMINA DAILY article (photo = a still of OUR collapse set) · the three putting the stage back in order
#   (Leon at the stage device / Kane at the drums / Eve at the keys) · the new ECHO poster (teammates' ECHO_Reunion.png) over the
#   torn old one in the backstage corridor, camera pulling back · credits (3 cards) · thank-you card → Act_Epilogue (F / Enter).
# Music: Act_EndMusic plays "Exhilarate" from the start on flag end_music ("얼마 후") — the in-game credits always used it.
# Pictures: Tools/Story_img/make_ending_cards.ps1 -> Tools/Story_img/Ending/*.png. Re-runnable (END_* rebuilt).
# Back to the teammates' video: Tools/ZoneA/ch63_record_mode (MODE = "video"); this script puts the engine version back.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
FOLDER = "Story/Ending1213"
DST = "/Game/BeatBreaker/Story/Ending1213"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("END_") or lab == "Act_EndMusic":
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def V(x, y, z): return unreal.Vector(x, y, z)
def R(p=0.0, y=0.0, r=0.0): return unreal.Rotator(roll=r, pitch=p, yaw=y)


def ld(p):
    a = unreal.load_asset(p)
    if a is None:
        raise RuntimeError("missing " + p)
    return a


S = unreal.BBLineStyle


def line(speaker, text, shot=None, dur=0.0, cues=(), style=S.PRESENT, blend=0.0, nosub=False, cine=True):
    l = unreal.BBLine()
    l.set_editor_property("speaker", speaker)
    l.set_editor_property("text", text)
    l.set_editor_property("style", style)
    l.set_editor_property("duration", dur)
    l.set_editor_property("shot", shot)
    l.set_editor_property("shot_blend", blend)
    l.set_editor_property("hide_player", shot is not None)
    l.set_editor_property("cues", list(cues))
    l.set_editor_property("cinematic", cine)
    l.set_editor_property("no_subtitle", nosub)
    return l


def cue(actor=None, delay=0.0, move=None, a=None, start=0.0, end=0.0, loop=False, hold=False, face=None, turn=0.35, show=None, hide=None,
        rate=1.0, flag=None, snap=True):
    c = unreal.BBCue()
    if flag:
        c.set_editor_property("set_flag", flag)
    c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move)
    c.set_editor_property("snap_to_floor", snap)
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
    return c


def show(*objs, delay=0.0):
    return [cue(o, delay=delay, show=o) for o in objs]


def hide(*objs, delay=0.0):
    return [cue(o, delay=delay, hide=o) for o in objs]


# ================= pictures =================
PNG = os.path.join(unreal.Paths.project_dir(), "Tools", "Story_img", "Ending")
NAMES = ["T_END_Later", "T_END_News", "T_END_Credits1", "T_END_Credits2", "T_END_Credits3", "T_END_Thanks", "T_END_Poster"]
tasks = []
for n in NAMES:
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(PNG, n + ".png"))
    t.set_editor_property("destination_path", DST)
    t.set_editor_property("destination_name", n)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
at.import_asset_tasks(tasks)
SCREEN_M = ld("/Game/BeatBreaker/Story/CS07/M_CS07_Screen")


def screen_mi(tex_name, bright=1.0):
    name = "MI_" + tex_name[2:]
    p = DST + "/" + name
    mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, SCREEN_M)
    mel.set_material_instance_texture_parameter_value(mi, "Tex", ld(DST + "/" + tex_name))
    mel.set_material_instance_scalar_parameter_value(mi, "Brightness", bright)
    mel.set_material_instance_scalar_parameter_value(mi, "PulseAmount", 0.0)
    eal.save_loaded_asset(mi, False)
    return mi


MI = {n: screen_mi(n, 0.9 if n == "T_END_Poster" else 1.0) for n in NAMES}
CUBE, PLANE = ld("/Engine/BasicShapes/Cube"), ld("/Engine/BasicShapes/Plane")
M_BLACK = ld("/Game/BeatBreaker/Story/Collapse1212/MI_FX_Black")


def place(label, mesh, mat, loc, rot, scale):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(mesh)
    c.set_material(0, mat)
    c.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(scale)
    a.set_actor_hidden_in_game(True)
    a.set_actor_enable_collision(False)
    return a


# card board for the ending, far above the map beside the accident record's (its own camera)
CARD = (10000.0, 3000.0, 30000.0)
BACK = place("END_CardBack", CUBE, M_BLACK, V(CARD[0] + 4, CARD[1], CARD[2]), R(), V(0.02, 9.0, 5.0))
CARDS = {}
for n in NAMES[:6]:
    CARDS[n] = place("END_" + n[6:], CUBE, MI[n], V(*CARD), R(), V(0.004, 3.2, 1.8))
# the new poster over the torn old one (same plane, 1.5 cm in front of it)
old = A["G_OldPoster"]
nrm = old.get_actor_up_vector()
ol = old.get_actor_location()
poster = place("END_NewPoster", PLANE, MI["T_END_Poster"], V(ol.x + nrm.x * 1.5, ol.y + nrm.y * 1.5, ol.z + nrm.z * 1.5), old.get_actor_rotation(), old.get_actor_scale3d())


def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("END_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


def mark(label, x, y, face_yaw, z=117.0):
    a = eas.spawn_actor_from_class(unreal.TargetPoint, V(x, y, z), R(y=face_yaw - 90.0))   # the cast's meshes face actor +Y
    a.set_actor_label("END_M_" + label)
    a.set_folder_path(FOLDER)
    return a


# the three after the last hit: Leon centre facing the audience, Kane and Eve either side facing him
mL = mark("Leon", 10990.0, 0.0, 180.0)
mK = mark("Kane", 11120.0, -205.0, 125.0)
mE = mark("Eve", 11120.0, 205.0, -125.0)
mLDev = mark("LeonDevice", 11415.0, 0.0, 0.0)
DEVICE = A["CS07_EStop_Housing"]          # the stage device (Spot_RehearsalStart) Leon works at


def cam_over(label, who, what, dist, h, look_h, side=0.0, fov=38):
    """camera on the far side of what (the drum kit, the keyboard) looking back at who's face"""
    w, t = who.get_actor_location(), what.get_actor_location()
    d = unreal.Vector(t.x - w.x, t.y - w.y, 0.0)
    n = (d.x * d.x + d.y * d.y) ** 0.5
    dx, dy = d.x / n, d.y / n
    return cam(label, (w.x + dx * dist - dy * side, w.y + dy * dist + dx * side, h), (w.x, w.y, look_h), fov)
PL = (ol.x + nrm.x * 1.5, ol.y + nrm.y * 1.5, ol.z + nrm.z * 1.5)
C = {
    "Wide": cam("Wide", (10420, -70, 300), (11080, 0, 200), 50),
    "Kane": cam("Kane", (10850, 110, 272), (11120, -205, 255), 30),
    "Leon": cam("Leon", (10760, -70, 262), (10990, 0, 250), 36),
    "High": cam("High", (10300, 0, 560), (11060, 0, 170), 52),
    "Card": cam("Card", (CARD[0] - 345.0, CARD[1], CARD[2]), CARD, 60),   # the whole 16:9 card inside the cinema bars
    "Device": cam("Device", (11400, -300, 255), (11445, 0, 205), 46),
    "Drums": cam_over("Drums", A["TP_KaneDrums"], A["KaneDrums_SnarePost"], 330, 335, 250, side=60, fov=40),
    "Keys": cam_over("Keys", A["TP_EveKeys"], A["EveKeys_Body"], 300, 265, 225, side=-50, fov=38),
    "PosterNear": cam("PosterNear", (PL[0] + nrm.x * 120, PL[1] + nrm.y * 120, PL[2] + nrm.z * 120 - 5), PL, 60),
    "PosterFar": cam("PosterFar", (PL[0] + nrm.x * 240 + 30, PL[1] + nrm.y * 240, PL[2] - 25), (PL[0], PL[1], PL[2] - 15), 58),
}

# ================= ending light =================
# (lighting is the user's call: KEY = 0 turns it off; 1 = B in Saved/TestShots/end_light_compare.jpg)
KEY = globals().pop("BB_END_KEY", 1.0)   # pop: the editor keeps Python globals between runs


def end_light(label, cls, loc, look, color, cd, radius, cone=None):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*loc), V(*look))
    a = eas.spawn_actor_from_class(cls, V(*loc), rot)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    lc = a.get_component_by_class(unreal.LightComponent)
    lc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_intensity(cd * KEY)
    lc.set_light_color(unreal.LinearColor(*color))
    lc.set_attenuation_radius(radius)
    lc.set_cast_shadows(False)
    if cone:
        lc.set_inner_cone_angle(cone[0])
        lc.set_outer_cone_angle(cone[1])
    a.set_actor_hidden_in_game(True)
    return a


KEYL = end_light("END_KeyLight", unreal.SpotLight, (10450, -120, 720), (11060, 0, 170), (1.0, 0.86, 0.72), 420.0, 2600.0, (18.0, 34.0))   # stage washes are ~300 cd
FILL = end_light("END_WorkLight", unreal.PointLight, (11250, 0, 560), (11250, 0, 0), (1.0, 0.9, 0.8), 140.0, 1500.0)

# ================= music =================
mus = eas.spawn_actor_from_class(unreal.BBFlagAction, V(11024.0, 0.0, 1495.0), R())
mus.set_actor_label("Act_EndMusic")
mus.set_folder_path(FOLDER)
mus.set_editor_property("trigger_flag", "end_music")
mus.set_editor_property("music", ld("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"))
mus.set_editor_property("music_volume", 0.45)
mus.set_editor_property("music_start_time", 0.0)
mus.set_editor_property("lock_player", False)

# ================= cast / clips =================
AN = "/Game/BeatBreaker/Characters/Anims/"
CL = AN + "Story/CS07/Clear/"
LEON, KANE, EVE = A["Leon_CS04"], A["Kane_StandIn"], A["Eve_StandIn"]
STICKS = [A["KaneStick_R"], A["KaneStick_L"]]
STANCE = ld(AN + "Fight/H2H_Idle_Mixamo")
IDLE_L, IDLE_K, IDLE_E = ld(CL + "MM_Idle_Mixamo_L"), ld(CL + "MM_Idle_Mixamo_K"), ld(CL + "MM_Idle_Mixamo_E")
LOOKAROUND = ld(AN + "Story/CS07/MX_L_LookingAround")
NOD = ld(CL + "MX_L_HardNod_L")
RELIEVED = ld(CL + "MX_E_Relieved_E")
THUMB = ld(CL + "MX_K_ThumbBehind_K")
CONSOLE = ld(AN + "Story/BB_Leon_ConsoleWork")
DRUM = ld(AN + "BB_Kane_DrumSit")
PIANO = ld(AN + "Story/CS07/MX_E_PianoRun")
SYS = S.SYSTEM

END = [
    # 1. the last hit is over: the three stand still centre stage, breathing
    line("", "(마지막 박자 — 세 사람이 동시에 멈춘다)", C["Wide"], 3.4, [
        cue(LEON, move=mL, a=STANCE, loop=True), cue(LEON, show=LEON), cue(KANE, move=mK, a=STANCE, loop=True), cue(EVE, move=mE, a=STANCE, loop=True)] + show(KANE, EVE)
        + hide(*STICKS) + show(KEYL) + [cue(LEON, delay=1.3, a=IDLE_L, loop=True), cue(EVE, delay=1.0, a=IDLE_E, loop=True), cue(KANE, delay=1.5, a=IDLE_K, loop=True),
                           cue(LEON, face=C["Wide"], turn=0.01), cue(KANE, face=mL, turn=0.01), cue(EVE, face=mL, turn=0.01),
                           cue(LEON, delay=2.0, face=mK, turn=0.6)], nosub=True),
    line("케인", "이제야 끝났네.", C["Kane"], 2.8, [cue(KANE, face=LEON, turn=0.3), cue(KANE, delay=0.2, a=THUMB, end=2.4, rate=1.0), cue(KANE, delay=2.5, a=IDLE_K, loop=True)]),
    line("리온", "아니. 다시 시작할 수 있겠지.", C["Leon"], 3.8, [cue(LEON, face=C["Leon"], turn=0.4), cue(LEON, a=LOOKAROUND, end=2.4, rate=1.1),
                                                          cue(LEON, delay=2.4, a=NOD, end=1.3)]),
    line("", "(세 사람이 서로를 바라본다)", C["High"], 4.0, [cue(EVE, a=RELIEVED, end=3.5), cue(LEON, a=IDLE_L, loop=True)], nosub=True, blend=3.2),
    # 2. some time later: the article
    line("", "얼마 후", C["Card"], 2.4, [cue(None, flag="end_music")] + show(BACK, CARDS["T_END_Later"]) + hide(KEYL),
         style=SYS, nosub=True),
    line("루미나 일보", "ECHO 공연장 사고, 3년 만에 원본 기록 공개", C["Card"], 7.0, hide(CARDS["T_END_Later"]) + show(CARDS["T_END_News"]), style=SYS, nosub=True),
    # 3. putting the stage back in order
    line("", "(리온은 무대 장치를 정리한다)", C["Device"], 3.6, hide(CARDS["T_END_News"], BACK) + show(KEYL, FILL) + [
        cue(LEON, move=mLDev, a=CONSOLE, loop=True, rate=0.9), cue(LEON, show=LEON), cue(LEON, face=DEVICE, turn=0.01),
        cue(KANE, move=A["TP_KaneDrums"], a=DRUM, loop=True, snap=False), cue(KANE, face=A["KaneDrums_SnarePost"], turn=0.01)]
        + show(*STICKS) + [cue(EVE, move=A["TP_EveKeys"], a=PIANO, loop=True), cue(EVE, face=A["EveKeys_Body"], turn=0.01)], nosub=True),
    line("", "(케인은 드럼을 손질한다)", C["Drums"], 3.6, [], nosub=True),
    line("", "(이브는 새 공연의 음악을 준비한다)", C["Keys"], 3.6, [], nosub=True),
    # 4. the new poster, camera pulling back
    line("", "(새로 붙인 ECHO 공연 포스터)", C["PosterNear"], 2.6, show(poster) + hide(KEYL, FILL), nosub=True),
    line("", "", C["PosterFar"], 5.0, [], nosub=True, blend=4.6),
    # 5. credits
    line("", "BEATBREAKER", C["Card"], 5.0, hide(poster) + show(BACK, CARDS["T_END_Credits1"]), style=SYS, nosub=True),
    line("", "음악", C["Card"], 6.0, hide(CARDS["T_END_Credits1"]) + show(CARDS["T_END_Credits2"]), style=SYS, nosub=True),
    line("", "에셋", C["Card"], 6.0, hide(CARDS["T_END_Credits2"]) + show(CARDS["T_END_Credits3"]), style=SYS, nosub=True),
    line("", "플레이해 주셔서 감사합니다", C["Card"], 4.5, hide(CARDS["T_END_Credits3"]) + show(CARDS["T_END_Thanks"]), style=SYS, nosub=True),
]
fe = A["Act_FinalEnd"]
fe.set_editor_property("lines", END)
# the last beat: blue, red and violet stage light together (흐름.txt)
fe.set_editor_property("lights_on", [A["StageWash_Red"], A["StageWash_Violet"], A["StageWash_Blue"]])
fe.set_editor_property("lights_off", [])
fe.set_editor_property("light_fade_time", 1.2)
les.save_current_level()
print("ending (engine): %d lines, %.1f s; poster normal (%.2f,%.2f,%.2f)" % (len(END), sum(l.get_editor_property("duration") for l in END), nrm.x, nrm.y, nrm.z))
# [AI] 끝
