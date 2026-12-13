# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math, os
# (2026-12-13, handover 63) The full accident record after the Eve fight, staged on OUR main stage (user: the teammates' video
# was rendered in another program and its stage looked different). Script / subtitles / clock times follow the teammates'
# "BeatBreaker_전체복구본_2v1_정전_v8.mp4" (f_title.ass). Built from the collapse rig of collapse_flashback_1212 (FX_*),
# the flashback cast FB_Leon / FB_Kane / FB_Eve, plus new ACC_* pieces made here:
#   stage amp rack (meter 96 -> 112 -> 168 -> 241 %), operations warning monitor (warning -> approved), amp sparks,
#   a light falling beside Eve in the blackout, console sparks (Leon's "악!"), blue emergency lights, dark (power cut) cameras,
#   two record cards (restored log / published log) on a card board far above the map with its own camera.
# Music: Act_AccMusic plays Exhilarate from bar 52 (the song the 2-on-1 finishes) on flag acc_music, stops on acc_power_cut
#   (an action, not a cue sound, so Tab stops it too).
# Back to the teammates' video: Tools/ZoneA/ch63_record_mode (MODE = "video"); this script puts the engine version back.
# Pictures: Tools/Story_img/make_accident_cards.ps1 -> Tools/Story_img/Accident/*.png. Re-runnable (ACC_* rebuilt).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
FOLDER = "Story/Accident1213"
DST = "/Game/BeatBreaker/Story/Accident1213"
FXTAG = "BBFlashbackFx"
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("ACC_") or lab == "Act_AccMusic":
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
AN = "/Game/BeatBreaker/Characters/Anims/"
C7 = AN + "Story/CS07/"


def line(speaker, text, shot=None, dur=0.0, cues=(), style=S.PRESENT, blend=0.0, nosub=False, cine=True, flash=False, movie=None):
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
    l.set_editor_property("flashback", flash)
    if movie:
        l.set_editor_property("movie", movie)
    return l


def cue(actor=None, delay=0.0, move=None, move_time=0.0, move_anim=None, a=None, start=0.0, end=0.0, loop=False, hold=False,
        face=None, turn=0.35, show=None, hide=None, rate=1.0, flag=None, snap=True):
    c = unreal.BBCue()
    if flag:
        c.set_editor_property("set_flag", flag)
    c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move)
    c.set_editor_property("move_time", move_time)
    c.set_editor_property("move_anim", move_anim)
    c.set_editor_property("face_move", True)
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


def snd(s, delay=0.0, vol=1.0):
    c = cue(None, delay=delay)
    c.set_editor_property("sound", s)
    c.set_editor_property("sound_volume", vol)
    return c


rr = A["Act_RecordReplay"]
STICKS = [A["KaneStick_R"], A["KaneStick_L"]]
leon_cs = A["Leon_CS04"]
REC0 = rr.get_editor_property("lines")[0]          # "기록 대조 완료" (cs10_reconcile_place)
if "기록 대조" not in REC0.get_editor_property("text"):
    raise RuntimeError("Act_RecordReplay line 0 is not '기록 대조 완료' - run cs10_reconcile_place first")

# ================= pictures =================
PNG = os.path.join(unreal.Paths.project_dir(), "Tools", "Story_img", "Accident")
NAMES = ["T_ACC_Amp0", "T_ACC_Amp1", "T_ACC_Amp2", "T_ACC_Amp3", "T_ACC_Warn", "T_ACC_Approve", "T_ACC_Record1", "T_ACC_Record2"]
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


def screen_mi(tex_name, bright=1.3, pulse=0.04):
    name = "MI_" + tex_name[2:]
    p = DST + "/" + name
    mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, SCREEN_M)
    mel.set_material_instance_texture_parameter_value(mi, "Tex", ld(DST + "/" + tex_name))
    mel.set_material_instance_scalar_parameter_value(mi, "Brightness", bright)
    mel.set_material_instance_scalar_parameter_value(mi, "PulseAmount", pulse)
    eal.save_loaded_asset(mi, False)
    return mi


MI = {n: screen_mi(n, 1.0 if "Record" in n else 1.35, 0.0 if "Record" in n else 0.05) for n in NAMES}
CUBE, CYL = ld("/Engine/BasicShapes/Cube"), ld("/Engine/BasicShapes/Cylinder")
CD = "/Game/BeatBreaker/Story/Collapse1212/"
PARB, PARL = ld(CD + "SM_FX_ParBody"), ld(CD + "SM_FX_ParLens")
M_DARK = ld("/Game/BeatBreaker/Story/CS07/MI_CS07_DarkMetal")
M_BLACK, M_SPARK = ld(CD + "MI_FX_Black"), ld(CD + "MI_FX_Spark")
S_CRASH, S_CRASH_S, S_METAL, S_DEBRIS = ld(CD + "SW_FX_Crash"), ld(CD + "SW_FX_CrashSmall"), ld(CD + "SW_FX_MetalHeavy_0"), ld(CD + "SW_FX_Debris_0")
S_STATIC = ld(CD + "SW_FX_SignalCutStatic")
ALARM = ld("/Game/BeatBreaker/Audio/Sfx/SW_BB_AlarmLong")
S_BEEP = ld("/Game/BeatBreaker/Audio/Sfx/SW_BB_UIConfirm")
E = unreal.BBFxEase
STAGE = 117.0


def tag(a, fx=True):
    a.set_folder_path(FOLDER)
    a.tags = [FXTAG] if fx else []
    a.set_actor_hidden_in_game(True)
    a.set_actor_enable_collision(False)
    return a


def box(label, mat, loc, scale, rot=(0, 0, 0), fx=True, mesh=None):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), R(*rot))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(mesh or CUBE)
    c.set_material(0, mat)
    c.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(V(*scale))
    return tag(a, fx)


def key(t, off=(0, 0, 0), rot=(0, 0, 0), ease=E.IN_OUT, sound=None, vol=1.0, shake=0.0, sparks=0):
    k = unreal.BBFxKey()
    k.set_editor_property("time", t)
    k.set_editor_property("offset", V(*off))
    k.set_editor_property("rotation", R(*rot))
    k.set_editor_property("ease", ease)
    k.set_editor_property("sound", sound)
    k.set_editor_property("sound_volume", vol)
    k.set_editor_property("shake", shake)
    k.set_editor_property("sparks", sparks)
    return k


def mover(label, loc, rot=(0, 0, 0), keys=(), **props):
    a = eas.spawn_actor_from_class(unreal.BBFxMover, V(*loc), R(*rot))
    a.set_actor_label(label)
    tag(a)
    a.set_editor_property("keys", list(keys))
    a.set_editor_property("spark_material", M_SPARK)
    for k, v in props.items():
        a.set_editor_property(k, v)
    return a


def attach(a, parent):
    a.attach_to_actor(parent, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)


def light(label, cls, loc, rot, color, intensity, radius, cone=None, parent=None):
    a = eas.spawn_actor_from_class(cls, V(*loc), R(*rot))
    a.set_actor_label(label)
    lc = a.get_component_by_class(unreal.LightComponent)
    lc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_intensity(intensity)
    lc.set_light_color(unreal.LinearColor(*color))
    lc.set_attenuation_radius(radius)
    lc.set_cast_shadows(False)
    if cone:
        lc.set_inner_cone_angle(cone[0])
        lc.set_outer_cone_angle(cone[1])
    tag(a)
    if parent is not None:
        attach(a, parent)
    return a


# ================= props =================
# stage amp rack in the stage-left wing, behind the drum riser, its meter facing the audience (-X)
AMP = (11545.0, -830.0)
box("ACC_AmpRack", M_DARK, (AMP[0], AMP[1], STAGE + 95), (0.62, 0.62, 1.9))
for i, n in enumerate(NAMES[:4]):
    box("ACC_AmpPanel%d" % i, MI[n], (AMP[0] - 32.0, AMP[1], STAGE + 140), (0.004, 0.54, 0.30))
# operations monitor on a stand next to it (angled to the stage)
MON = (11500.0, -650.0)
box("ACC_OpsStand", M_DARK, (MON[0], MON[1], STAGE + 70), (0.06, 0.06, 1.4), mesh=CYL)
box("ACC_OpsBack", M_DARK, (MON[0] + 3, MON[1], STAGE + 170), (0.05, 0.86, 0.5), rot=(0, -20, 0))
for n in ("T_ACC_Warn", "T_ACC_Approve"):
    box("ACC_" + n[6:], MI[n], (MON[0] - 0.5, MON[1] - 0.2, STAGE + 170), (0.004, 0.82, 0.46), rot=(0, -20, 0))
# amp sparks / smoke-less burst on the rack top
mover("ACC_AmpSpark", (AMP[0] - 20, AMP[1], STAGE + 190), keys=[
    key(0.0), key(0.15, sound=S_CRASH_S, vol=0.7, sparks=30, shake=0.2), key(0.7, sparks=18), key(1.2, sound=S_DEBRIS, vol=0.4, sparks=22)],
    spark_drip=3.0)
# blue emergency lights for the power cut
for i, (x, y, z) in enumerate([(10400, -900, 600), (10400, 900, 600), (11450, 0, 700)]):
    light("ACC_EmergBlue%d" % i, unreal.PointLight, (x, y, z), (0, 0, 0), (0.15, 0.3, 1.0), 420.0, 2600.0)
# a light that breaks off and crashes down beside Eve's broadcast mic
EVE_MIC = A["FX_M_EveMic"].get_actor_location()
top = 560.0
drop = STAGE + 14.0 - top
pe = mover("ACC_ParFallEve", (EVE_MIC.x - 60, EVE_MIC.y + 110, top), keys=[
    key(0.0), key(0.2, rot=(0, 0, 6), sound=S_DEBRIS, vol=0.6, sparks=10),
    key(0.75, off=(-30, 25, drop), rot=(84, 18, 38), ease=E.IN, sound=S_CRASH, vol=1.0, sparks=40, shake=0.7),
    key(0.9, off=(-36, 30, drop + 12), rot=(78, 22, 44), ease=E.OUT), key(1.05, off=(-39, 32, drop), rot=(88, 24, 40), ease=E.IN, sound=S_METAL, vol=0.5)],
    flicker_hz=12.0, flicker_min=0.0)
for part, mesh in (("Body", PARB), ("Lens", PARL)):
    m = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(EVE_MIC.x - 60, EVE_MIC.y + 110, top), R())
    m.set_actor_label("ACC_ParFallEve_" + part)
    m.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    m.static_mesh_component.set_static_mesh(mesh)
    tag(m)
    attach(m, pe)
light("ACC_ParFallEve_Spot", unreal.SpotLight, (EVE_MIC.x - 60, EVE_MIC.y + 110, top - 42), (-90, 0, 0), (1.0, 0.78, 0.55), 900.0, 1400.0, (14.0, 24.0), parent=pe)
# console sparks: Leon's hands on the panel when the power surges back ("악!")
CON = A["CS04_FB_ConsoleTop"].get_actor_location()
mover("ACC_ConsoleSpark", (CON.x - 10, CON.y - 10, CON.z + 10), keys=[
    key(0.0, sparks=20, sound=S_CRASH_S, vol=0.9, shake=0.5), key(0.25, sparks=35), key(0.6, sparks=15, sound=S_DEBRIS, vol=0.4)],
    spark_drip=6.0)
light("ACC_ConsoleFlash", unreal.PointLight, (CON.x - 20, CON.y - 20, CON.z + 30), (0, 0, 0), (0.7, 0.85, 1.0), 380.0, 500.0)   # stage lights are ~300 cd

# record card board, far above the map, with its own camera (not flashback FX: the cards come after the memory)
CARD = (10000.0, 0.0, 30000.0)
box("ACC_CardBack", M_BLACK, (CARD[0] + 4, CARD[1], CARD[2]), (0.02, 9.0, 5.0), fx=False)
for n in ("T_ACC_Record1", "T_ACC_Record2"):
    box("ACC_Card" + n[-1], MI[n], CARD, (0.004, 3.2, 1.8), fx=False)

# ================= cameras =================


def cam(label, pos, look, fov, dark=False):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label("ACC_Cam_" + label)
    c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    if dark:
        pp = cc.get_editor_property("post_process_settings")
        for k, v in (("override_auto_exposure_bias", True), ("auto_exposure_bias", -2.3), ("override_white_temp", True), ("white_temp", 10500.0),
                     ("override_color_saturation", True), ("color_saturation", unreal.Vector4(0.55, 0.55, 0.6, 1.0))):
            pp.set_editor_property(k, v)
        cc.set_editor_property("post_process_settings", pp)
        cc.set_editor_property("post_process_blend_weight", 1.0)
    return c


def cam_copy(label, src, dark=True):
    """the same framing as an existing camera, in the dark (power cut) look"""
    loc, rot = src.get_actor_location(), src.get_actor_rotation()
    fwd = rot.get_forward_vector()
    look = (loc.x + fwd.x * 500, loc.y + fwd.y * 500, loc.z + fwd.z * 500)
    return cam(label, (loc.x, loc.y, loc.z), look, src.camera_component.get_editor_property("field_of_view"), dark)


LS = (11000.0, -115.0)        # Leon's sparring mark (centre stage)
KS = (11000.0, 115.0)         # Kane's
crowd_s = [A["FX_M_Crowd%d_S" % i].get_actor_location() for i in range(10) if ("FX_M_Crowd%d_S" % i) in A]
cx = sum(p.x for p in crowd_s) / len(crowd_s); cy = sum(p.y for p in crowd_s) / len(crowd_s)
C = {
    "Open": cam("Open", (cx - 420, cy - 160, 235), (11050, 0, 185), 58),
    "Spar": cam("Spar", (10520, -40, STAGE + 150), (11000, 0, STAGE + 115), 40),
    "SparClose": cam("SparClose", (10760, -300, STAGE + 135), (11000, 20, STAGE + 125), 36),
    "Amp": cam("Amp", (AMP[0] - 150, AMP[1] + 40, STAGE + 150), (AMP[0] - 32, AMP[1], STAGE + 140), 30),
    "Ops": cam("Ops", (MON[0] - 140, MON[1] - 40, STAGE + 175), (MON[0], MON[1], STAGE + 170), 34),
    "Screen": cam("Screen", (10560, -220, STAGE + 120), (11630, 0, 560), 52),
    "Kane": cam("Kane", (10930, -260, STAGE + 150), (KS[0], KS[1], STAGE + 140), 36),
    "Leon": cam("Leon", (10930, 260, STAGE + 150), (LS[0], LS[1], STAGE + 140), 38),
    "TrussUp": cam("TrussUp", (10300, -520, 260), (10980, -330, 520), 50),
    "OverConsole": cam("OverConsole", (10900, -450, 240), (11330, -60, 330), 48),
    "EveLook": cam("EveLook", (11428, 330, STAGE + 165), (11228, 585, STAGE + 150), 40),
    "Card": cam("Card", (CARD[0] - 277.0, CARD[1], CARD[2]), CARD, 60),
}
C["DarkWide"] = cam_copy("DarkWide", A["FX_Cam_Wide2"])
C["DarkEve"] = cam_copy("DarkEve", A["FX_Cam_Eve"])
C["DarkKane"] = cam_copy("DarkKane", A["FX_Cam_KaneHoldB"])
C["DarkConsole"] = cam_copy("DarkConsole", A["FX_Cam_ConsoleTop"])
C["DarkExit"] = cam_copy("DarkExit", A["FX_Cam_Exit"])
C["DarkLeon"] = cam_copy("DarkLeon", A["FX_Cam_LeonFace"])
FXC = {k: A["FX_Cam_" + k] for k in ("ConsoleTop", "Collapse", "KaneHoldB", "LeonFace", "Eve")}
KEYS_CAM = A["CS07_Cam_Keys"]
END_CAM = A["CS08_Cam_Wide"]


def mark(label, x, y, face_yaw, z=STAGE):
    a = eas.spawn_actor_from_class(unreal.TargetPoint, V(x, y, z), R(y=face_yaw - 90.0))
    a.set_actor_label("ACC_M_" + label)
    a.set_folder_path(FOLDER)
    return a


m_ls = mark("LeonSpar", LS[0], LS[1], 90.0)
m_ks = mark("KaneSpar", KS[0], KS[1], -90.0)
m_screen = mark("ScreenLook", 11630.0, 0.0, 0.0, 560.0)
m_eve_keys = A["TP_EveKeys"]

# ================= music action =================
mus = eas.spawn_actor_from_class(unreal.BBFlagAction, V(10959.0, -400.0, 1300.0), R())
mus.set_actor_label("Act_AccMusic")
mus.set_folder_path(FOLDER)
mus.set_editor_property("trigger_flag", "acc_music")
mus.set_editor_property("music", ld("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"))
mus.set_editor_property("music_volume", 0.5)
mus.set_editor_property("music_start_time", 74.513)
mus.set_editor_property("music_stop_flag", "acc_power_cut")
mus.set_editor_property("lock_player", False)

# ================= the cast and their clips =================
FBL, FBK, FBE = A["FB_Leon"], A["FB_Kane"], A["FB_Eve"]
FBM = {k: A["CS04_FB_M_" + k] for k in ("LeonPanel", "Console")}
FX = {k: v for k, v in A.items() if k.startswith("FX_")}
ACC = {k: v for k, v in {a.get_actor_label(): a for a in eas.get_all_level_actors()}.items() if k.startswith("ACC_")}
IDLE = ld(AN + "Retargeted/MM_Idle_Mixamo")
JOG = ld(AN + "Retargeted/MF_Unarmed_Jog_Fwd_Mixamo")
STANCE = ld(AN + "Fight/H2H_Idle_Mixamo")
COMBO1, COMBO2 = ld(AN + "Fight/H2H_PunchCombo01_Mixamo"), ld(AN + "Fight/H2H_PunchCombo02_Mixamo")
KICK, ATK1 = ld(AN + "Mma_Kick"), ld(AN + "Fight/MM_Attack_01_Mixamo")
HR = AN + "Fight/HitReact/"
HR_A, HR_B, HR_MED, HR_HEAD, HR_HEAVY = (ld(HR + n) for n in ("BB_HR_Light_A", "BB_HR_Light_B", "BB_HR_Med", "BB_HR_Head", "BB_HR_Heavy"))
PIANO = ld(C7 + "MX_E_PianoRun")
SURPRISED = ld(AN + "Story/CS03/MX_L_Reacting_Surprised")
LOOKAWAY = ld(AN + "Story/CS03/MX_K_LookAway")
ASK1 = ld(AN + "Story/CS03/MX_L_Talk_AskOneHand")
ASK2 = ld(AN + "Story/CS03/MX_L_Talk_AskTwoHands")
DEFEAT = ld(AN + "Story/CS03/MX_K_DefeatFall")
CONSOLE = ld(AN + "Story/BB_Leon_ConsoleWork")
SLAM = ld(AN + "Story/BB_Leon_ConsoleSlam")
BROADCAST = ld(AN + "Story/BB_Eve_BroadcastLoop")
HOLDGEAR = ld(AN + "Story/BB_Kane_HoldGear")


def crowd_anims(c):
    folder = c.skeletal_mesh_component.get_skeletal_mesh_asset().get_path_name().rsplit("/", 1)[0]
    run = idle = None
    for p in eal.list_assets(folder, True, False):
        n = p.split(".")[-1]
        if n.endswith("_Run"):
            run = ld(p.split(".")[0])
        elif n.endswith("_Idle"):
            idle = ld(p.split(".")[0])
    return run, idle


NCROWD = len(crowd_s)


def crowd_at(mark_kind):
    cs = []
    for i in range(NCROWD):
        c = FX["FX_Crowd_%d" % i]
        run, idle = crowd_anims(c)
        cs += [cue(c, move=FX["FX_M_Crowd%d_%s" % (i, mark_kind)], a=idle, loop=True, face=m_ls), cue(c, show=c)]
    return cs


def crowd_run(t0, dur, src, dst, hide_at_end=False):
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


def show(*objs, delay=0.0):
    return [cue(o, delay=delay, show=o) for o in objs]


def hide(*objs, delay=0.0):
    return [cue(o, delay=delay, hide=o) for o in objs]


L_, K_, E_ = (lambda **kw: cue(FBL, **kw)), (lambda **kw: cue(FBK, **kw)), (lambda **kw: cue(FBE, **kw))
P = S.PAST_RECORD
amp = [ACC["ACC_AmpPanel%d" % i] for i in range(4)]
OPS_W, OPS_A = ACC["ACC_Warn"], ACC["ACC_Approve"]
COVER = A["StageScreen_Cover"]

ACCL = [
    # 1. three years ago, the last show: the audience, Leon and Kane's sparring act centre stage, Eve on the keys (Exhilarate)
    line("E C H O    /    LAST ENCORE", "3년 전, 마지막 공연", C["Open"], 6.0, [
        cue(None, flag="acc_music"), cue(leon_cs, hide=leon_cs)] + hide(*STICKS, A["CS07_Screen_Timeline"]) + [
        L_(move=m_ls, a=STANCE, loop=True), L_(show=FBL), K_(move=m_ks, a=STANCE, loop=True), K_(show=FBK),
        E_(move=m_eve_keys, a=PIANO, loop=True), E_(show=FBE)] + crowd_at("S") + show(amp[0]) + [
        L_(delay=1.4, a=COMBO1, rate=1.1), K_(delay=1.8, a=HR_A), K_(delay=2.6, a=STANCE, loop=True), L_(delay=3.0, a=STANCE, loop=True),
        K_(delay=3.6, a=KICK, rate=1.15), L_(delay=4.3, a=HR_B), L_(delay=5.2, a=STANCE, loop=True), K_(delay=5.0, a=STANCE, loop=True)],
        style=S.SYSTEM, flash=True),
    line("", "(무대 중앙에서 리온과 케인의 합 맞춘 대련 공연이 이어진다)", C["SparClose"], 4.6, [
        K_(delay=0.2, a=ATK1, rate=1.1), L_(delay=0.7, a=HR_MED), L_(delay=1.5, a=STANCE, loop=True), K_(delay=1.4, a=STANCE, loop=True),
        L_(delay=2.0, a=COMBO2, rate=1.1), K_(delay=2.45, a=HR_HEAD), K_(delay=3.5, a=STANCE, loop=True), L_(delay=3.6, a=STANCE, loop=True)],
        nosub=True, flash=True),
    # 2. operations: push the output; the system warns; the safety limit is lifted
    line("운영 책임자", "마지막 곡이야. 무대 효과 출력 더 올려.", C["Amp"], 3.0, hide(amp[0], delay=1.6) + show(amp[1], delay=1.6), style=P, flash=True),
    line("ECHO 시스템", "경고. 허용 출력 초과.", C["Ops"], 2.9, show(OPS_W) + [snd(S_BEEP, 0.1, 0.7), snd(S_BEEP, 0.5, 0.7), snd(S_BEEP, 0.9, 0.7)],
         style=S.MACHINE, flash=True),
    line("운영 책임자", "경고는 무시해. 안전 제한 해제 — 승인.", C["Ops"], 3.0, hide(OPS_W, delay=1.9) + show(OPS_A, delay=1.9) + [snd(S_BEEP, 1.9, 0.5)],
         style=P, flash=True),
    # 3. the stage screen glitches; the three notice
    line("", "(무대 스크린이 지지직거린다)", C["Screen"], 1.8, [snd(S_STATIC, 0.1, 0.5)]
         + show(COVER, delay=0.2) + hide(COVER, delay=0.32) + show(COVER, delay=0.55) + hide(COVER, delay=0.62) + show(COVER, delay=0.95) + hide(COVER, delay=1.15),
         nosub=True, flash=True),
    line("이브", "어라…?", C["EveLook"], 1.9, [E_(a=IDLE, loop=True), E_(face=m_screen, turn=0.4)], style=P, flash=True),
    line("케인", "뭐 문제 생겼나?", C["Kane"], 1.9, [K_(a=LOOKAWAY, start=0.2, end=1.6, hold=True, rate=0.9), L_(a=IDLE, loop=True)], style=P, flash=True),
    line("리온", "내가 제어판 쪽으로 가서 확인해 볼게!", C["Leon"], 2.3, [
        L_(face=FBK, turn=0.3), L_(delay=0.1, a=ASK1, start=0.3, end=1.5, rate=1.2),
        L_(delay=1.5, move=FBM["LeonPanel"], move_time=1.6, move_anim=JOG, a=CONSOLE, loop=True, rate=1.7), K_(delay=1.6, face=FBM["Console"], turn=0.5)],
        style=P, flash=True),
    # 4. the output climbs, the amp sparks; the truss shakes, a light falls
    line("운영 서버   /   21:47:05", "무대 출력   112%  →  168%  →  241%", C["Amp"], 2.6,
         hide(amp[1], delay=0.6) + show(amp[2], delay=0.6) + hide(amp[2], delay=1.4) + show(amp[3], delay=1.4) + show(ACC["ACC_AmpSpark"], delay=1.5),
         style=S.SYSTEM, flash=True),
    line("", "(조명 트러스가 흔들리고 불꽃이 떨어진다)", C["TrussUp"], 3.0,
         show(FX["FX_TrussL"], FX["FX_TrussR"], FX["FX_Beacon1"], FX["FX_Beacon2"], FX["FX_Beacon3"]) + show(FX["FX_ParFall1"], delay=0.3)
         + [snd(ALARM, 0.4, 0.45)], nosub=True, flash=True),
    # 5. Leon at the console: EXIT LOCKED
    line("", "(리온이 제어판에 도착한다 — EXIT / LOCKED)", FXC["ConsoleTop"], 3.0,
         [L_(move=FBM["LeonPanel"], a=CONSOLE, loop=True, rate=1.7)] + show(FX["FX_ConsoleTxtLocked"], FX["FX_ConsoleBlink"]), nosub=True, flash=True),
    # 6. the front truss breaks and swings down; the audience runs for the (locked) exit
    line("", "(앞쪽 조명 트러스가 무너져 내린다)", FXC["Collapse"], 3.6,
         show(FX["FX_TrussFall"], FX["FX_ParFall2"], FX["FX_HouseLights"], FX["FX_ExitFrame"], FX["FX_ExitGate"], FX["FX_ExitSign"], FX["FX_TrussOverA"])
         + crowd_run(0.2, 3.3, "S", "Q"), nosub=True, flash=True),
    # 7. Kane holds up the tilting tower; the truss over the console gives way; Leon won't leave
    line("케인", "리온, 제어 장치에서 손 떼!", FXC["KaneHoldB"], 2.2, [K_(move=FX["FX_M_KaneHold"], a=HOLDGEAR, loop=True)] + show(FX["FX_Tower"]),
         style=P, flash=True),
    line("케인", "거기까지 무너지고 있어!", C["OverConsole"], 2.2, [], style=P, flash=True),
    line("리온", "아직 안 돼! 출구부터 열어야 해!", FXC["LeonFace"], 2.0, [
        L_(face=FBK, turn=0.25), L_(a=ASK2, start=0.15, end=1.2, rate=1.25), L_(delay=0.95, face=FBM["Console"], turn=0.3),
        L_(delay=1.05, a=CONSOLE, loop=True, rate=1.7)], style=P, flash=True),
    line("이브   /   비상 방송", "관객 여러분, 비상구 쪽으로 이동해 주세요.", FXC["Eve"], 3.0, [
        E_(move=FX["FX_M_EveMic"], a=BROADCAST, loop=True)] + show(FX["FX_MicStand"], FX["FX_BroadcastDesk"]), style=P, flash=True),
    # 8. power cut: the music dies, blue emergency light; a light crashes down beside Eve; Kane can't let go of the tower
    line("", "(정전 — 음악이 끊기고 비상등만 남는다)", C["DarkWide"], 1.6, [cue(None, flag="acc_power_cut"), snd(S_STATIC, 0.0, 0.35), snd(S_METAL, 0.1, 0.5)]
         + show(ACC["ACC_EmergBlue0"], ACC["ACC_EmergBlue1"], ACC["ACC_EmergBlue2"]), nosub=True, flash=True),
    line("이브", "꺄아악!", C["DarkEve"], 1.5, show(ACC["ACC_ParFallEve"]) + [E_(delay=0.35, a=SURPRISED, end=1.2, hold=True, rate=1.2)], style=P, flash=True),
    line("케인", "이브!!", C["DarkKane"], 2.0, [], style=P, flash=True),
    # 9. Leon opens the exits; the audience gets out
    line("무대 제어 장치   /   21:47:33", "비상 대피로 잠금 해제 요청", C["DarkConsole"], 2.6, [
        L_(delay=0.1, a=SLAM), L_(delay=1.6, a=CONSOLE, loop=True, rate=1.7), snd(S_BEEP, 0.6, 0.8)]
        + hide(FX["FX_ConsoleTxtLocked"], FX["FX_ConsoleBlink"], delay=0.6) + show(FX["FX_ConsoleTxtOpen"], FX["FX_ConsoleGreen"], delay=0.6),
        style=S.SYSTEM, flash=True),
    line("무대 제어 장치   /   21:47:40", "비상구 개방 완료", C["DarkExit"], 3.4, [cue(None, delay=0.25, flag="fb_exit_open")]
         + crowd_run(1.05, 1.5, "Q", "D", hide_at_end=True), style=S.SYSTEM, flash=True),
    # 10. the panel shorts out under Leon's hands; the picture breaks up
    line("리온", "악!", C["DarkLeon"], 1.6, show(ACC["ACC_ConsoleSpark"], ACC["ACC_ConsoleFlash"]) + hide(ACC["ACC_ConsoleFlash"], delay=0.35)
         + [L_(delay=0.1, a=HR_HEAVY), L_(delay=0.7, a=DEFEAT, start=0.2, hold=True)], style=P, flash=True),
    line("", "", C["DarkWide"], 1.3, show(FX["FX_SignalCut"]), nosub=True, flash=True),
    # 11. the records (after the memory): the original and the published version
    line("원본 복원", "운영 측이 안전 제한을 해제한 지 29초 뒤, 리온이 접속했다.", C["Card"], 5.3, show(ACC["ACC_CardBack"], ACC["ACC_Card1"]), style=S.SYSTEM),
    line("공개본 대조", "운영 측은 경고와 승인 내역을 지우고 리온의 접속 기록만 남겼다.", C["Card"], 5.7, hide(ACC["ACC_Card1"]) + show(ACC["ACC_Card2"]), style=S.SYSTEM),
    # 12. back on today's stage, the three of them
    line("E C H O", "그날 세 사람은 각자 위험한 상황 속에서도 관객을 구하고 있었다.", END_CAM, 4.8,
         hide(ACC["ACC_Card2"], ACC["ACC_CardBack"]) + show(leon_cs, *STICKS, A["CS07_Screen_Timeline"]), style=S.SYSTEM, blend=0.0),
]
rr.set_editor_property("lines", [REC0] + ACCL)
les.save_current_level()
tot = sum(l.get_editor_property("duration") for l in ACCL)
print("accident record (engine): %d lines / %d cues, %.1f s; music to the power cut %.1f s" % (
    len(ACCL), sum(len(l.get_editor_property("cues")) for l in ACCL), tot, sum(l.get_editor_property("duration") for l in ACCL[:17])))
# [AI] 끝
