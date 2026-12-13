# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-13) Cutscene 07: main-stage reunion (flow file section 9), rebuilt from scratch.
# Run order: mixamo07_import -> mixamo07_retarget -> cs07_anims -> sfx_cs07_make -> cs07_props -> this.  Re-runnable.
#
# Who they are in this scene (the acting follows this):
#  - Leon: blamed for 3 years, just saw the record that clears him. More hurt by Eve's silence than relieved. Holds it in:
#    keeps his distance, short questions, looks away instead of raising his voice. No hug.
#  - Eve: guilt (her system failed) and fear. Hears him but cannot turn at once; hands freeze on the keys, then a slow turn.
#    Looks down / holds herself while apologising. Gets her confidence back only when she explains the records and the gear.
#  - Kane: acts instead of talking. Stops drumming when Leon arrives, lets them talk, then lays the sticks on the snare and
#    walks over, looks at Eve a long moment, then puts the feelings off ("later") and steers to the records. Before he says
#    "let's tell each other what's going on this time" he tests the emergency stop himself: trust after checking.
# Reference (see handover 55): Life is Strange: True Colors - short lines, long reaction shots and small gestures;
# Hi-Fi Rush - motion landing on the beat (here only the monitor pulsing at the rehearsal song's 138 BPM).
#
# The whole scene is Act_Reunion1 (F on Spot_MeetEve -> stage_center_reached). Act_Reunion2 / 3 are switched off.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
FOLDER = "Story/CS07"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith(("CS07_M_", "CS07_Cam_", "CS07_Fill", "CS07_Swell")):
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
IDLE = anim(AN + "Retargeted/MM_Idle_Mixamo")      # (handover 59) every clip a character plays is swapped for its arm-clearance version (cs07_clearance, see cue())
WALK = anim(AN + "Retargeted/MF_Unarmed_Walk_Fwd_Mixamo")
STAND = IDLE                                       # Eve too (Standing_Idle bent her elbows outward)
DRUMSIT = anim(AN + "BB_Kane_DrumSit")
PRESS = anim(AN + "Story/BB_Kane_PressButton")      # reach + finger on a button at 0.6 s
ASK1 = anim(MX3 + "L_Talk_AskOneHand")              # one hand out ~0.5-2.5 s
EXPLAIN = anim(MX3 + "L_Talk_Explain")              # hands active 2.0-7.0 s
LOOKDOWN = anim(MX3 + "L_LookDown")                 # looks down and away
SAD = anim(MX3 + "L_SadIdle")
ARMS = anim(MX3 + "K_Angry_Idle")                   # arms crossed
LOOKAWAY = anim(MX3 + "K_LookAway")                 # head turns aside 0.3-1.2 s
KEYS = anim(C7 + "BB_Eve_KeysStand")
TURN = anim(C7 + "BB_Eve_TurnRight_IP")             # 1.2 s, the cue turns the actor
BASHFUL = anim(C7 + "MX_E_Bashful")                 # hands together in front, shifting weight 2-8 s
NOD_E = anim(C7 + "MX_E_ThoughtfulNod")
POINT = anim(C7 + "MX_E_PointArmBent")              # arm up 0.6-2.0 s
LOOKAROUND = anim(C7 + "MX_L_LookingAround")
HARDNOD = anim(C7 + "MX_L_HardNod")
SIT2STAND = anim(C7 + "BB_Kane_SitToStand_IP")      # 2.27 s
THUMB = anim(C7 + "MX_K_ThumbBehind")               # thumb over the shoulder 0.9-1.8 s
# (2026-12-13 feedback) slower in-place walk whose feet match the travel (BBCue.MoveAnimSpeed sets its rate), a real button
# press for Kane and more variety for Eve (she only had the Bashful sway).
WALKS = anim(C7 + "MX_A_WalkSlow")                  # 172 cm/s at rate 1 (planted-foot speed, measured)
WS = 172.0
BUTTON = anim(C7 + "MX_K_ButtonPush")               # right index lands on a top-facing button at 1.37 s (hand 33 cm ahead, 112 cm up)
NERVOUS = anim(C7 + "MX_E_NervousLook")             # glances around, hands restless (4.5 s)
REJECTED = anim(C7 + "MX_E_Rejected")               # shoulders drop, head down (4.8 s)
ASK2 = anim(MX3 + "L_Talk_AskTwoHands")             # both hands open, a worried question
SITLISTEN = anim(C7 + "BB_Kane_SitListen")          # on the throne, sticks on his knees, breathing, head turned to Leon and Eve
AGREE = anim(C7 + "MX_E_Agreeing")                  # small yes nods (1.8 s)
RELIEVED = anim(C7 + "MX_E_Relieved")               # a deep breath out (3.0 s)
SHRUG = anim(C7 + "MX_E_Shrug")                     # "we don't know yet" (2.0 s)
THINK = anim(C7 + "MX_E_Thinking")                  # hand to chin (4.2 s)


def sfx(n):
    return anim("/Game/BeatBreaker/Audio/Sfx/" + n)


S_STEP, S_STICKS, S_MON, S_ESTOP, S_UI = sfx("SW_CS07_Step"), sfx("SW_CS07_SticksDown"), sfx("SW_CS07_MonitorOn"), sfx("SW_CS07_EStopTest"), sfx("SW_BB_UIConfirm")

leon, eve, kane = A["Leon_CS04"], A["Eve_StandIn"], A["Kane_StandIn"]
SCR = {k: A["CS07_Screen_" + k] for k in ("Timeline", "Tracks", "Safety")}
LAMP = A["CS07_EStop_Lamp"]
SNARE = [A["CS07_SnareStick_0"], A["CS07_SnareStick_1"]]
STICKS = [A["KaneStick_R"], A["KaneStick_L"]]
KEYBOARD = A["EveKeys_Body"]
FLOOR = 117.0


def mark(label, x, y, face_yaw, z=FLOOR):
    """face_yaw = where the character looks (the Mixamo meshes face actor +Y, so actor yaw = face - 90)"""
    a = eas.spawn_actor_from_class(unreal.TargetPoint, V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=face_yaw - 90.0))
    a.set_actor_label("CS07_M_" + label)
    a.set_folder_path(FOLDER)
    return a


def yaw_to(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    return (dx / l, dy / l)


def right(d):
    return (-d[1], d[0])


# ---------------- marks ----------------
E0 = (11228.0, 585.0)          # Eve behind her keyboard (faces the audience, -X)
ET = (11252.0, 498.0)          # (2026-12-13) she steps out from behind the keyboard to talk: 47 cm clear of it (gestures sank into the keys)
L0 = (11120.0, 110.0)          # Leon stops here first, ~4.9 m from her
d_le = unit(L0, E0)
L1 = (L0[0] + d_le[0] * 60, L0[1] + d_le[1] * 60)     # one step closer
LIN = (L0[0] - d_le[0] * 130, L0[1] - d_le[1] * 130)  # walks in from here
K_TH = A["TP_KaneDrums"].get_actor_location()          # drum throne (riser z 147)
K1 = (11355.0, 290.0)          # Kane joins: the upstage corner of the triangle
SCREEN = A["CS07_Screen_Timeline"].get_actor_location()
E1 = (11262.0, 540.0)          # Eve beside her monitor
ESTOP = (11482.0, 30.0, 229.5)   # button top (cs07_props: housing set into the pedestal)
# Kane at the REHEARSAL READY pedestal, placed so MX_K_ButtonPush's fingertip (local 4.6 right?, 34.1 ahead at contact) lands on
# the button: facing +X, the local offset becomes (+34.1, -4.6) in the world.
KDEV = (ESTOP[0] - 34.1, ESTOP[1] + 4.6)

m_lin = mark("LeonIn", LIN[0], LIN[1], yaw_to(LIN, E0))
m_l0 = mark("Leon0", L0[0], L0[1], yaw_to(L0, E0))
m_l1 = mark("Leon1", L1[0], L1[1], yaw_to(L1, E0))
m_e0 = mark("Eve0", E0[0], E0[1], 180.0)
m_et = mark("EveTalk", ET[0], ET[1], yaw_to(ET, L1))
m_e1 = mark("Eve1", E1[0], E1[1], yaw_to(E1, (SCREEN.x, SCREEN.y)))
m_k1 = mark("Kane1", K1[0], K1[1], yaw_to(K1, E0))
m_kdev = mark("KaneDev", KDEV[0], KDEV[1], 0.0)
m_end = mark("PlayerEnd", L1[0], L1[1], yaw_to(L1, (11300.0, 330.0)) + 90.0, z=FLOOR + 92.0)   # the player pawn faces +X (not +Y) and its capsule centre is 92 cm up (a floor-level target makes the teleport fail)
m_screen = mark("ScreenLook", SCREEN.x, SCREEN.y, 0.0, SCREEN.z)
BTN = A["CS07_EStop_Button"]
bl = BTN.get_actor_location()
# (handover 59: Kane jumped back onto the throne at the end) he walks there like Eve: to the edge of the drum riser, up
# beside the throne, then sits down onto it (Act_ReunionFreeKane waits until he is there, see the wiring below)
# riser: Col_DrumRiser, a cylinder centre (11286,-514) radius 303, top z 147 (floor 117). Edge mark just outside the rim,
# then one quick step up onto it (no gliding through the lip)
# The kit (KaneDrums_11 bounds x 11172..11410) is on the -X side of the throne, a crash cymbal at the throne's +Y side, so he
# comes round behind it (+X) and sits down from behind
m_kedge = mark("KaneRiserEdge", 11500.0, -265.0, -130.0)
m_kstep = mark("KaneRiserStep", 11470.0, -300.0, -110.0, 147.0)
m_kside = mark("KaneThroneSide", K_TH.x + 52.0, K_TH.y, 180.0, K_TH.z)
m_btn_up = mark("BtnUp", bl.x, bl.y, 90.0, bl.z)
m_btn_dn = mark("BtnDown", bl.x, bl.y, 90.0, bl.z - 1.5)

# ---------------- cameras ----------------
HL = FLOOR + 158.0   # Leon / Kane eye height
HE = FLOOR + 152.0   # Eve


def cam(label, pos, look, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("CS07_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


s = right(d_le)            # all the over-shoulder shots stay on this side of the Leon-Eve line (180-degree rule)
d_el = (-d_le[0], -d_le[1])
mid = ((L0[0] + E0[0]) / 2, (L0[1] + E0[1]) / 2)
d_ke = unit(K1, E0)
d_ek = (-d_ke[0], -d_ke[1])
d_kl = unit(K1, L1)
d_ls = unit(L1, (SCREEN.x, SCREEN.y))
cen = ((L1[0] + E0[0] + K1[0]) / 3, (L1[1] + E0[1] + K1[1]) / 3)
lk = ((L1[0] + K1[0]) / 2, (L1[1] + K1[1]) / 2)
d_lks = unit(lk, (SCREEN.x, SCREEN.y))
d_ld = unit(L1, KDEV)
# (2026-12-13 feedback: "faces fill the frame") every close shot pulled back to a waist / chest-up framing: ~2.2 m and FOV 34-38
# instead of 1.0-1.35 m at FOV 22-30. From the step-out on (line 6) Eve stands at ET, so her shots aim there.
d_lt = unit(L1, ET)
d_tl = (-d_lt[0], -d_lt[1])
st = right(d_lt)
d_kt = unit(K1, ET)
d_tk = (-d_kt[0], -d_kt[1])
cen = ((L1[0] + ET[0] + K1[0]) / 3, (L1[1] + ET[1] + K1[1]) / 3)
C = {
    # A. reunion
    "Open": cam("Open", (L0[0] - d_le[0] * 200 + s[0] * 60, L0[1] - d_le[1] * 200 + s[1] * 60, FLOOR + 128), (E0[0], E0[1], FLOOR + 125), 40),
    "Keys": cam("Keys", (11060, 445, FLOOR + 132), (11195, 590, 215), 38),
    "EveFront": cam("EveFront", (11010, 420, FLOOR + 146), (E0[0], E0[1], FLOOR + 140), 36),
    "Gap": cam("Gap", (10360, 410, FLOOR + 150), (mid[0], mid[1], FLOOR + 105), 40),
    "OverEve": cam("OverEve", (E0[0] - d_el[0] * 125 + s[0] * 50, E0[1] - d_el[1] * 125 + s[1] * 50, FLOOR + 172), (L1[0], L1[1], HL - 10), 36),
    "OverLeon": cam("OverLeon", (L0[0] - d_le[0] * 135 + s[0] * 50, L0[1] - d_le[1] * 135 + s[1] * 50, FLOOR + 172), ((E0[0] + ET[0]) / 2, (E0[1] + ET[1]) / 2, HE - 12), 36),
    # stage: front edge x 10615, back wall x 11590, sides y +-1150 (top-down still, handover 55)
    "Step": cam("Step", (10640, 370, FLOOR + 150), (mid[0], mid[1], FLOOR + 112), 50),
    "EveClose": cam("EveClose", (ET[0] + d_tl[0] * 285 + st[0] * 55, ET[1] + d_tl[1] * 285 + st[1] * 55, HE - 12), (ET[0], ET[1], HE - 14), 36),
    "EveCloser": cam("EveCloser", (ET[0] + d_tl[0] * 230 + st[0] * 45, ET[1] + d_tl[1] * 230 + st[1] * 45, HE - 10), (ET[0], ET[1], HE - 10), 34),
    "LeonClose": cam("LeonClose", (L1[0] + d_lt[0] * 285 + st[0] * 55, L1[1] + d_lt[1] * 285 + st[1] * 55, HL - 16), (L1[0], L1[1], HL - 14), 36),
    # B. Kane joins
    "KaneWide": cam("KaneWide", (11000, -160, FLOOR + 150), (11363, -475, FLOOR + 98), 44),
    "KaneComes": cam("KaneComes", (11440, 720, FLOOR + 148), (11360, -100, FLOOR + 118), 40),   # he walks straight at the lens
    "KaneClose": cam("KaneClose", (K1[0] + d_kt[0] * 285 - right(d_kt)[0] * 55, K1[1] + d_kt[1] * 285 - right(d_kt)[1] * 55, HL - 12), (K1[0], K1[1], HL - 14), 36),
    "EveFromKane": cam("EveFromKane", (ET[0] + d_tk[0] * 175 + right(d_tk)[0] * 60, ET[1] + d_tk[1] * 175 + right(d_tk)[1] * 60, HE - 12), (ET[0], ET[1], HE - 14), 38),
    "Three": cam("Three", (10480, 330, FLOOR + 183), (cen[0], cen[1] - 8, FLOOR + 120), 38),
    # C. records
    # (handover 60) back a little and the screen higher in the frame: its bottom line stays clear of the subtitle box
    "Screen": cam("Screen", (SCREEN.x - 0.41 * 178 + 0.91 * 8, SCREEN.y - 0.91 * 178 - 0.41 * 8, SCREEN.z - 2), (SCREEN.x, SCREEN.y, SCREEN.z - 8), 40),
    # (handover 59) the split-tracks page: further back, the screen higher in the frame, so the subtitles do not cover it
    "ScreenWide": cam("ScreenWide", (SCREEN.x - 0.41 * 195 + 0.91 * 8, SCREEN.y - 0.91 * 195 - 0.41 * 8, SCREEN.z - 4), (SCREEN.x, SCREEN.y, SCREEN.z - 7), 43),
    "Behind": cam("Behind", (lk[0] - d_lks[0] * 175, lk[1] - d_lks[1] * 175, FLOOR + 192), (11298, 548, FLOOR + 135), 42),
    "LeonScreen": cam("LeonScreen", (L1[0] + d_ls[0] * 260 - right(d_ls)[0] * 50, L1[1] + d_ls[1] * 260 - right(d_ls)[1] * 50, HL - 12), (L1[0], L1[1], HL - 14), 36),
    "KaneMed": cam("KaneMed", (11289, 469, FLOOR + 150), (K1[0], K1[1], FLOOR + 138), 48),    # from Eve's side: the kit behind him (handover 59: wider, his head was cut)
    # D. e-stop and the promise: from his left side, his whole upper body, the arm and the pedestal in one frame
    "EStop": cam("EStop", (KDEV[0] + 27, KDEV[1] + 295, FLOOR + 158), (KDEV[0] + 20, KDEV[1], FLOOR + 123), 40),
    "OverLeonKane": cam("OverLeonKane", (L1[0] - d_ld[0] * 125 - right(d_ld)[0] * 50, L1[1] - d_ld[1] * 125 - right(d_ld)[1] * 50, FLOOR + 172), (KDEV[0], KDEV[1], HL - 10), 36),
    "EndMed": cam("EndMed", (10600, 190, FLOOR + 160), (11280, 250, FLOOR + 120), 44),
    "LeonNod": cam("LeonNod", (11330, 450, FLOOR + 155), (L1[0], L1[1], HL - 14), 32),    # from the upstage corner: Leon, nobody else
    "EndHigh": cam("EndHigh", (10470, 210, FLOOR + 600), (11280, 250, FLOOR + 80), 50),
}

# soft fill on the three faces (the stage is dark; only during the scene) and a blue swell at the end
fill = eas.spawn_actor_from_class(unreal.SpotLight, V(10930, 250, FLOOR + 430), unreal.MathLibrary.find_look_at_rotation(V(10930, 250, FLOOR + 430), V(cen[0], cen[1], FLOOR + 140)))
fill.set_actor_label("CS07_Fill")
fill.set_folder_path(FOLDER)
fc = fill.spot_light_component
fc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
fc.set_editor_property("intensity", 22.0)
fc.set_editor_property("light_color", unreal.Color(220, 200, 255, 255))
fc.set_editor_property("outer_cone_angle", 28.0)
fc.set_editor_property("inner_cone_angle", 14.0)
fc.set_editor_property("attenuation_radius", 1600.0)
fc.set_editor_property("cast_shadows", False)
fill.set_actor_hidden_in_game(True)
swell = eas.spawn_actor_from_class(unreal.SpotLight, V(cen[0], cen[1], FLOOR + 900), unreal.Rotator(roll=0, pitch=-90, yaw=0))
swell.set_actor_label("CS07_SwellBlue")
swell.set_folder_path(FOLDER)
sc = swell.spot_light_component
sc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
sc.set_editor_property("intensity", 140.0)
sc.set_editor_property("light_color", unreal.Color(70, 130, 255, 255))
sc.set_editor_property("outer_cone_angle", 30.0)
sc.set_editor_property("inner_cone_angle", 18.0)
sc.set_editor_property("attenuation_radius", 1400.0)
swell.set_actor_hidden_in_game(True)


# ---------------- line helpers (same as archive_scene_1212) ----------------
CLEAR_CODE = {"Leon_CS04": "L", "Eve_StandIn": "E", "Kane_StandIn": "K"}


def clear_version(actor, a):
    """(handover 59) the copy of clip a whose arms stay out of this character's clothes (cs07_clearance), if there is one"""
    if a is None or actor is None:
        return a
    code = CLEAR_CODE.get(actor.get_actor_label())
    pth = C7 + "Clear/" + a.get_name() + "_" + str(code)
    if code and unreal.EditorAssetLibrary.does_asset_exist(pth):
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
        move_anim = WALKS                       # (2026-12-13) every walk: the slow walk, its rate matched to the travel speed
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


def show_screen(k, delay=0.0):
    return [cue(SCR[o], delay=delay, hide=SCR[o]) for o in SCR if o != k] + [cue(SCR[k], delay=delay, show=SCR[k])]


LE, EV, KA = (lambda **kw: cue(leon, **kw)), (lambda **kw: cue(eve, **kw)), (lambda **kw: cue(kane, **kw))

E1F = unit(L1, E1)
d_1k = unit(E1, K1)
C["EveMonA"] = cam("EveMonA", (E1[0] - E1F[0] * 285 + right(E1F)[0] * 55, E1[1] - E1F[1] * 285 + right(E1F)[1] * 55, HE - 12), (E1[0], E1[1], HE - 14), 36)
C["EveMonK"] = cam("EveMonK", (E1[0] + d_1k[0] * 175 + right(d_1k)[0] * 60, E1[1] + d_1k[1] * 175 + right(d_1k)[1] * 60, HE - 12), (E1[0], E1[1], HE - 14), 38)

# (2026-12-13 feedback) walks use the slow walk at a matched rate (cue() fills it in); Eve steps out from behind the keyboard
# on line 6 (no more sinking into it) and gets a different gesture per beat; the monitor inserts hold 6.5-7 s so the
# screens can be read; Kane's e-stop press lands on the button (sound, lamp and button travel on the contact frame).
L = [
    # ======== A. the reunion ========
    # 1. behind Leon, across the stage: Eve at her keys under the violet work light. Leon walks the last steps in;
    #    the drums stop (Kane has seen him).
    line("", "(무대 반대편, 보라색 작업등 아래에서 이브가 장비를 정리하고 있다)", C["Open"], 4.2, [
        LE(move=m_lin, a=IDLE, loop=True), LE(show=leon), cue(fill, show=fill),
        LE(delay=0.05, move=m_l0, move_time=1.6, a=IDLE, loop=True),
        snd(S_STEP, 0.4, 0.55), snd(S_STEP, 1.25, 0.55), snd(S_STEP, 1.62, 0.35),
        EV(move=m_e0, a=KEYS, loop=True),
        # Kane on his throne with the sticks in his hands whatever ran before (a skipped or replayed scene could leave him elsewhere)
        KA(move=A["TP_KaneDrums"], a=DRUMSIT, loop=True, snap=False), cue(STICKS[0], show=STICKS[0]), cue(STICKS[1], show=STICKS[1]),
        cue(SNARE[0], hide=SNARE[0]), cue(SNARE[1], hide=SNARE[1]),
        # the drums stop when he sees Leon: sticks rest on his knees and he listens from the throne (not a frozen drum pose)
        KA(delay=1.7, a=SITLISTEN, loop=True, rate=0.5, snap=False)], blend=0.8, nosub=True),
    # 2. her hands on the keys ... they stop
    line("", "(발소리를 들은 이브가 손을 멈춘다)", C["Keys"], 2.4, [
        EV(delay=1.0, a=KEYS, start=3.0, end=3.06, hold=True)], nosub=True),
    # 3. her face: a beat with her eyes down, then the slow turn toward him; then she just stands there
    line("", "(이브가 고개를 들고, 천천히 돌아본다)", C["EveFront"], 3.4, [
        EV(delay=1.0, a=TURN, hold=True, rate=0.85), EV(delay=1.0, face=leon, turn=1.35),
        EV(delay=2.45, a=STAND, loop=True)], nosub=True),
    # 4. the gap: neither moves
    line("", "(두 사람은 곧바로 다가가지 않고, 잠시 서로를 바라본다)", C["Gap"], 2.8, [LE(face=eve, turn=0.4)], nosub=True),
    # 5. Leon, low voice, one hand comes up a little
    line("리온", "살아 있었으면… 왜 연락하지 않았어?", C["OverEve"], 3.6, [
        LE(delay=0.4, a=ASK1, start=0.3, end=2.4, rate=0.8)]),
    # 6. Eve comes out from behind the keyboard (two steps toward him), stops, looks down; her shoulders drop
    line("이브", "처음에는 무슨 말을 해야 할지 몰랐어. 내가 만든 시스템에서 사고가 났고, 너희까지 그렇게 됐으니까.", C["OverLeon"], 6.6, [
        EV(delay=0.3, move=m_et, move_time=1.3, a=STAND, loop=True), snd(S_STEP, 0.75, 0.3), snd(S_STEP, 1.5, 0.3),
        EV(delay=1.75, a=LOOKDOWN, end=2.4, hold=True, rate=0.85),
        EV(delay=3.7, a=REJECTED, start=0.8, end=4.6, hold=True, rate=0.9)]),
    # 7. Leon takes one step toward her; she lifts her head
    line("리온", "우린 네가 어떻게 됐는지도 몰랐어.", C["Step"], 3.4, [
        LE(delay=0.25, move=m_l1, move_time=0.9, a=IDLE, loop=True),
        snd(S_STEP, 0.55, 0.5), snd(S_STEP, 1.05, 0.4), LE(delay=1.2, face=eve, turn=0.3),
        EV(delay=0.9, a=STAND, loop=True), EV(delay=0.9, face=leon, turn=0.4)]),
    # 8. "I know. I'm sorry." small open hand, then her eyes drop again
    line("이브", "알아. 미안해. 기록을 찾아서 설명하면 될 거라고 생각했어. 그런데 시간이 지날수록 더 연락하기 어려워졌어.", C["EveClose"], 6.2, [
        EV(a=EXPLAIN, start=2.2, end=5.0, rate=0.75), EV(delay=3.9, a=LOOKDOWN, end=2.2, hold=True, rate=0.9)]),
    # 9. slow push in: she was afraid (restless, glancing away); on "the courage" she looks up and offers a hand
    line("이브", "겁이 났어. 최근에야 사고의 증거를 찾았고, 그제야 너희를 부를 용기가 났어.", C["EveCloser"], 5.6, [
        EV(delay=0.2, a=NERVOUS, start=0.2, end=3.0, rate=0.9), EV(delay=3.0, a=ASK1, start=0.4, end=2.2, rate=0.7)], blend=4.5),
    # 10. Leon looks down and away
    line("리온", "메시지 하나로 다 괜찮아지는 건 아니야.", C["LeonClose"], 3.8, [
        LE(delay=0.6, a=LOOKAWAY, end=1.2, hold=True, rate=0.7), EV(a=STAND, loop=True)]),
    # 11. she nods, small
    line("", "(이브가 고개를 끄덕인다)", C["EveClose"], 1.9, [EV(a=NOD_E, start=0.2, end=1.8)], nosub=True),
    # 12. and for the first time holds his eyes (standing straight; push in). Leon lifts his gaze.
    line("이브", "그렇게 생각하지 않아. 그래도 이번에는 직접 말하고 싶었어.", C["EveCloser"], 4.8, [
        EV(a=STAND, loop=True), LE(delay=0.3, a=IDLE, loop=True), LE(delay=0.3, face=eve, turn=0.5)], blend=4.2),
    # ======== B. Kane joins ========
    # 13. sticks laid flat on the snare (clack), Kane gets up from the throne and starts over; they both turn to him
    line("", "(드럼 쪽에서 스틱을 내려놓는 소리)", C["KaneWide"], 4.6, [
        snd(S_STICKS, 0.15, 0.8),
        cue(STICKS[0], delay=0.2, hide=STICKS[0]), cue(STICKS[1], delay=0.2, hide=STICKS[1]),
        cue(SNARE[0], delay=0.2, show=SNARE[0]), cue(SNARE[1], delay=0.2, show=SNARE[1]),
        KA(delay=0.3, a=SIT2STAND, hold=True, snap=False),
        KA(delay=2.5, move=m_k1, move_time=5.0, a=IDLE, loop=True),
        LE(delay=0.6, face=kane, turn=0.9), EV(delay=0.8, face=kane, turn=1.0)], nosub=True),
    # 14. he comes up (seen from Eve's side, Leon in the frame)
    line("", "(케인이 다가온다)", C["KaneComes"], 3.0, [], nosub=True),
    # 15. he stops and looks at her: she is alive
    line("", "(케인이 이브를 바라본다)", C["KaneClose"], 2.3, [KA(delay=0.15, face=eve, turn=0.6)], nosub=True),
    # 16. she braces for his anger: one deep breath
    line("", "(이브가 숨을 고른다)", C["EveFromKane"], 2.7, [EV(face=kane, turn=0.6), EV(delay=0.1, a=RELIEVED, start=0.2, end=2.8, hold=True)], nosub=True),
    # 17. he puts it off: arms crossed, looks to the monitor, not at her; she nods - yes, the records first
    line("케인", "왜 연락하지 않았는지는 나중에 더 얘기하자. 먼저 남은 기록부터 확인하자.", C["Three"], 5.0, [
        LE(face=kane, turn=0.5), KA(delay=0.3, a=ARMS, loop=True), KA(delay=2.9, face=m_screen, turn=0.8),
        EV(delay=0.4, a=STAND, loop=True), EV(delay=3.2, a=AGREE, end=1.8)]),
    # ======== C. the records ========
    # 18. Eve goes to her monitor and switches it on; the screen lights their faces
    line("", "(이브가 모니터를 켠다)", C["Behind"], 3.4, [
        EV(delay=0.1, move=m_e1, move_time=0.8, a=IDLE, loop=True), EV(delay=0.95, face=m_screen, turn=0.35),
        EV(delay=1.2, a=PRESS, end=0.8, hold=True), snd(S_MON, 1.75, 0.8)] + show_screen("Timeline", 1.8) + [
        LE(delay=1.9, face=m_screen, turn=0.8), KA(delay=2.0, face=m_screen, turn=0.8), EV(delay=2.3, a=IDLE, loop=True)], nosub=True),
    line("이브", "운영 서버에서 안전 제한을 해제한 것도, 리온이 대피로를 연 것도 확인됐어.", C["Screen"], 9.0, [
        EV(delay=0.3, a=POINT, start=0.3, end=2.3, rate=0.9)]),
    # 19. she turns back to them: what is still missing - a shrug, then a hand to her chin
    line("이브", "하지만 누가 왜 승인했는지, 마지막에 무슨 일이 있었는지는 아직 확인하지 못했어.", C["Behind"], 5.2, [
        EV(face=leon, turn=0.6), EV(delay=0.3, a=SHRUG, start=0.1, end=1.9), EV(delay=2.1, a=THINK, start=0.5, end=4.0, hold=True)]),
    line("리온", "남은 건 어떻게 확인하는데?", C["LeonScreen"], 3.0, [
        LE(face=eve, turn=0.5), LE(delay=0.3, a=ASK1, start=0.3, end=2.2), EV(a=IDLE, loop=True)]),
    # 20. the split tracks come up (held long enough to read); her plan, with both hands ("line them up")
    line("이브", "마지막 공연을 다시 해서 기준을 만드는 거야. 그걸 사고 당시 남은 기록과 비교하면 순서를 맞출 수 있어.", C["ScreenWide"], 9.0,
         show_screen("Tracks", 0.15) + [snd(S_UI, 0.15, 0.5)]),
    line("이브", "마지막 공연을 다시 해서 기준을 만드는 거야. 그걸 사고 당시 남은 기록과 비교하면 순서를 맞출 수 있어.", C["EveMonK"], 3.8, [
        EV(face=kane, turn=0.4), EV(a=EXPLAIN, start=2.6, end=6.0, rate=0.95)]),
    # 21. Kane, thumb over his shoulder at the kit
    line("케인", "내가 박자를 잡고, 리온이 동작을 재현하면?", C["KaneMed"], 3.6, [
        KA(face=eve, turn=0.4), KA(delay=0.3, a=THUMB, start=0.4, end=2.8, rate=0.9), EV(a=IDLE, loop=True)]),
    # 22. "yes - like that day, I'll be your opposite" - she nods and looks at Leon; he remembers (eyes down)
    line("이브", "응. 그날처럼 내가 상대역을 맡을게. 무대 장치도 내가 움직이고.", C["EveMonA"], 4.4, [
        EV(face=leon, turn=0.5), EV(delay=0.15, a=AGREE, end=1.8), EV(delay=1.9, a=STAND, loop=True), KA(a=IDLE, loop=True)]),
    line("", "(리온이 그날을 떠올린다)", C["LeonClose"], 2.0, [LE(a=LOOKDOWN, end=0.9, hold=True, rate=0.8)], nosub=True),
    # 23. Leon looks up at the rig over them ... and asks
    # (2026-12-13 feedback: the low shot up at the truss and back was confusing) one shot, the same camera as the line before:
    # he glances up at the rig, then back at Eve
    # (handover 59: looking around did not fit the line) he lifts his head from the memory, turns to Eve and asks with both
    # hands open, worried
    line("리온", "그날처럼 또 고장 나면?", C["LeonClose"], 3.8, [
        LE(face=eve, turn=0.6), LE(delay=0.25, a=ASK2, start=0.3, end=3.0, rate=0.9), LE(delay=3.2, a=IDLE, loop=True)]),
    # 24. the safety screen (held long enough to read)
    line("이브", "위험한 장치는 잠갔어. 필요한 신호만 연습용으로 재현할 거야. 이상이 생기면 바로 멈출 수 있어.", C["Screen"], 9.0,
         show_screen("Safety", 0.15) + [snd(S_UI, 0.15, 0.5)]),
    line("이브", "위험한 장치는 잠갔어. 필요한 신호만 연습용으로 재현할 거야. 이상이 생기면 바로 멈출 수 있어.", C["EveMonA"], 3.2, [
        EV(a=EXPLAIN, start=2.4, end=5.4, rate=0.9)]),
    # ======== D. Kane tests the e-stop, the promise ========
    line("", "(케인이 비상 정지 장치를 확인한다)", C["Three"], 2.4, [
        KA(delay=0.2, move=m_kdev, move_time=1.8, a=IDLE, loop=True),
        LE(delay=0.5, face=kane, turn=0.8), EV(delay=0.6, face=kane, turn=0.8)], nosub=True),
    # the finger lands on the button at 0.92 s (clip 1.37 s): click, the button goes down 1.5 cm, the red lamp; up again at 1.45 s
    line("", "(케인이 비상 정지 장치를 확인한다)", C["EStop"], 3.3, [
        KA(a=BUTTON, start=0.45, end=2.75, hold=True), snd(S_ESTOP, 0.9, 0.75),
        cue(BTN, delay=0.9, move=m_btn_dn, move_time=0.06, snap=False, face_move=False),
        cue(LAMP, delay=0.93, show=LAMP),
        cue(BTN, delay=1.45, move=m_btn_up, move_time=0.12, snap=False, face_move=False),
        cue(LAMP, delay=2.0, hide=LAMP), KA(delay=2.55, a=IDLE, loop=True)], nosub=True),
    # 25. he turns to Leon
    line("케인", "이번엔 서로 무슨 일이 있는지 말하면서 하자.", C["OverLeonKane"], 4.2, [
        KA(face=leon, turn=0.6), KA(delay=0.7, a=ASK1, start=0.3, end=2.3)]),
    # 26. Leon looks from one to the other ... nods
    line("", "(리온이 두 사람을 바라본다)", C["LeonClose"], 2.3, [LE(face=kane, turn=0.6), LE(delay=1.1, face=eve, turn=0.8)], nosub=True),
    line("리온", "좋아. 끝까지 확인하자.", C["LeonNod"], 2.6, [LE(face=m_k1, turn=0.5), LE(delay=0.5, a=HARDNOD, start=0.1, end=1.5)]),
    line("", "", C["EndMed"], 0.05, [], nosub=True),   # cut wide, then pull back and up
    # 27. pull back and up; the blue wash comes up on the three of them
    line("", "(세 사람이 무대 위에 선다)", C["EndHigh"], 3.4, [cue(swell, delay=0.15, show=swell)], blend=3.2, nosub=True),
    # back to play: Eve goes back to her keys (Act_ReunionFree keeps her playing), Kane goes back to the kit (Act_ReunionFreeKane)
    line("", "(조작 복귀)", None, 1.8, [
        LE(hide=leon), cue(fill, hide=fill), cue(swell, delay=1.0, hide=swell),
        EV(move=m_e0, move_time=1.0, a=IDLE, loop=True), EV(delay=1.05, face=KEYBOARD, turn=0.4),
        EV(delay=1.3, a=KEYS, loop=True),
        KA(delay=0.3, move=m_kedge, move_time=2.0, a=IDLE, loop=True),
        KA(delay=2.35, move=m_kstep, move_time=0.4, a=IDLE, loop=True),
        KA(delay=2.8, move=m_kside, move_time=1.3, a=IDLE, loop=True),
        KA(delay=4.15, move=A["TP_KaneDrums"], move_time=0.8, move_anim=DRUMSIT, a=DRUMSIT, loop=True, snap=False, face_move=False)],
        nosub=True, cine=False, player_view=True, blend=1.4),
]

# ---------------- wiring ----------------
r1 = A["Act_Reunion1"]
r1.set_editor_property("lines", L)
r1.set_editor_property("player_target", m_end)
r1.set_editor_property("player_view_yaw_offset", 15.0)   # camera a little to the right: Eve and her monitor in view
r1.set_editor_property("clear_objective", True)
r1.set_editor_property("flags_to_set", ["reunion_a", "reunion_b", "reunion_done"])
r1.set_editor_property("objective", "준비가 되면 무대 중앙 장치에서 마지막 리허설을 시작하세요")
for n in ("Act_Reunion2", "Act_Reunion3"):
    a = A[n]
    a.set_editor_property("trigger_flag", "cs07_never")
    a.set_editor_property("lines", [])
    a.set_editor_property("flags_to_set", [])
    a.set_editor_property("objective", "")

spot = A["Spot_MeetEve"]
spot.set_actor_location(V(11150, 270, 247), False, False)
spot.set_editor_property("trigger_extent", V(260, 300, 130))
spot.set_editor_property("prompt_text", "이브에게 말 걸기")

# Eve plays the keys while Leon comes up (from the moment she is on stage) and again in the free time after the scene
keysact = A.get("Act_CS07_EveKeys")
if keysact is None:
    keysact = eas.spawn_actor_from_class(unreal.load_class(None, "/Script/Asset_Test.BBFlagAction"), V(11228, 585, 600))
    keysact.set_actor_label("Act_CS07_EveKeys")
    keysact.set_folder_path(FOLDER)
keysact.set_editor_property("trigger_flag", "livelink_done")
keysact.set_editor_property("delay", A["Act_StageCast"].get_editor_property("delay") + 0.1)
keysact.set_editor_property("anim_actor", eve)
keysact.set_editor_property("actor_anim", KEYS)
keysact.set_editor_property("actor_anim_loop", True)
keysact.set_editor_property("lock_player", False)
fr = A["Act_ReunionFree"]
fr.set_editor_property("anim_actor", eve)
fr.set_editor_property("actor_anim", KEYS)
fr.set_editor_property("actor_anim_loop", True)
fk = A["Act_ReunionFreeKane"]
hl = [x for x in fk.get_editor_property("hide_actors") if x and x not in SNARE] + SNARE
fk.set_editor_property("hide_actors", hl)
# reunion_done comes at the end of the last line (1.8 s into it); Kane sits down 4.15 + 0.8 s into it: picks up the sticks then
fk.set_editor_property("delay", 4.15 + 0.8 - 1.8 + 0.2)

# (2026-12-13 feedback: no music on the stage) the equipment hum counted as "other music" and faded the stage track
# (SW_Area_DreamsBecomeReal) out for the whole scene: switched off, so the area music plays on (ducked under the subtitles)
hum = A.get("Act_CS07_Hum")
if hum:
    hum.set_editor_property("trigger_flag", "cs07_never")
for a in A.values():
    if a.get_class().get_name() == "BBAreaMusic":
        es = list(a.get_editor_property("entries"))      # (struct copies: change, then write the whole list back)
        for i, e in enumerate(es):
            m = e.get_editor_property("music")
            if m and m.get_name() == "SW_Area_DreamsBecomeReal":
                e.set_editor_property("volume", 0.65)
                es[i] = e
                print("stage music volume 0.65 on", a.get_actor_label())
        a.set_editor_property("entries", es)

les.save_current_level()
total = sum(l.get_editor_property("duration") for l in L)
print("cutscene 07: %d lines / %d cues, %.1f s fixed" % (len(L), sum(len(l.get_editor_property("cues")) for l in L), total))
print("L0 (%.0f,%.0f) L1 (%.0f,%.0f) K1 %s E1 %s screen (%.0f,%.0f,%.0f)" % (L0[0], L0[1], L1[0], L1[1], K1, E1, SCREEN.x, SCREEN.y, SCREEN.z))
# [AI] 끝
