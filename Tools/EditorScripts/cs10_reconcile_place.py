# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math, os
# (2026-12-13, handover 61) Flow file section 10, between the Eve fight and the 2-on-1:
#   "기록 대조 완료" -> the teammates' accident video (3 years ago, full screen) -> black -> Kane gets up from the drums,
#   walks down to Leon, hesitates, "넌 도망친 게 아니었네." ... Eve saves the record, apologises, Kane "이번엔 그렇게 하자.",
#   the unfinished melody, "사고 기록은 여기까지야…", "나머지는 우리가 끝내자." -> control back (objective: centre stage).
# Before this the whole stretch was subtitles over the player camera (user: "make all of it an animated cutscene").
#  - Act_RecordReplay: the record cards are gone; line 1 "기록 대조 완료" (the three look up at the stage screen), line 2 the video.
#  - Act_RecordBlackout: instant (the video ends on black) -> Act_Reconcile fades in on the cutscene below.
#  - Act_Melody: switched off (a BBFlagAction always restarts the conversation); the melody snippet is a cue sound here.
# Run after ch61_media_music (it makes MS_AccidentRecord). Re-runnable: CS10_M_* marks and CS10_Cam_* cameras are rebuilt.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
FOLDER = "Story/CS10"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith(("CS10_M_", "CS10_Cam_")):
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
WALK = anim(AN + "Retargeted/MF_Unarmed_Walk_Fwd_Mixamo")
WALKS = anim(C7 + "MX_A_WalkSlow")
WS = 172.0
DRUMSIT = anim(AN + "BB_Kane_DrumSit")
SITLISTEN = anim(C7 + "BB_Kane_SitListen")
SIT2STAND = anim(C7 + "BB_Kane_SitToStand_IP")       # 2.27 s
PRESS = anim(AN + "Story/BB_Kane_PressButton")
ASK1 = anim(MX3 + "L_Talk_AskOneHand")
EXPLAIN = anim(MX3 + "L_Talk_Explain")
LOOKDOWN = anim(MX3 + "L_LookDown")
LOOKAWAY = anim(MX3 + "K_LookAway")
HARDNOD = anim(C7 + "MX_L_HardNod")
REJECTED = anim(C7 + "MX_E_Rejected")
RELIEVED = anim(C7 + "MX_E_Relieved")
AGREE = anim(C7 + "MX_E_Agreeing")
POINT = anim(C7 + "MX_E_PointArmBent")


def sfx(n):
    return anim("/Game/BeatBreaker/Audio/Sfx/" + n)


S_STEP, S_STICKS, S_UI = sfx("SW_CS07_Step"), sfx("SW_CS07_SticksDown"), sfx("SW_BB_UIConfirm")

# the unfinished melody: the 2-on-1 song's last phrase, Exhilarate bars 88-96 without the final hit (Tools/Music_wav/Exhilarate_Melody.wav,
# make_exhilarate_melody.ps1) - the 2-on-1 then finishes it
t = unreal.AssetImportTask()
t.set_editor_property("filename", os.path.join(unreal.Paths.project_dir(), "Tools", "Music_wav", "Exhilarate_Melody.wav"))
t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Music")
t.set_editor_property("destination_name", "SW_Exhilarate_Melody")
t.set_editor_property("replace_existing", True)
t.set_editor_property("automated", True)
t.set_editor_property("save", True)
at.import_asset_tasks([t])
S_MELODY = unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Exhilarate_Melody")
S_MELODY.set_editor_property("sound_class_object", unreal.load_asset("/Game/BeatBreaker/Audio/SC_BB_Music"))
eal.save_loaded_asset(S_MELODY, False)
MS_ACC = unreal.load_asset("/Game/BeatBreaker/Movies/MS_AccidentRecord")

leon, eve, kane = A["Leon_CS04"], A["Eve_StandIn"], A["Kane_StandIn"]
SCR = {k: A["CS07_Screen_" + k] for k in ("Timeline", "Tracks", "Safety")}
SNARE = [A["CS07_SnareStick_0"], A["CS07_SnareStick_1"]]
STICKS = [A["KaneStick_R"], A["KaneStick_L"]]
FILL, SWELL = A["CS07_Fill"], A["CS07_SwellBlue"]
FLOOR = 117.0


def mark(label, x, y, face_yaw, z=FLOOR):
    """face_yaw = where the character looks (stand-in meshes face actor +Y: actor yaw = face - 90)"""
    a = eas.spawn_actor_from_class(unreal.TargetPoint, V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=face_yaw - 90.0))
    a.set_actor_label("CS10_M_" + label)
    a.set_folder_path(FOLDER)
    return a


def yaw_to(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    return (dx / l, dy / l)


def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("CS10_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


# ---------------- marks ----------------
SCREEN_BIG = (11630.0, 0.0, 560.0)     # StageScreen_Cover: the stage's back-wall screen
CEN = (11024.0, 0.0)                   # centre stage (Spot_FinalStart)
L = (10930.0, 170.0)                   # Leon after the fight
KS = (11035.0, 70.0)                   # Kane stops here, ~1.45 m in front of him
E0 = (11090.0, 300.0)                  # Eve after the fight (she was his opponent)
E1 = (11262.0, 540.0)                  # Eve at her monitor (as in cutscene 07)
d_ec = unit(E1, CEN)
EJ = (E1[0] + d_ec[0] * 90, E1[1] + d_ec[1] * 90)    # one step from the monitor toward the centre
K_TH = A["TP_KaneDrums"].get_actor_location()          # throne (riser z 147)
KSIDE = (K_TH.x + 52.0, K_TH.y)
KSTEP = (11470.0, -300.0)
KEDGE = (11500.0, -265.0)
SCRN = A["CS07_Screen_Timeline"].get_actor_location()

m_l = mark("Leon", L[0], L[1], yaw_to(L, SCREEN_BIG))
m_e0 = mark("Eve0", E0[0], E0[1], yaw_to(E0, SCREEN_BIG))
m_e1 = mark("Eve1", E1[0], E1[1], yaw_to(E1, (SCRN.x, SCRN.y)))
m_ej = mark("EveJoin", EJ[0], EJ[1], yaw_to(EJ, CEN))
m_ks = mark("KaneStop", KS[0], KS[1], yaw_to(KS, L))
m_kside = mark("KaneSide", KSIDE[0], KSIDE[1], yaw_to(KSIDE, KSTEP), K_TH.z)
m_kstep = mark("KaneStep", KSTEP[0], KSTEP[1], yaw_to(KSTEP, KEDGE), 147.0)
m_kedge = mark("KaneEdge", KEDGE[0], KEDGE[1], yaw_to(KEDGE, KS))
m_cen = mark("Centre", CEN[0], CEN[1], 0.0)
m_scr = mark("MonitorLook", SCRN.x, SCRN.y, 0.0, SCRN.z)
m_player = mark("PlayerEnd", L[0], L[1], yaw_to(L, CEN) + 90.0, z=FLOOR + 92.0)   # the pawn faces +X and its capsule centre is 92 cm up

# ---------------- cameras ----------------
d_lk = unit(L, KS)
pa = (-d_lk[1], d_lk[0])
if pa[0] > 0:                          # the audience side (-X) of the Leon-Kane line: every shot of the two stays on it
    pa = (-pa[0], -pa[1])
M = ((L[0] + KS[0]) / 2, (L[1] + KS[1]) / 2)
path_mid = ((KEDGE[0] + KS[0]) / 2, (KEDGE[1] + KS[1]) / 2)
d_lp = unit(L, path_mid)
d_ke = unit(KS, E1)
H = FLOOR + 148.0
C = {
    "Wide": cam("Wide", (10150, -40, FLOOR + 270), (11150, -40, FLOOR + 80), 50),
    "KaneStand": cam("KaneStand", (11050, -330, FLOOR + 253), (K_TH.x, K_TH.y + 30, K_TH.z + 120), 42),   # high: over the cymbals
    "KaneWalk": cam("KaneWalk", (L[0] - d_lp[0] * 150 - d_lp[1] * 45, L[1] - d_lp[1] * 150 + d_lp[0] * 45, FLOOR + 165), (path_mid[0], path_mid[1], FLOOR + 120), 44),
    "Two": cam("Two", (M[0] + pa[0] * 320, M[1] + pa[1] * 320, FLOOR + 150), (M[0], M[1], FLOOR + 140), 38),
    "KaneOTS": cam("KaneOTS", (L[0] - d_lk[0] * 120 + pa[0] * 42, L[1] - d_lk[1] * 120 + pa[1] * 42, FLOOR + 170), (KS[0], KS[1], H), 36),
    "LeonOTS": cam("LeonOTS", (KS[0] + d_lk[0] * 120 + pa[0] * 42, KS[1] + d_lk[1] * 120 + pa[1] * 42, FLOOR + 170), (L[0], L[1], H), 36),
    "KaneClose": cam("KaneClose", (KS[0] - d_lk[0] * 255 + pa[0] * 110, KS[1] - d_lk[1] * 255 + pa[1] * 110, FLOOR + 150), (KS[0], KS[1], FLOOR + 146), 34),
    "LeonClose": cam("LeonClose", (L[0] + d_lk[0] * 255 + pa[0] * 110, L[1] + d_lk[1] * 255 + pa[1] * 110, FLOOR + 150), (L[0], L[1], FLOOR + 150), 34),
    "KaneToEve": cam("KaneToEve", (KS[0] + d_ke[0] * 260 - d_ke[1] * 50, KS[1] + d_ke[1] * 260 + d_ke[0] * 50, FLOOR + 150), (KS[0], KS[1], FLOOR + 146), 36),
    "Wide2": cam("Wide2", (10450, 330, FLOOR + 190), ((L[0] + KS[0] + E1[0]) / 3, (L[1] + KS[1] + E1[1]) / 3, FLOOR + 120), 46),
    "EveCentre": cam("EveCentre", (E1[0] - d_ec[0] * 110 + d_ec[1] * 40, E1[1] - d_ec[1] * 110 - d_ec[0] * 40, FLOOR + 165), (CEN[0], CEN[1], FLOOR + 90), 48),
    "Three": cam("Three", (10520, 160, FLOOR + 175), ((L[0] + KS[0] + EJ[0]) / 3, (L[1] + KS[1] + EJ[1]) / 3, FLOOR + 120), 42),
}
C7C = {k: A["CS07_Cam_" + k] for k in ("KaneWide", "Screen", "EveMonA", "EndHigh")}

# ---------------- line helpers (as cs07_reunion_place) ----------------
CLEAR_CODE = {"Leon_CS04": "L", "Eve_StandIn": "E", "Kane_StandIn": "K"}


def clear_version(actor, a):
    if a is None or actor is None:
        return a
    code = CLEAR_CODE.get(actor.get_actor_label())
    pth = C7 + "Clear/" + a.get_name() + "_" + str(code)
    if code and eal.does_asset_exist(pth):
        return unreal.load_asset(pth)
    return a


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
    mp = move_anim.get_path_name() if move_anim is not None else ""
    c.set_editor_property("move_anim_speed", WS if mp == WALKS.get_path_name() else (280.0 if mp == WALK.get_path_name() else 0.0))
    c.set_editor_property("face_move", face_move)
    c.set_editor_property("snap_to_floor", snap)
    c.set_editor_property("anim", clear_version(actor, a))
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


def line(speaker, text, shot=None, dur=0.0, cues=(), style=S.PRESENT, blend=0.0, nosub=False, cine=True, player_view=False, movie=None, screen_cue=None):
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
    if movie:
        l.set_editor_property("movie", movie)
    if screen_cue:
        l.set_editor_property("screen_cue", screen_cue)
    return l


def show_screen(k, delay=0.0):
    return [cue(SCR[o], delay=delay, hide=SCR[o]) for o in SCR if o != k] + [cue(SCR[k], delay=delay, show=SCR[k])]


LE, EV, KA = (lambda **kw: cue(leon, **kw)), (lambda **kw: cue(eve, **kw)), (lambda **kw: cue(kane, **kw))


def steps(t0, n, gap=0.52, vol=0.4):
    return [snd(S_STEP, t0 + i * gap, vol) for i in range(n)]


# ======== Act_RecordReplay: "기록 대조 완료" -> the video ========
REC = [
    # the fight lights go down; the three turn to the stage screen (Kane still on the throne)
    line("", "기록 대조 완료", C7C["Screen"], 2.8, show_screen("Timeline") + [
        LE(move=m_l, a=IDLE, loop=True), LE(show=leon),
        EV(move=m_e0, a=IDLE, loop=True), EV(show=eve), KA(show=kane),      # the Eve fight leaves both stand-ins hidden
        KA(move=A["TP_KaneDrums"], a=SITLISTEN, loop=True, rate=0.5, snap=False),
        cue(STICKS[0], show=STICKS[0]), cue(STICKS[1], show=STICKS[1]), cue(SNARE[0], hide=SNARE[0]), cue(SNARE[1], hide=SNARE[1])],
        style=S.SYSTEM),
    # the teammates' video: 3 years ago, the last show, the accident, the original and the published records (1:29)
    line("", "[사고 영상] 3년 전 마지막 공연 · 안전 제한 해제 · 출력 241% · 비상구 개방 · 원본과 공개본 대조", None, 90.5, [
        cue(FILL, show=FILL)], style=S.SYSTEM, nosub=True, cine=True, movie=MS_ACC)   # cinematic: F does not skip it, Tab does,
]
rr = A["Act_RecordReplay"]
rr.set_editor_property("lines", REC)
rr.set_editor_property("lines_delay", 0.0)

# ======== Act_Reconcile: the scene ========
RC = [
    # 1. quiet: no music, the three get their breath back. Leon and Eve look down; Kane stares at the dark screen.
    line("", "(음악이 멈추고, 세 사람이 숨을 고르는 소리만 들린다)", C["Wide"], 4.0, [
        LE(move=m_l, a=IDLE, loop=True), EV(move=m_e0, a=IDLE, loop=True), LE(show=leon), EV(show=eve), KA(show=kane),
        LE(delay=0.6, a=LOOKDOWN, end=2.4, hold=True, rate=0.7), EV(delay=1.1, a=LOOKDOWN, end=2.2, hold=True, rate=0.75)], nosub=True),
    # 2. Kane lays the sticks on the snare and gets up from the throne, then comes round the kit and down off the riser
    line("", "(케인이 스틱을 내려놓고 드럼 자리에서 일어난다)", C["KaneStand"], 4.9, [
        snd(S_STICKS, 0.15, 0.8),
        cue(STICKS[0], delay=0.2, hide=STICKS[0]), cue(STICKS[1], delay=0.2, hide=STICKS[1]),
        cue(SNARE[0], delay=0.2, show=SNARE[0]), cue(SNARE[1], delay=0.2, show=SNARE[1]),
        KA(delay=0.3, a=SIT2STAND, hold=True, snap=False),
        KA(delay=2.6, move=m_kside, move_time=0.7, a=IDLE, loop=True),
        KA(delay=3.3, move=m_kstep, move_time=1.0, a=IDLE, loop=True),
        KA(delay=4.3, move=m_kedge, move_time=0.45, a=IDLE, loop=True)] + steps(2.9, 4, 0.45, 0.35), nosub=True),
    # 3. he walks over to Leon (over Leon's shoulder, Kane comes at the lens); Leon and Eve turn to him
    line("", "(케인이 리온에게 걸어온다)", C["KaneWalk"], 4.4, [
        KA(delay=0.6, move=m_ks, move_time=3.4, a=IDLE, loop=True),
        LE(delay=1.0, a=IDLE, loop=True), LE(delay=1.2, face=kane, turn=1.0), EV(delay=1.5, a=IDLE, loop=True), EV(delay=1.5, face=kane, turn=0.8)]
        + steps(0.9, 6, 0.55, 0.45), nosub=True),
    # 4. he stops in front of Leon ... looks aside, can't say it at once
    line("", "(케인이 리온 앞에 멈춰 서서, 잠시 말을 고른다)", C["Two"], 3.6, [
        KA(face=leon, turn=0.4), KA(delay=0.3, a=LOOKAWAY, start=0.2, end=1.4, hold=True, rate=0.55),
        KA(delay=2.5, face=leon, turn=0.4), KA(delay=2.5, a=IDLE, loop=True), LE(face=kane, turn=0.3)], nosub=True),
    line("케인", "넌 도망친 게 아니었네.", C["KaneOTS"], 3.4, [KA(a=IDLE, loop=True)]),
    line("리온", "너희를 두고 갈 생각은 없었어.", C["LeonOTS"], 3.6, [LE(delay=0.3, a=ASK1, start=0.3, end=2.2, rate=0.8)]),
    line("", "(케인이 고개를 숙인다)", C["KaneClose"], 2.4, [KA(delay=0.2, a=LOOKDOWN, end=2.2, hold=True, rate=0.8)], nosub=True),
    # his head comes up on "미안하다"
    line("케인", "확인하지도 않고 널 탓했어. 미안하다.", C["KaneClose"], 4.2, [KA(delay=2.3, a=IDLE, loop=True)]),
    # Leon looks away a moment; Eve slips back to her monitor behind them
    line("", "……", C["LeonClose"], 2.2, [
        LE(a=LOOKAWAY, end=1.2, hold=True, rate=0.7), LE(delay=1.7, face=kane, turn=0.4),
        EV(delay=0.2, move=m_e1, move_time=2.0, a=IDLE, loop=True), EV(delay=2.3, face=m_scr, turn=0.4)], nosub=True, style=S.SYSTEM),
    line("리온", "이제 알았으니까 됐어. 나도… 그날 내가 뭘 했는지 알게 됐고.", C["Two"], 5.2, [
        LE(a=IDLE, loop=True), LE(delay=3.7, a=HARDNOD, start=0.1, end=1.5), KA(delay=1.0, a=IDLE, loop=True)]),
    # Eve saves the restored record at her monitor
    line("ECHO 시스템", "복구 기록 저장 완료.", C7C["Screen"], 3.2, [EV(a=PRESS, end=0.8, hold=True), snd(S_UI, 0.5, 0.6)] + show_screen("Timeline", 0.5),
         style=S.MACHINE, screen_cue="restored"),
    # she turns to them: shoulders drop on the apology, then a breath - no more hiding
    line("이브", "연락하지 않은 것도, 혼자 해결하려고 한 것도 미안해. 앞으로는 숨기지 않을게.", C7C["EveMonA"], 6.4, [
        EV(face=leon, turn=0.6), EV(delay=0.4, a=REJECTED, start=0.8, end=3.0, hold=True, rate=0.9),
        EV(delay=3.6, a=RELIEVED, start=0.2, end=2.6), LE(face=eve, turn=0.8), KA(delay=0.5, face=eve, turn=0.8)]),
    line("케인", "이번엔 그렇게 하자.", C["KaneToEve"], 3.2, [KA(face=eve, turn=0.4), KA(delay=0.5, a=HARDNOD, start=0.1, end=1.5), EV(a=IDLE, loop=True)]),
    # the unfinished melody from her gear (the 2-on-1 song's last phrase, stops before the final hit)
    line("", "(장비에서 미완성 곡의 마지막 멜로디가 짧게 흘러나온다)", C["Wide2"], 5.0, [
        EV(face=m_scr, turn=0.4), EV(delay=0.3, a=PRESS, end=0.8, hold=True), snd(S_MELODY, 0.9, 0.8), cue(None, delay=0.9, flag="melody"),
        EV(delay=1.8, a=IDLE, loop=True), LE(delay=1.2, face=eve, turn=0.8), KA(delay=1.4, face=eve, turn=0.8)], nosub=True),
    line("이브", "사고 기록은 여기까지야. 그런데 우리 곡은 아직 안 끝났어.", C7C["EveMonA"], 5.0, [
        EV(face=leon, turn=0.5), EV(delay=0.2, a=EXPLAIN, start=2.2, end=4.6, rate=0.8)]),
    # she looks at the centre of the stage and takes a step toward it
    line("", "(이브가 무대 중앙을 바라본다)", C["EveCentre"], 2.8, [
        EV(face=m_cen, turn=0.8), EV(delay=0.9, move=m_ej, move_time=0.9, a=IDLE, loop=True), LE(delay=0.6, face=m_cen, turn=0.9), KA(delay=0.8, face=m_cen, turn=0.9)]
        + steps(1.1, 2, 0.45, 0.3), nosub=True),
    line("이브", "나머지는 우리가 끝내자.", C["Three"], 3.6, [
        EV(face=leon, turn=0.4), EV(delay=0.4, a=POINT, start=0.3, end=2.0, rate=0.9), EV(delay=2.4, a=IDLE, loop=True),
        LE(delay=1.4, face=eve, turn=0.4), LE(delay=1.6, a=HARDNOD, start=0.1, end=1.5), KA(delay=1.8, face=eve, turn=0.5)]),
    line("", "", C7C["EndHigh"], 3.0, [cue(SWELL, delay=0.15, show=SWELL)], blend=2.8, nosub=True),
    # back to play: Leon is the player again; Eve and Kane wait (Fight_Final takes them to their places)
    line("", "(조작 복귀)", None, 1.2, [LE(hide=leon), cue(FILL, hide=FILL), cue(SWELL, delay=1.0, hide=SWELL),
                                    KA(face=m_cen, turn=0.6), EV(face=m_cen, turn=0.6)],
         nosub=True, cine=False, player_view=True, blend=1.2),
]
rc = A["Act_Reconcile"]
rc.set_editor_property("lines", RC)
rc.set_editor_property("move_actor", None)
rc.set_editor_property("move_target", None)
rc.set_editor_property("anim_actor", None)          # the old version stood Kane up in an idle (MM_Idle) on the throne when it started
rc.set_editor_property("actor_anim", None)
rc.set_editor_property("fade_time", 2.0)
rc.set_editor_property("lines_delay", 0.6)
rc.set_editor_property("player_target", m_player)
rc.set_editor_property("clear_objective", True)
rc.set_editor_property("flags_to_set", ["melody", "final_ready"])
rc.set_editor_property("objective", "무대 중앙에서 마지막 곡을 완성하세요")

mel = A["Act_Melody"]
mel.set_editor_property("trigger_flag", "cs10_never")
mel.set_editor_property("lines", [])
mel.set_editor_property("music", None)
mel.set_editor_property("flags_to_set", [])
mel.set_editor_property("objective", "")

les.save_current_level()
print("record replay %d lines, reconcile %d lines / %d cues, %.1f s" % (len(REC), len(RC), sum(len(l.get_editor_property("cues")) for l in RC),
      sum(l.get_editor_property("duration") for l in RC)))
print("L", L, "KS", KS, "E1", E1, "EJ (%.0f,%.0f)" % EJ, "pa (%.2f,%.2f)" % pa)
# [AI] 끝
