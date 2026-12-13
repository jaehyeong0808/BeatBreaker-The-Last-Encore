# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-12) Archive terminal scene + Eve's live link: characters act to their lines (feedback: they stood still /
# Eve looped one motion). Run AFTER kane_aftermath_place (it re-creates Leon_CS04 and the CS04_FB_* flashback marks).
#  - Spot_ArchiveTerminal: Kane walks up and says what the records are (they are Eve's recovered accident logs, read to
#    find out whose command came first), then the 3 records (read at your own pace, F), with Kane / Leon reacting in
#    close-ups between them. Flashback: Leon at the console, Kane runs in and shouts, Leon answers and turns back,
#    looks at his hands. Last flashback: Kane holding the gear, Eve broadcasting.
#  - Act_LiveLink: Studio_Eve gets a gesture per line (ask / relief / apology looking down / explain / two hands /
#    reaches for the camera as the link drops), Kane and the Leon stand-in face the monitor and react; Kane then
#    tells Leon to keep the radio on and walks out.
# v4 (2026-12-12, user: the collapse was only in the subtitles): the flashbacks are staged with the collapse rig of
#    collapse_flashback_1212 (run it first) - one subtitle over several shots, each beat of the text gets its shot.

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
FOLDER = "Story/Archive1212"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("ARC_"):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

def V(x, y, z): return unreal.Vector(x, y, z)
def anim(p):
    a = unreal.load_asset(p)
    if a is None:
        raise RuntimeError("missing " + p)
    return a
AN = "/Game/BeatBreaker/Characters/Anims/"
MX = AN + "Story/CS03/MX_"
IDLE = anim(AN + "Retargeted/MM_Idle_Mixamo")
WALK = anim(AN + "Retargeted/MF_Unarmed_Walk_Fwd_Mixamo")
JOG = anim(AN + "Retargeted/MF_Unarmed_Jog_Fwd_Mixamo")
PRESS = anim(AN + "Story/BB_Kane_PressButton")          # reach + finger on a button at 0.6 s
URGENT = anim(AN + "Story/BB_Kane_UrgentShout")
STAND = anim(AN + "Fight/Standing_Idle_Mixamo")
TALK1 = anim(AN + "Fight/TalkGesture_Dramatic01_Mixamo")
TALK2 = anim(AN + "Fight/TalkGesture_Dramatic02_Mixamo")
ASK1 = anim(MX + "L_Talk_AskOneHand")                    # one hand out ~0.5-2.5 s
ASK2 = anim(MX + "L_Talk_AskTwoHands")
EXPLAIN = anim(MX + "L_Talk_Explain")                    # hands active 2.0-7.0 s
LOOKDOWN = anim(MX + "L_LookDown")
SHAKE = anim(MX + "K_HeadShake")

def spawn(cls, label, loc, yaw=0.0):
    a = eas.spawn_actor_from_class(cls, V(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("ARC_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c

def cue(actor=None, delay=0.0, move=None, move_time=0.0, move_anim=None, a=None, start=0.0, end=0.0, loop=False, hold=False,
        face=None, turn=0.35, show=None, hide=None, rate=1.0, flag=None):
    c = unreal.BBCue()
    if flag:
        c.set_editor_property("set_flag", flag)
    c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move)
    c.set_editor_property("move_time", move_time)
    c.set_editor_property("move_anim", move_anim)
    c.set_editor_property("face_move", True)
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

S = unreal.BBLineStyle
def line(speaker, text, shot=None, dur=0.0, cues=(), style=S.PRESENT, tag="", flash=False, player_view=False, blend=0.0,
         nosub=False, cine=True):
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

leon = A["Leon_CS04"]
kane = A["Kane_StandIn"]
FB_LEON, FB_KANE, FB_EVE = A["FB_Leon"], A["FB_Kane"], A["FB_Eve"]
FBM = {k: A["CS04_FB_M_" + k] for k in ("LeonPanel", "KaneStart", "KaneRun", "Console")}
monitor = A["LiveMonitor_Eve"]
studio_eve = A["Studio_Eve"]

# ---------------- marks: archive room floor z 234 ----------------
# (2026-12-12 v3) The desk was scaled to people size (archive_props_scale_1212): desk front x ~12140, desk top z 316,
# terminal screen centre ~(12082, 216, 375). Run that script first.
ARC_L = (12188.0, 238.0, 234.0)      # Leon (stand-in for the player) at the terminal, facing the desk (-X)
ARC_K = (12212.0, 132.0, 234.0)      # Kane at his left, turned to the screen
m_leon = spawn(unreal.TargetPoint, "ARC_M_Leon", ARC_L, 180.0 - 90.0)
m_kane = spawn(unreal.TargetPoint, "ARC_M_Kane", ARC_K, 160.0 - 90.0)
m_exit = spawn(unreal.TargetPoint, "ARC_M_KaneExit", (12871.0, -470.0, 234.0), -90.0 - 90.0)
HEAD = 234.0 + 160.0
SCREEN = (12084.0, 216.0, 374.0)

# ---------------- cameras ----------------
C = {
    "Wide": cam("Wide", (12800, -250, 440), (12260, 190, 320), 55),
    "Screen": cam("Screen", (12300, 196, 432), SCREEN, 40),                   # terminal screen, just over their heads
    # front shots from the desk corner (the desk is in front of them now, ~50 cm away)
    "KaneFront": cam("KaneFront", (12146, 12, 400), (ARC_K[0], ARC_K[1], HEAD), 40),
    # Leon turns to Kane on his line: film him from Kane's side (the old spot on his right only saw the back of his head)
    "LeonFront": cam("LeonFront", (12123, 78, 395), (ARC_L[0] + 6, ARC_L[1] - 5, HEAD - 14), 40),
    "OverLeon": cam("OverLeon", (ARC_L[0] + 35, ARC_L[1] + 80, 408), (ARC_K[0], ARC_K[1], HEAD), 40),   # over Leon -> Kane
    "OverKane": cam("OverKane", (ARC_K[0] + 30, ARC_K[1] - 85, 410), (ARC_L[0], ARC_L[1], HEAD - 4), 40),  # over Kane -> Leon
}
# flashback: Leon's face and hands, seen across the console
lp, cp = FBM["LeonPanel"].get_actor_location(), FBM["Console"].get_actor_location()
d = unreal.Vector(cp.x - lp.x, cp.y - lp.y, 0.0); d = d * (1.0 / max(d.length(), 1.0))
C["FB_LeonHands"] = cam("FB_LeonHands", (lp.x + d.x * 215 + d.y * 50, lp.y + d.y * 215 - d.x * 50, 117 + 190), (lp.x, lp.y, 117 + 135), 40)
FB_CAM_KANE = A["CS04_Cam_FB_Kane"]

CONSOLE = anim(AN + "Story/BB_Leon_ConsoleWork")       # (v5) leaning over the panel, both hands working (leon_console_anim_1212)
SLAM = anim(AN + "Story/BB_Leon_ConsoleSlam")          # (v5) slams the exit key at 0.5 s, flows into ConsoleWork at 1.5 s
BROADCAST = anim(AN + "Story/BB_Eve_BroadcastLoop")     # seamless talking hands
HOLDGEAR = anim(AN + "Story/BB_Kane_HoldGear")          # holding the falling gear up, straining


def fb_setup(kane_running=False):
    """Every flashback in this scene starts from the same staging (cues persist between flashbacks).
    v4 (collapse): Leon works the console fast (the loop at 1.7x - he is racing to open the exits, not calm)."""
    cs = [cue(FB_EVE, hide=FB_EVE), cue(FB_LEON, move=FBM["LeonPanel"], a=CONSOLE, loop=True)]
    if kane_running:
        # Kane runs in, slows, and shouts with the urgent gesture (the run blends into it)
        cs += [cue(FB_KANE, move=FBM["KaneStart"]),
               cue(FB_KANE, delay=2.0, move=FBM["KaneRun"], move_time=1.5, move_anim=JOG, a=URGENT, hold=True)]
    return cs


# ---------------- the collapse (collapse_flashback_1212 builds the FX_ actors; run it first) ----------------
FX = {k: v for k, v in A.items() if k.startswith("FX_")}
if not FX:
    raise RuntimeError("run collapse_flashback_1212 first (no FX_ actors)")
ALARM =unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_AlarmLong")
S_UNLOCK = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_DoorUnlock")
S_BEEP = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_UIConfirm")
NCROWD = len([k for k in FX if k.startswith("FX_Crowd_")])


def crowd_anims(c):
    """(v5) the crowd are Quaternius characters (crowd_import_1212), each with its own Run / Idle"""
    folder = c.skeletal_mesh_component.get_skeletal_mesh_asset().get_path_name().rsplit("/", 1)[0]
    run = idle = None
    for p in unreal.EditorAssetLibrary.list_assets(folder, True, False):
        n = p.split(".")[-1]
        if n.endswith("_Run"):
            run = anim(p.split(".")[0])
        elif n.endswith("_Idle"):
            idle = anim(p.split(".")[0])
    if run is None or idle is None:
        raise RuntimeError("crowd clips missing in " + folder)
    return run, idle


def snd(s, delay=0.0, vol=1.0):
    c = cue(None, delay=delay)
    c.set_editor_property("sound", s)
    c.set_editor_property("sound_volume", vol)
    return c


def fx_show(*labels, delay=0.0):
    return [cue(FX[l], delay=delay, show=FX[l]) for l in labels]


def fx_hide(*labels, delay=0.0):
    return [cue(FX[l], delay=delay, hide=FX[l]) for l in labels]


def crowd(t0, dur, src, dst, hide_at_end=False):
    """the audience runs from mark src to mark dst (S seats, Q in front of the exit, D through the door, L lane past Kane)"""
    cs = []
    for i in range(NCROWD):
        c = FX["FX_Crowd_%d" % i]
        dl = t0 + 0.07 * i
        mt = dur * (0.85 + 0.03 * (i % 5))
        run, idle = crowd_anims(c)
        cs += [cue(c, delay=dl, move=FX["FX_M_Crowd%d_%s" % (i, src)], a=run, loop=True), cue(c, delay=dl, show=c),
               cue(c, delay=dl + 0.02, move=FX["FX_M_Crowd%d_%s" % (i, dst)], move_time=mt, move_anim=run, a=run if hide_at_end else idle, loop=True)]
        if hide_at_end:
            cs.append(cue(c, delay=dl + 0.02 + mt, hide=c))
    return cs


COLLAPSE_SET = ["FX_TrussL", "FX_TrussR", "FX_TrussFall", "FX_ParFall1", "FX_ParFall2", "FX_Beacon1", "FX_Beacon2", "FX_Beacon3",
                "FX_HouseLights", "FX_ExitFrame", "FX_ExitGate", "FX_ExitSign", "FX_ConsoleTxtLocked", "FX_ConsoleBlink", "FX_TrussOverA"]
AFTER_SET = ["FX_TrussL", "FX_TrussR", "FX_TrussFallen", "FX_ParFallen1", "FX_ParFallen2", "FX_Beacon1", "FX_Beacon2", "FX_Beacon3",
             "FX_HouseLights", "FX_ExitFrame", "FX_ExitGate", "FX_ExitSign", "FX_ConsoleTxtOpen", "FX_ConsoleGreen", "FX_MicStand", "FX_BroadcastDesk"]

# ---------------- archive terminal ----------------
spot = A["Spot_ArchiveTerminal"]
# (2026-12-12 v2) The original lines are written here (from story2_place). The first version read them back from the
# actor, so every re-run shifted them by one: Leon's "잠깐…" ended up in the centre record panel as "사고 기록 2/3".
ORIG = [
    ("운영 서버 → 공연 시스템", "21:47:02   운영 서버 명령 수신\n21:47:02   안전 제한 해제 ·········· 적용됨\n21:47:05   무대 장치 출력  112% → 168% → 241%\n21:47:06   승인자 ·········· [손상됨]\n21:47:06   경고 내역 ········ [손상됨]"),
    ("케인", "잠깐… 이 명령이 먼저 들어왔다고?"),
    ("리온", "내가 제어 장치에 도착하기 전이야."),
    ("무대 제어 장치 조작 기록", "21:47:31   제어 장치 접속 — 리온\n21:47:33   비상 대피로 잠금 해제 요청\n21:47:36   무대 전원 차단 요청 ········ 실패\n21:47:40   비상 대피로 개방"),
    ("케인", "리온, 제어 장치에서 손 떼! 거기까지 무너지고 있어!"),
    ("리온", "아직 안 돼! 출구부터 열어야 해!"),
    ("", "(경고등. 제어판. 출구로 뛰어가는 관객들 — 리온이 자신의 손을 내려다본다)"),
    ("케인", "넌… 사람들을 내보내려고 했던 거야?"),
    ("리온", "그랬던 것 같아. 끝까지 확인하고 싶어."),
    ("공연 데이터  (보존: 이브)", "음악 · 무대 장치 · 공연자 동작 연결 데이터 ······ 남아 있음\n일부 기록의 시간 정보 ······ 손상 (순서를 맞출 수 없음)\n운영 통신 · 안전 제한 승인 내역 ······ 미복원\n사고 마지막 순간 영상 ······ 미복원\n\n부분 복구 완료   /   최종 구간 대조 필요"),
    ("", "(복원된 짧은 영상 — 무너지는 장비를 붙잡은 케인, 비상 방송을 이어가는 이브. 그리고 화면이 끊긴다)"),
]
def t(i): return ORIG[i][1]
REC_TAG = ["사고 기록  1 / 3   ·   이브가 복구한 운영 서버 로그",
           "사고 기록  2 / 3   ·   무대 제어 장치 로그 (리온의 조작)",
           "사고 기록  3 / 3   ·   이브가 보존한 공연 데이터"]
def rec(i, tag):
    return line(ORIG[i][0], ORIG[i][1], C["Screen"], -1.0, style=S.RECORD, tag=tag)

L = [
    # why the records: Kane says it before the first one comes up
    line("케인", "이브가 복구해 둔 사고 기록이야. 그날 어떤 명령이 먼저 들어왔는지 여기 남아 있어.", C["Wide"], 5.0, [
        cue(leon, move=m_leon, a=IDLE, loop=True), cue(leon, show=leon),
        cue(kane, delay=0.2, move=m_kane, move_time=2.6, move_anim=WALK, a=IDLE, loop=True)], blend=0.6),
    rec(0, REC_TAG[0]),
    # Kane leans in and points at the screen (v3: a little slower, then eases back to idle; every switch cross-fades)
    line("케인", t(1), C["KaneFront"], 3.2, [cue(kane, a=PRESS, end=0.8, hold=True, rate=0.85), cue(kane, delay=2.3, a=IDLE, loop=True)]),
    # Leon turns to him and explains, hands low
    line("리온", t(2), C["LeonFront"], 3.4, [cue(leon, face=kane, turn=0.6), cue(leon, delay=0.15, a=EXPLAIN, start=2.0, end=5.0, rate=0.9)]),
    rec(3, REC_TAG[1]),
    # ---- flashback (v4, collapse staged to the subtitles; one subtitle can run over several shots) ----
    # 0. no subtitle: alarm, red lights spin, the front truss breaks and swings down onto the stage, two lights fall,
    #    the audience runs for the exit (locked: red lamp), Leon racing at the console; Kane runs in at the end
    line("", "(경고음 — 무대 위 조명 트러스가 무너져 내린다)", FX["FX_Cam_Collapse"], 3.6,
         fb_setup(kane_running=True) + [snd(ALARM, vol=0.5)] + fx_show(*COLLAPSE_SET) + crowd(0.2, 3.3, "S", "Q"),
         style=S.SYSTEM, flash=True, nosub=True),
    # 1. Kane shouts (close) ... then over his shoulder: the truss above Leon's console gives way further (sparks, crash)
    line("케인", t(4), FB_CAM_KANE, 2.4, [], style=S.PAST_RECORD, flash=True),
    line("케인", t(4), FX["FX_Cam_OverKane"], 2.4, [], style=S.PAST_RECORD, flash=True),
    # 2. Leon snaps round, "not yet!", back to the console at once ... his hand hits the key: EXIT LOCKED -> OPEN
    line("리온", t(5), FX["FX_Cam_LeonFace"], 2.0, [
        cue(FB_LEON, face=FB_KANE, turn=0.25), cue(FB_LEON, a=ASK2, start=0.15, end=1.2, rate=1.25),
        cue(FB_LEON, delay=0.95, face=FBM["Console"], turn=0.3), cue(FB_LEON, delay=1.05, a=CONSOLE, loop=True)],
        style=S.PAST_RECORD, flash=True),
    line("리온", t(5), FX["FX_Cam_ConsoleTop"], 1.8, [
        # (v5) both hands racing over the panel, then the right hand slams the exit key (0.5 s into SLAM = 0.6 s)
        cue(FB_LEON, delay=0.1, a=SLAM), cue(FB_LEON, delay=1.6, a=CONSOLE, loop=True),
        snd(S_BEEP, delay=0.6, vol=0.8)]
        + fx_hide("FX_ConsoleTxtLocked", "FX_ConsoleBlink", delay=0.6)
        + fx_show("FX_ConsoleTxtOpen", "FX_ConsoleGreen", delay=0.6),
        style=S.PAST_RECORD, flash=True),
    # 3. "(경고등. 제어판. 출구로 뛰어가는 관객들 — 리온이 자신의 손을 내려다본다)" one shot per beat
    line("", t(6), FX["FX_Cam_Beacon"], 1.3, [], style=S.SYSTEM, flash=True),
    line("", t(6), FX["FX_Cam_ConsoleTop"], 1.3, [], style=S.SYSTEM, flash=True),
    # (v5) the exit gate (same door as the backstage corridor door) unlocks with its clack, slides open, the crowd pours out
    line("", t(6), FX["FX_Cam_Exit"], 2.8, [cue(None, delay=0.25, flag="fb_exit_open")] + crowd(1.05, 1.4, "Q", "D", hide_at_end=True),
         style=S.SYSTEM, flash=True),
    line("", t(6), C["FB_LeonHands"], 2.6, [cue(FB_LEON, a=LOOKDOWN, end=2.6, hold=True, rate=0.8)], style=S.SYSTEM, flash=True),
    # back in the archive: Kane turns to Leon, slow disbelieving head shake
    line("케인", t(7), C["OverLeon"], 3.6, [
        cue(kane, face=leon, turn=0.8), cue(leon, face=kane, turn=0.6), cue(kane, delay=0.7, a=SHAKE, end=2.6, rate=0.85)]),
    line("리온", t(8), C["OverKane"], 4.2, [
        cue(leon, a=LOOKDOWN, end=1.7, rate=0.9), cue(leon, delay=1.8, a=ASK1, start=0.2, end=2.6, rate=0.9), cue(kane, a=IDLE, loop=True)]),
    rec(9, REC_TAG[2]),
    # the restored clip (v4): Kane at the front edge of the stage holding up the truss tower that is falling over the exit
    # route, the audience running past below ... Eve in the wing at the broadcast mic ... wide, and the picture breaks up
    line("", t(10), FX["FX_Cam_KaneHoldB"], 2.8, [
        cue(FB_EVE, move=FX["FX_M_EveMic"], a=BROADCAST, loop=True), cue(FB_EVE, show=FB_EVE),
        cue(FB_KANE, move=FX["FX_M_KaneHold"], a=HOLDGEAR, loop=True),
        cue(FB_LEON, move=FBM["LeonPanel"], a=CONSOLE, loop=True),
        snd(ALARM, vol=0.35), cue(leon, hide=leon)] + fx_show("FX_Tower", *AFTER_SET) + crowd(0.0, 3.6, "L", "D", hide_at_end=True),
        style=S.SYSTEM, flash=True),
    line("", t(10), FX["FX_Cam_Eve"], 2.0, [], style=S.SYSTEM, flash=True),
    line("", t(10), FX["FX_Cam_Wide2"], 1.6, fx_show("FX_SignalCut"), style=S.SYSTEM, flash=True),
]
spot.set_editor_property("lines", L)

# ---------------- live link ----------------
act = A["Act_LiveLink"]
ORIG_LL = [
    "(꺼져 있던 옆 모니터가 켜진다 — 실시간 연결)",
    "거기까지 복구됐구나.",
    "이브? 지금 우리 보고 있는 거야?",
    "응. 둘 다 무사해서 다행이야.",
    "기록실 단말기가 켜져야만 연결할 수 있었어. 더 일찍 말 걸지 못해서 미안해.",
    "정말 너야? 지금 어디 있어?",
    "메인 무대 뒤 제어실. 마지막 기록을 확인할 준비가 됐어. 자세한 얘기는 직접 만나서 할게.",
    "기록실 옆 문을 열어 둘게. 나도 무대로 내려갈게. 거기서 만나자. 이번에는 셋이서 확인해야 해.",
    "(연결이 끊긴다. 기록실 옆문에 초록 불이 들어온다)",
    "난 드럼 장비 챙겨서 통로로 돌아갈게. 무전 켜 둬.",
]
def t(i): return ORIG_LL[i]
EV = lambda **kw: cue(studio_eve, **kw)
LL = [
    line("", t(0), A["Live_MonitorCam"], 3.0, [
        cue(leon, move=m_leon, a=IDLE, loop=True), cue(leon, show=leon), cue(kane, move=m_kane, a=IDLE, loop=True),
        cue(leon, delay=0.4, face=monitor, turn=0.8), cue(kane, delay=0.3, face=monitor, turn=0.8),
        EV(a=STAND, loop=True)], style=S.SYSTEM, blend=0.7),
    # (v3) Eve: calm, small gestures that fit each line, always easing back to the same standing idle (cross-fades;
    # the big theatrical TalkGesture_Dramatic clips are no longer used for her)
    line("이브", t(1), A["Live_MonitorCam"], 3.0, [EV(a=ASK1, start=0.3, end=2.3, rate=0.85), EV(delay=2.2, a=STAND, loop=True)], style=S.LIVE_LINK),
    line("케인", t(2), A["Live_Room"], 3.0, [cue(kane, delay=0.1, a=ASK1, start=0.2, end=2.4)]),
    # relief: soft open hands
    line("이브", t(3), A["Live_MonitorCam"], 3.2, [EV(a=EXPLAIN, start=2.0, end=4.2, rate=0.8), EV(delay=2.7, a=STAND, loop=True)], style=S.LIVE_LINK),
    # the apology: she looks down, then back up at them
    line("이브", t(4), A["Live_MonitorCam"], 5.2, [EV(a=LOOKDOWN, end=3.2, hold=True, rate=0.85), EV(delay=4.0, a=STAND, loop=True)], style=S.LIVE_LINK),
    line("리온", t(5), A["Live_Room"], 3.0, [cue(leon, delay=0.1, a=ASK2, start=0.15, end=2.4)]),
    # where she is: explains
    line("이브", t(6), A["Live_MonitorCam"], 5.6, [EV(a=EXPLAIN, start=2.0, end=6.6, rate=0.95), EV(delay=4.9, a=STAND, loop=True)], style=S.LIVE_LINK),
    # the plan, then both hands out on "이번에는 셋이서"
    line("이브", t(7), A["Live_MonitorCam"], 6.0, [EV(a=EXPLAIN, start=2.6, end=5.0, rate=0.9), EV(delay=3.0, a=ASK2, start=0.2, end=2.6),
                                                   EV(delay=5.5, a=STAND, loop=True)], style=S.LIVE_LINK),
    # the link drops: she reaches toward the camera
    line("", t(8), A["Live_MonitorCam"], 3.2, [EV(a=PRESS, end=0.9, hold=True)], style=S.SYSTEM),
    # Kane turns to Leon, says to keep the radio on, and heads out
    line("케인", t(9), C["OverLeon"], 4.2, [
        cue(kane, face=leon, turn=0.6), cue(leon, face=kane, turn=0.5), cue(kane, delay=0.5, a=ASK1, start=0.2, end=2.3),
        # (must arrive before the act ends: livelink_done then moves him to the drums, a running move would undo that)
        cue(kane, delay=2.6, move=m_exit, move_time=3.0, move_anim=JOG, a=IDLE, loop=True)]),
    line("", "(조작 복귀)", None, 1.8, [cue(leon, hide=leon), EV(a=STAND, loop=True)], nosub=True, cine=False, player_view=True, blend=1.2),
]
act.set_editor_property("lines", LL)
# (feedback 7: "드럼에 케인이 없다") Kane's walk-out above starts 2.6 s into his line and runs 3 s. Cues keep their own
# clock, so a player who presses F through the last lines ends the act first; Act_StageCast (on livelink_done) then
# sat Kane at the drums and the late walk-out pulled him back to the archive exit. StageCast now waits until any
# walk-out is over (2.6 + 3.0 s + margin; nobody gets from the archive to the stage that fast).
A["Act_StageCast"].set_editor_property("delay", 6.2)

les.save_current_level()
print("archive scene:", len(L), "lines /", sum(len(l.get_editor_property("cues")) for l in L), "cues;",
      "live link:", len(LL), "lines /", sum(len(l.get_editor_property("cues")) for l in LL), "cues")
# [AI] 끝
