# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-13, handover 63) The rehearsal start (Spot_RehearsalStart -> flag rehearsal_start -> Act_RehearsalStart) as an animated cutscene.
# Before: 7 subtitle lines over the player camera. Now (same words):
#   wide: work / house lights go down, Leon's blue spot comes up -> Kane raises his sticks -> Eve switches her gear on and walks to her
#   start mark -> Leon takes his stance -> Eve "기록 대조 시작할게. 준비됐어?" -> Kane "박자는 내가 잡을게." -> Leon "시작하자."
#   -> the stage screen opens (LAST ENCORE / REHEARSAL) -> back to play, the hint line, then eve_s1 starts Fight_Eve (Kane's stick count).
# Leon is the stand-in Leon_CS04 on TP_RionDuel (the pawn is moved there by the action and hidden while a shot is on).
# Re-runnable: CS08_M_* marks and CS08_Cam_* cameras are rebuilt.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
FOLDER = "Story/CS08"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith(("CS08_M_", "CS08_Cam_")):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def V(x, y, z):
    return unreal.Vector(x, y, z)


def anim(p):
    a = unreal.load_asset(p)
    if a is None:
        raise RuntimeError("missing " + p)
    return a


AN = "/Game/BeatBreaker/Characters/Anims/"
MX3 = AN + "Story/CS03/MX_"
C7 = AN + "Story/CS07/"
IDLE = anim(AN + "Retargeted/MM_Idle_Mixamo")
STANCE = anim(AN + "Fight/H2H_Idle_Mixamo")
WALKS = anim(C7 + "MX_A_WalkSlow")
WS = 172.0
DRUMSIT = anim(AN + "BB_Kane_DrumSit")
STICKCOUNT = anim(AN + "Story/CS10/BB_Kane_StickCount")
PRESS = anim(AN + "Story/BB_Kane_PressButton")
HARDNOD = anim(C7 + "MX_L_HardNod")
AGREE = anim(C7 + "MX_E_Agreeing")
EXPLAIN = anim(MX3 + "L_Talk_Explain")


def sfx(n):
    return anim("/Game/BeatBreaker/Audio/Sfx/" + n)


S_STEP, S_UI = sfx("SW_CS07_Step"), sfx("SW_BB_UIConfirm")

leon, eve, kane = A["Leon_CS04"], A["Eve_StandIn"], A["Kane_StandIn"]
STICKS = [A["KaneStick_R"], A["KaneStick_L"]]
COVER = A["StageScreen_Cover"]
FLOOR = 117.0
RD = A["TP_RionDuel"].get_actor_location()
ED = A["TP_EveDuel"].get_actor_location()
EW = A["Eve_StandIn"].get_actor_location()          # her work spot by the monitor (where cutscene 07 leaves her)
K_TH = A["TP_KaneDrums"].get_actor_location()
L = (RD.x, RD.y)
E = (ED.x, ED.y)


def yaw_to(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    return (dx / l, dy / l)


def mark(label, x, y, face_yaw, z=FLOOR):
    a = eas.spawn_actor_from_class(unreal.TargetPoint, V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=face_yaw - 90.0))
    a.set_actor_label("CS08_M_" + label)
    a.set_folder_path(FOLDER)
    return a


def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("CS08_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


m_leon = mark("Leon", L[0], L[1], yaw_to(L, E))
m_eve = mark("Eve", E[0], E[1], yaw_to(E, L))
m_mon = mark("EveMonitor", EW.x + 40.0, EW.y + 30.0, 0.0, FLOOR + 100.0)    # something to face: her gear
d = unit(L, E)                      # Leon -> Eve
side = (-d[1], d[0])
if side[0] > 0:                     # keep the cameras on the audience side (-X) of the Leon-Eve line
    side = (-side[0], -side[1])
M = ((L[0] + E[0]) / 2, (L[1] + E[1]) / 2)
C = {
    "Wide": cam("Wide", (10360, -150, FLOOR + 240), (11080, -20, FLOOR + 115), 62),
    "EveWalk": cam("EveWalk", (10640, 360, FLOOR + 150), ((EW.x + E[0]) / 2, (EW.y + E[1]) / 2, FLOOR + 110), 46),
    "LeonStance": cam("LeonStance", (L[0] + d[0] * 240 + side[0] * 90, L[1] + d[1] * 240 + side[1] * 90, FLOOR + 120), (L[0], L[1], FLOOR + 125), 40),
    "EveTalk": cam("EveTalk", (E[0] - d[0] * 190 + side[0] * 70, E[1] - d[1] * 190 + side[1] * 70, FLOOR + 150), (E[0], E[1], FLOOR + 140), 36),
    "LeonTalk": cam("LeonTalk", (L[0] + d[0] * 190 + side[0] * 70, L[1] + d[1] * 190 + side[1] * 70, FLOOR + 155), (L[0], L[1], FLOOR + 145), 36),
    "Screen": cam("Screen", (L[0] - d[0] * 260 + side[0] * 120, L[1] - d[1] * 260 + side[1] * 120, FLOOR + 95), (11630, 0, 520), 52),
}
C7C = {k: A["CS07_Cam_" + k] for k in ("EveMonA",)}
KANE_CAM = A["CS10_Cam_KaneStand"]   # high, over the cymbals onto the throne


def cue(actor=None, delay=0.0, move=None, move_time=0.0, move_anim=None, a=None, start=0.0, end=0.0, loop=False, hold=False,
        face=None, turn=0.35, show=None, hide=None, rate=1.0, flag=None, snap=True, face_move=True):
    c = unreal.BBCue()
    if flag:
        c.set_editor_property("set_flag", flag)
    c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move)
    c.set_editor_property("move_time", move_time)
    if move is not None and move_anim is None and move_time > 0.0 and actor is not None and actor.get_class().get_name() == "SkeletalMeshActor":
        move_anim = WALKS
    c.set_editor_property("move_anim", move_anim)
    c.set_editor_property("move_anim_speed", WS if move_anim is not None and move_anim.get_path_name() == WALKS.get_path_name() else 0.0)
    c.set_editor_property("face_move", face_move)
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


def snd(sw, delay=0.0, vol=1.0):
    c = cue(None, delay=delay)
    c.set_editor_property("sound", sw)
    c.set_editor_property("sound_volume", vol)
    return c


S = unreal.BBLineStyle


def line(speaker, text, shot=None, dur=0.0, cues=(), style=S.PRESENT, blend=0.0, nosub=False, cine=True, player_view=False):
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


LE, EV, KA = (lambda **kw: cue(leon, **kw)), (lambda **kw: cue(eve, **kw)), (lambda **kw: cue(kane, **kw))


def steps(t0, n, gap=0.5, vol=0.35):
    return [snd(S_STEP, t0 + i * gap, vol) for i in range(n)]


walk_t = math.hypot(E[0] - EW.x, E[1] - EW.y) / WS
RS = [
    # 1. the work light and the house lights go down (the action fades them over 2.4 s), Leon's blue spot comes up. Everyone in place.
    line("", "(작업등과 객석 조명이 어두워지고, 리온을 비추는 파란 조명이 켜진다)", C["Wide"], 4.2, [
        LE(move=m_leon, a=IDLE, loop=True), LE(show=leon), EV(show=eve), KA(show=kane),
        KA(move=A["TP_KaneDrums"], a=DRUMSIT, loop=True, snap=False),
        cue(STICKS[0], show=STICKS[0]), cue(STICKS[1], show=STICKS[1]),
        EV(a=IDLE, loop=True), EV(face=m_mon, turn=0.3)], nosub=True, blend=0.0),
    # 2. Kane stops playing and raises the sticks (the first half of his count move, held: the count itself follows in the fight intro)
    line("", "(케인이 드럼 스틱을 든다)", KANE_CAM, 2.6, [
        KA(delay=0.5, a=STICKCOUNT, start=0.0, end=0.5, hold=True, rate=0.6, snap=False)], nosub=True),
    # 3. Eve switches her gear on, then walks to her start mark
    line("", "(이브가 제어 장치를 켠다)", C7C["EveMonA"], 2.0, [
        EV(face=m_mon, turn=0.2), EV(delay=0.2, a=PRESS, end=0.8, hold=True), snd(S_UI, 0.75, 0.6)], nosub=True),
    line("", "(이브가 시작 위치에 선다)", C["EveWalk"], max(3.0, walk_t + 1.4), [
        EV(move=m_eve, move_time=walk_t, a=IDLE, loop=True), EV(delay=walk_t, face=leon, turn=0.5),
        EV(delay=walk_t + 0.4, a=STANCE, loop=True)] + steps(0.3, max(2, int(walk_t / 0.5)), 0.5, 0.3), nosub=True),
    # 4. Leon takes his stance
    line("", "(리온이 자세를 잡는다)", C["LeonStance"], 2.4, [
        LE(face=eve, turn=0.3), LE(delay=0.5, a=STANCE, loop=True)], nosub=True),
    line("이브", "기록 대조 시작할게. 준비됐어?", C["EveTalk"], 3.4, [
        EV(a=AGREE, start=0.2, end=1.8, rate=0.9), EV(delay=1.8, a=STANCE, loop=True)]),
    line("케인", "박자는 내가 잡을게.", KANE_CAM, 2.8, []),
    line("리온", "시작하자.", C["LeonTalk"], 2.6, [
        LE(a=HARDNOD, start=0.1, end=1.3), LE(delay=1.2, a=STANCE, loop=True)]),
    # 5. the stage screen opens behind them (the cover goes)
    line("", "무대 스크린 — LAST ENCORE  /  REHEARSAL      손상된 기록의 마지막 빈 구간", C["Screen"], 4.0, [
        cue(COVER, delay=0.4, hide=COVER), snd(S_UI, 0.4, 0.5)], style=S.SYSTEM, blend=0.0),
    # 6. back to play (the pawn already stands on TP_RionDuel) - the hint, then eve_s1 starts the fight intro
    line("", "공격과 회피로 공연을 이어가세요. 박자에 맞추면 더 정확한 기록을 확보할 수 있습니다.", None, 3.0,
         [LE(hide=leon), EV(face=leon, turn=0.3)], style=S.SYSTEM, cine=False, player_view=True, blend=0.8),
]
rs = A["Act_RehearsalStart"]
old = rs.get_editor_property("lines")
for i in (5, 6):
    if old and i < len(old):
        RS[-2 if i == 5 else -1].set_editor_property("style", old[i].get_editor_property("style"))
rs.set_editor_property("lines", RS)
rs.set_editor_property("hide_actors", [])            # the screen cover now goes in line 5
rs.set_editor_property("move_actor", None)            # Eve walks to TP_EveDuel in the cutscene
rs.set_editor_property("move_target", None)
rs.set_editor_property("lines_delay", 0.0)
rs.set_editor_property("light_fade_time", 2.4)
rs.set_editor_property("light_stagger", 0.35)
les.save_current_level()
print("rehearsal start %d lines / %d cues, %.1f s, eve walk %.1f s" % (len(RS), sum(len(l.get_editor_property("cues")) for l in RS),
      sum(l.get_editor_property("duration") for l in RS), walk_t))
# [AI] 끝
