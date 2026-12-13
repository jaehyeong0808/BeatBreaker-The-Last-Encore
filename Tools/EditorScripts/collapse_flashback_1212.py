import unreal, math
# (2026-12-12) The accident flashback, staged to its subtitles (user: "무너진다고 했는데 무너지는 장면은 없고 리온이 평온하게
# 제어장치를 조작 ... 무너지는 장비를 케인이 붙잡는다고 나왔는데도 없다"). Run collapse_assets_1212 + collapse_sfx_make_1212
# first; run archive_scene_1212 AFTER this (it builds the archive flashback lines from these FX_ actors).
# Everything here is an ABBFxMover or attached to one, tagged BBFlashbackFx and hidden: the lines' cues show them (a mover
# starts its keys when shown) and the end of the flashback hides them all.
#   front lighting truss over the stage (x 10980, z 600): the middle 6 m breaks at one end and swings down onto the stage,
#     two lights fall off it (sparks, crash, camera shake); the parts left and right stay up, shaking
#   truss over Leon's console (two copies: archive timing / Kane-fight-memory timing): sags, then drops further
#   3 rotating red warning lights, console text EXIT LOCKED -> OPEN, blinking console light
#   emergency exit on the audience wall (v2: the corridor door's sliding gate FX_ExitGate, flag fb_exit_open; EXIT sign)
#   10 audience figures (v2: Quaternius casual characters, crowd_import_1212) that run for the exit
#   a ground-support truss tower on the front edge of the stage, tilting over the exit route, that Kane holds up
#   (v2: heavy brace BB_Kane_HoldGear from kane_hold_heavy_1212); Eve's emergency broadcast mic (v2: real mic on a boom stand)
#   a screen-cut effect (the restored clip breaks up and goes black)
# Also patches the Kane-fight memory (the conversation with "(경고음 — 3년 전, 그날의 무대)") in place.
# v2 order: collapse_assets_1212, crowd_import_1212, leon_console_anim_1212, kane_hold_heavy_1212, this, archive_scene_1212.
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
FOLDER = "Story/Collapse1212"
TAG = "BBFlashbackFx"
D = "/Game/BeatBreaker/Story/Collapse1212/"
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith("FX_"):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def V(x, y, z): return unreal.Vector(x, y, z)
def R(p=0.0, y=0.0, r=0.0): return unreal.Rotator(roll=r, pitch=p, yaw=y)
def ld(p):
    a = unreal.load_asset(p)
    if a is None:
        raise RuntimeError("missing " + p)
    return a


TRUSS = ld(D + "SM_FX_Truss300")
PARB, PARL = ld(D + "SM_FX_ParBody"), ld(D + "SM_FX_ParLens")
CUBE, CYL, SPH = ld("/Engine/BasicShapes/Cube"), ld("/Engine/BasicShapes/Cylinder"), ld("/Engine/BasicShapes/Sphere")
STEEL = ld("/Game/BB_Layout/BB_Backstage_Layout/Materials/Graphite___powder_coated_steel")
ALU = ld("/Game/BB_Layout/BB_Backstage_Layout/Materials/Brushed_aluminium")
M_RED, M_GREEN = ld(D + "MI_FX_BeaconRed"), ld(D + "MI_FX_ExitGreen")
M_BLACK, M_SPARK = ld(D + "MI_FX_Black"), ld(D + "MI_FX_Spark")
M_DIMRED = ld(D + "MI_FX_BeaconDim")
S_CRASH, S_CRASH_S, S_CREAK = ld(D + "SW_FX_Crash"), ld(D + "SW_FX_CrashSmall"), ld(D + "SW_FX_Creak")
S_METAL, S_PLATE, S_DEBRIS = ld(D + "SW_FX_MetalHeavy_0"), ld(D + "SW_FX_PlateHeavy_0"), ld(D + "SW_FX_Debris_0")
S_DOOR = ld("/Game/BeatBreaker/Audio/Sfx/SW_BB_DoorPush")
# (feedback 7) the screen-cut static must be a ONE-SHOT: SW_BB_MonitorStatic loops (the live monitor stops its own
# component), and BBFxMover plays the cut sound fire-and-forget -> it crackled forever after the archive scene.
_CUT = D + "SW_FX_SignalCutStatic"
if not eal.does_asset_exist(_CUT):
    eal.duplicate_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_MonitorStatic", _CUT)
S_STATIC = ld(_CUT)
S_STATIC.set_editor_property("looping", False)
eal.save_loaded_asset(S_STATIC)
E = unreal.BBFxEase
STAGE = 117.0


def tag_hide(a):
    a.set_folder_path(FOLDER)
    a.tags = [TAG]
    a.set_actor_hidden_in_game(True)
    a.set_actor_enable_collision(False)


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
    tag_hide(a)
    a.set_editor_property("keys", list(keys))
    a.set_editor_property("spark_material", M_SPARK)
    for k, v in props.items():
        a.set_editor_property(k, v)
    return a


def child_world(parent, rel_loc, rel_rot=(0, 0, 0)):
    """world transform of a point given in the parent's own space"""
    pt = parent.get_actor_transform()
    rel = unreal.Transform(V(*rel_loc), R(*rel_rot), V(1, 1, 1))
    return unreal.MathLibrary.compose_transforms(rel, pt)


def attach(a, parent):
    a.attach_to_actor(parent, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)


def mesh(label, sm, mat, parent=None, rel=(0, 0, 0), rel_rot=(0, 0, 0), scale=(1, 1, 1), world=None):
    if parent is not None:
        tr = child_world(parent, rel, rel_rot)
        loc, rot = tr.translation, tr.rotation.rotator()
    else:
        loc, rot = V(*world[0]), R(*world[1])
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(sm)
    if mat:
        for i in range(max(1, c.get_num_materials())):
            c.set_material(i, mat)
    a.set_actor_scale3d(V(*scale))
    c.set_editor_property("cast_shadow", sm == TRUSS)
    tag_hide(a)
    if parent is not None:
        attach(a, parent)
    return a


def light(label, cls, parent, rel, rel_rot, color, intensity, radius, cone=None):
    tr = child_world(parent, rel, rel_rot)
    a = eas.spawn_actor_from_class(cls, tr.translation, tr.rotation.rotator())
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
    tag_hide(a)
    attach(a, parent)
    return a


def text(label, s, color, size, loc, rot):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, V(*loc), R(*rot))
    a.set_actor_label(label)
    t = a.text_render
    t.set_text(s)
    t.set_text_render_color(unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    t.set_world_size(size)
    t.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    t.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    tag_hide(a)
    return a


def trace(p, q):
    h = unreal.SystemLibrary.line_trace_single(world, V(*p), V(*q), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple()
    return t[4] if t[0] else None


def par(prefix, parent, rel, warm=True):
    """a hanging stage light: body + lens + a spot light pointing down, clamp at rel"""
    b = mesh(prefix + "_Body", PARB, None, parent, rel)
    mesh(prefix + "_Lens", PARL, None, parent, rel)
    light(prefix + "_Spot", unreal.SpotLight, parent, (rel[0], rel[1], rel[2] - 42), (-90, 0, 0),
          (1.0, 0.78, 0.55) if warm else (1.0, 0.3, 0.2), 900.0, 1400.0, (14.0, 24.0))
    return b


def truss_run(prefix, parent, length_cm):
    n = int(round(length_cm / 300.0))
    for i in range(n):
        mesh("%s_T%d" % (prefix, i), TRUSS, None, parent, (300.0 * i, 0, 0))


# ================= front lighting truss =================
TX, TZ = 10980.0, 600.0
trL = mover("FX_TrussL", (TX, -900.0, TZ), (0, 90, 0), wobble_cm=0.5, wobble_deg=0.12, wobble_hz=1.4)
truss_run("FX_TrussL", trL, 600)
par("FX_TrussL_P1", trL, (150, 0, -15)); par("FX_TrussL_P2", trL, (420, 0, -15))
trR = mover("FX_TrussR", (TX, 300.0, TZ), (0, 90, 0), wobble_cm=0.5, wobble_deg=0.12, wobble_hz=1.7)
truss_run("FX_TrussR", trR, 600)
par("FX_TrussR_P1", trR, (180, 0, -15)); par("FX_TrussR_P2", trR, (450, 0, -15))

# the middle 6 m: hinge at its -Y end, the +Y end breaks and it swings down onto the stage (far end hits at ~54 deg)
HIT = -math.degrees(math.asin((TZ - STAGE - 16.0) / 600.0))
FALL_KEYS = [key(0.0), key(0.4, rot=(-1.5, 0, 0), ease=E.OUT, sound=S_CREAK, vol=0.9, sparks=14),
             key(0.75, rot=(-0.8, 0, 0)), key(1.05, rot=(-5.0, 0, 0), ease=E.IN, sound=S_METAL, vol=0.8, sparks=18, shake=0.25),
             key(1.8, rot=(HIT, 0, 0), ease=E.IN, sound=S_CRASH, vol=1.0, sparks=45, shake=1.0),
             key(1.98, rot=(HIT + 4.0, 0, 0), ease=E.OUT), key(2.18, rot=(HIT, 0, 0), ease=E.IN, sound=S_PLATE, vol=0.6, sparks=10),
             key(2.4, rot=(HIT + 1.0, 0, 0), ease=E.OUT), key(2.6, rot=(HIT, 0, 0), ease=E.IN)]
fall = mover("FX_TrussFall", (TX, -300.0, TZ), (0, 90, 0), FALL_KEYS, spark_offset=V(600, 0, 0), spark_drip=4.0,
             flicker_hz=9.0, flicker_min=0.1)
truss_run("FX_TrussFall", fall, 600)
par("FX_TrussFall_P1", fall, (300, 0, -15), warm=False)
# the same, already down (for the later memory shots: showing FX_TrussFall again would make it fall again)
fallen = mover("FX_TrussFallen", (TX, -300.0, TZ), (HIT, 90, 0), spark_offset=V(600, 0, 0), spark_drip=2.0, flicker_hz=6.0, flicker_min=0.0)
truss_run("FX_TrussFallen", fallen, 600)
par("FX_TrussFallen_P1", fallen, (300, 0, -15), warm=False)


# two lights fall off it (clamp z 585 -> lying on the stage)
def par_fall(label, y, t0, drift):
    top = TZ - 15.0
    dz = STAGE + 14.0 - top
    keys = [key(0.0), key(t0 - 0.25, rot=(0, 0, 5)), key(t0 - 0.05, rot=(0, 0, -4), sound=S_DEBRIS, vol=0.5, sparks=8),
            key(t0 + 0.85, off=(drift[0], drift[1], dz), rot=(85, 20, 40), ease=E.IN, sound=S_CRASH_S, vol=0.9, sparks=24, shake=0.45),
            key(t0 + 1.0, off=(drift[0] * 1.2, drift[1] * 1.2, dz + 12), rot=(78, 24, 46), ease=E.OUT),
            key(t0 + 1.15, off=(drift[0] * 1.3, drift[1] * 1.3, dz), rot=(88, 25, 40), ease=E.IN, sound=S_METAL, vol=0.4)]
    m = mover(label, (TX, y, top), (0, 0, 0), keys, flicker_hz=11.0, flicker_min=0.0)
    mesh(label + "_Body", PARB, None, m, (0, 0, 0)); mesh(label + "_Lens", PARL, None, m, (0, 0, 0))
    light(label + "_Spot", unreal.SpotLight, m, (0, 0, -42), (-90, 0, 0), (1.0, 0.78, 0.55), 900.0, 1400.0, (14.0, 24.0))
    st = mover(label.replace("Fall", "Fallen"), (TX + drift[0] * 1.3, y + drift[1] * 1.3, top + dz), (88, 25, 40))
    mesh(label.replace("Fall", "Fallen") + "_Body", PARB, None, st, (0, 0, 0)); mesh(label.replace("Fall", "Fallen") + "_Lens", PARL, None, st, (0, 0, 0))
    return m


par_fall("FX_ParFall1", -150.0, 0.9, (-40, 20))
par_fall("FX_ParFall2", 120.0, 1.75, (35, -25))


# ================= truss over Leon's console =================
def over_truss(label, t_drop):
    keys = [key(0.0, rot=(-2.0, 0, 0)), key(t_drop, rot=(-2.5, 0, 0), sound=S_CREAK, vol=0.7),
            key(t_drop + 0.28, rot=(-9.0, 0, 0), ease=E.IN, sound=S_CRASH_S, vol=0.9, sparks=32, shake=0.6),
            key(t_drop + 0.45, rot=(-7.6, 0, 0), ease=E.OUT), key(t_drop + 0.65, rot=(-9.0, 0, 0), ease=E.IN, sparks=8)]
    m = mover(label, (11380.0, -250.0, 520.0), (0, 90, 0), keys, spark_offset=V(560, 0, -14), spark_drip=5.0,
              wobble_cm=1.0, wobble_deg=0.35, wobble_hz=2.2, flicker_hz=7.0, flicker_min=0.15)
    truss_run(label, m, 600)
    par(label + "_P1", m, (380, 0, -15), warm=False)
    return m


over_truss("FX_TrussOverA", 6.6)    # archive terminal memory: drops 0.6 s into Kane's second shot
over_truss("FX_TrussOverB", 6.8)    # Kane-fight memory: drops while Leon looks back


# ================= warning lights =================
def beacon(label, loc, yaw0, spin):
    m = mover(label, loc, (0, yaw0, 0), spin_rate=R(0, spin, 0))
    mesh(label + "_Base", CYL, STEEL, m, (0, 0, -6), scale=(0.12, 0.12, 0.06))
    mesh(label + "_Dome", SPH, M_DIMRED, m, (0, 0, 4), scale=(0.15, 0.15, 0.13))
    # two bright reflector paddles turning with it: the spin is visible on the dome
    mesh(label + "_Paddle1", CUBE, M_RED, m, (7.4, 0, 4), scale=(0.012, 0.09, 0.07))
    mesh(label + "_Paddle2", CUBE, M_RED, m, (-7.4, 0, 4), scale=(0.012, 0.09, 0.07))
    light(label + "_Beam", unreal.SpotLight, m, (8, 0, 4), (-14, 0, 0), (1.0, 0.06, 0.03), 1800.0, 3000.0, (10.0, 22.0))
    light(label + "_Glow", unreal.PointLight, m, (0, 0, 4), (0, 0, 0), (1.0, 0.1, 0.05), 25.0, 260.0)
    return m


beacon("FX_Beacon1", (10700.0, -1290.0, 520.0), 0.0, 320.0)
beacon("FX_Beacon2", (10700.0, 1290.0, 520.0), 90.0, -300.0)
beacon("FX_Beacon3", (11600.0, -620.0, 640.0), 200.0, 340.0)

# ================= Leon's console: EXIT LOCKED -> OPEN =================
con = A["CS04_FB_ConsoleTop"]
ct = con.get_actor_location()
cyaw = con.get_actor_rotation().yaw
d = (math.cos(math.radians(cyaw)), math.sin(math.radians(cyaw)))
TXT_ROT = (90.0, cyaw + 180.0, 0.0)
# (v2) on the far half of the top: Leon's hands work the near half (leon_console_anim_1212)
text("FX_ConsoleTxtLocked", "EMERGENCY EXIT  :  LOCKED", (255, 40, 30), 4.2, (ct.x + d[0] * 13, ct.y + d[1] * 13, ct.z + 1.8), TXT_ROT)
text("FX_ConsoleTxtOpen", "EMERGENCY EXIT  :  OPEN", (40, 255, 90), 4.2, (ct.x + d[0] * 13, ct.y + d[1] * 13, ct.z + 1.8), TXT_ROT)
blink = mover("FX_ConsoleBlink", (ct.x - d[0] * 25, ct.y - d[1] * 25, ct.z + 18), flicker_hz=5.0, flicker_min=0.0)
light("FX_ConsoleBlink_L", unreal.PointLight, blink, (0, 0, 0), (0, 0, 0), (1.0, 0.08, 0.04), 40.0, 220.0)
green = mover("FX_ConsoleGreen", (ct.x - d[0] * 25, ct.y - d[1] * 25, ct.z + 18))
light("FX_ConsoleGreen_L", unreal.PointLight, green, (0, 0, 0), (0, 0, 0), (0.1, 1.0, 0.25), 10.0, 160.0)

# ================= emergency exit on the audience wall =================
DX = 10150.0
hit = trace((DX, 0, 150), (DX, 4000, 150))
WALL = hit.y if hit else 1820.0
fl = trace((DX, WALL - 60, 400), (DX, WALL - 60, -300))
FZ = fl.z if fl else 0.0
print("exit wall y %.0f floor %.0f" % (WALL, FZ))
# (v2, user: "비상구 문 열릴때 튜토리얼 끝나고 기록실 가는 문처럼 해줘. 열리는 소리도")
# The same door as the backstage corridor door Gate_SpineAux: an ABBStoryGate, two leaves parting in the middle
# (bSlide + bSlidePair, 1.1 s), red status strip -> green, its unlock "clack" (2D) and the sliding sound at the door.
# Opened by the flag fb_exit_open (archive_scene_1212 sets it on the exit shot). Surface-mounted on the audience wall:
# the leaves slide behind two door-casing housings.
frame = mover("FX_ExitFrame", (DX, WALL - 1.0, FZ))
mesh("FX_ExitHole", CUBE, M_BLACK, frame, (0, 0, 116), scale=(1.56, 0.02, 2.32))
for sgn, nm in ((-1, "L"), (1, "R")):
    mesh("FX_ExitCasing" + nm, CUBE, STEEL, frame, (sgn * 120, -17, 124), scale=(0.84, 0.14, 2.48))
mesh("FX_ExitHead", CUBE, STEEL, frame, (0, -17, 258), scale=(3.24, 0.14, 0.22))
gate = eas.spawn_actor_from_class(unreal.BBStoryGate, V(DX, WALL - 6.0, FZ), R(0, 90.0, 0))
gate.set_actor_label("FX_ExitGate")
for k, v in (("extent", V(4.0, 78.0, 116.0)), ("open_flag", "fb_exit_open"), ("move_time", 1.1), ("slide", True),
             ("slide_pair", True), ("panel_color", A["Gate_SpineAux"].get_editor_property("panel_color")), ("sound_volume", 1.0)):
    gate.set_editor_property(k, v)
for _c in gate.get_components_by_class(unreal.StaticMeshComponent):     # set_editor_property re-runs OnConstruction
    print("gate part", _c.get_name(), _c.get_editor_property("relative_scale3d"))
tag_hide(gate)
sign = mover("FX_ExitSign", (DX, WALL - 26.0, FZ + 292))
mesh("FX_ExitSign_Box", CUBE, M_GREEN, sign, (0, 0, 0), scale=(0.9, 0.04, 0.32))
attach(text("FX_ExitSign_Txt", "EXIT", (255, 255, 255), 24.0, (DX, WALL - 29.0, FZ + 292), (0, -90, 0)), sign)
light("FX_ExitSign_L", unreal.PointLight, sign, (0, -60, -20), (0, 0, 0), (0.1, 1.0, 0.3), 70.0, 600.0)

# ================= Kane holding the tower at the front edge of the stage =================
KY = 800.0     # (was 1050: a speaker stack stood in the shot)
EDGE = None
for i in range(80):
    x = 10300.0 + i * 10.0
    p = trace((x, KY, 600), (x, KY, -300))
    if p and p.z > STAGE - 8.0:
        EDGE = x
        break
EDGE = EDGE or 10700.0
KX = EDGE + 70.0
# (v2) Kane's heavy brace (kane_hold_heavy_1212 rebuilds BB_Kane_HoldGear): palms on the truss underside 48 cm ahead
# of his mark at 140 cm, the tower leaning TILT toward him; the base is placed so the truss face is exactly there.
TILT, CONTACT_FWD, CONTACT_H, HALF = 22.0, 48.0, 140.0, 15.0
kmark = eas.spawn_actor_from_class(unreal.TargetPoint, V(KX, KY, STAGE), R(0, -90.0, 0))   # mesh forward = +X (upstage)
kmark.set_actor_label("FX_M_KaneHold"); kmark.set_folder_path(FOLDER)
_s0 = (CONTACT_H + HALF * math.sin(math.radians(TILT))) / math.cos(math.radians(TILT))
BX = KX + CONTACT_FWD + 2.0 + _s0 * math.sin(math.radians(TILT)) + HALF * math.cos(math.radians(TILT))
BY = KY
print("stage edge x %.0f, Kane %.0f, tower base %.0f" % (EDGE, KX, BX))
tower = mover("FX_Tower", (BX, BY, STAGE), (0, 0, 0),
              [key(0.0, rot=(TILT, 0, 0)), key(1.3, rot=(TILT - 1.6, 0, 0)), key(2.6, rot=(TILT, 0, 0))],
              loop_keys=True, wobble_cm=0.5, wobble_deg=0.25, wobble_hz=3.0, spark_offset=V(0, 0, 380), spark_drip=3.0)
mesh("FX_Tower_T0", TRUSS, None, tower, (0, 0, 0), (90, 0, 0), scale=(1.34, 1, 1))
mesh("FX_Tower_Base", CUBE, STEEL, tower, (0, 0, 2), scale=(0.6, 0.6, 0.04))
par("FX_Tower_P1", tower, (0, 0, 402), warm=False)

# ================= Eve's emergency broadcast (stage-left wing) =================
EV = (11250.0, -1050.0)
look = (10950.0, -850.0)
f = (look[0] - EV[0], look[1] - EV[1]); fl_ = math.hypot(*f); f = (f[0] / fl_, f[1] / fl_)
eyaw = math.degrees(math.atan2(f[1], f[0]))
emark = eas.spawn_actor_from_class(unreal.TargetPoint, V(EV[0], EV[1], STAGE), R(0, eyaw - 90.0, 0))
emark.set_actor_label("FX_M_EveMic"); emark.set_folder_path(FOLDER)
# (v2) a real vocal mic on a boom stand (meshes from collapse_assets_1212), aimed at Eve's mouth
M_HANDLE, M_GRILLE = ld(D + "SM_FX_MicHandle"), ld(D + "SM_FX_MicGrille")
M_SBASE, M_CLIP = ld(D + "SM_FX_MicStandBase"), ld(D + "SM_FX_MicClip")
eve = A["FB_Eve"]
EH = eve.skeletal_mesh_component.get_socket_location("Head").z - eve.get_actor_location().z
side = (-f[1], f[0])
mouth = V(EV[0] + f[0] * 10.0, EV[1] + f[1] * 10.0, STAGE + EH + 4.0)
print("Eve head bone %.0f cm above her feet" % EH)
mic = mover("FX_MicStand", (EV[0] + f[0] * 66 + side[0] * 16, EV[1] + f[1] * 66 + side[1] * 16, STAGE), (0, eyaw, 0))


def vnorm(v):
    l = v.length() or 1.0
    return V(v.x / l, v.y / l, v.z / l)


def place(label, sm, mat, loc, zdir, scale=(1, 1, 1), xdir=None):
    rot = unreal.MathLibrary.make_rot_from_zx(zdir, xdir) if xdir else unreal.MathLibrary.make_rot_from_z(zdir)
    a = mesh(label, sm, mat, world=((loc.x, loc.y, loc.z), (rot.pitch, rot.yaw, rot.roll)), scale=scale)
    attach(a, mic)
    return a


def rod(label, p, q, r, mat=STEEL):
    d_ = q - p
    place(label, CYL, mat, (p + q) * 0.5, vnorm(d_), scale=(r / 50.0, r / 50.0, d_.length() / 100.0))


aim = vnorm(V(-f[0] * math.cos(math.radians(18)), -f[1] * math.cos(math.radians(18)), math.sin(math.radians(18))))   # toward her mouth, up 18 deg
tip = mouth + V(f[0] * 7.0, f[1] * 7.0, -2.0)
m0 = tip - aim * 18.5                           # XLR end
place("FX_Mic_Handle", M_HANDLE, None, m0, aim)
place("FX_Mic_Grille", M_GRILLE, None, m0, aim)
clip_p = m0 + aim * 6.0
place("FX_Mic_Clip", M_CLIP, None, clip_p, aim)
P = mic.get_actor_location()
ZT = clip_p.z - 16.0                            # top of the upright, the boom rises from there to the clip
place("FX_Mic_Base", M_SBASE, None, V(P.x, P.y, STAGE), V(0, 0, 1))
rod("FX_Mic_PoleLow", V(P.x, P.y, STAGE + 5), V(P.x, P.y, STAGE + (ZT - STAGE) * 0.58), 1.25)
rod("FX_Mic_Clutch", V(P.x, P.y, STAGE + (ZT - STAGE) * 0.58 - 2), V(P.x, P.y, STAGE + (ZT - STAGE) * 0.58 + 3), 2.1)
rod("FX_Mic_PoleUp", V(P.x, P.y, STAGE + (ZT - STAGE) * 0.58), V(P.x, P.y, ZT), 0.95)
top_p = V(P.x, P.y, ZT)
swivel = clip_p + V(0, 0, -2.6)
bdir = vnorm(swivel - top_p)
rod("FX_Mic_Boom", top_p - bdir * 26.0, swivel, 0.8)
rod("FX_Mic_BoomClutch", top_p - bdir * 2.0 + V(0, 0, 0), top_p + bdir * 2.0, 2.3)
rod("FX_Mic_Weight", top_p - bdir * 30.0, top_p - bdir * 22.0, 1.9)
# XLR cable: out of the mic end, a sag, along the boom, down the upright, onto the floor toward the desk
cab = [m0 - aim * 1.0, m0 - aim * 6.0 + V(0, 0, -7), top_p + bdir * 12.0 + V(0, 0, -3), top_p + V(0, 0, -6),
       V(P.x, P.y, STAGE + 40), V(P.x + side[0] * 4, P.y + side[1] * 4, STAGE + 2.5),
       V(P.x + side[0] * 40 - f[0] * 10, P.y + side[1] * 40 - f[1] * 10, STAGE + 0.6)]
for j in range(len(cab) - 1):
    rod("FX_Mic_Cable%d" % j, cab[j], cab[j + 1], 0.42, M_BLACK)
desk = mover("FX_BroadcastDesk", (EV[0] + f[0] * 20 - f[1] * 55, EV[1] + f[1] * 20 + f[0] * 55, STAGE), (0, eyaw, 0))
mesh("FX_Desk_Box", CUBE, STEEL, desk, (0, 0, 50), scale=(0.5, 0.7, 1.0))
mesh("FX_Desk_Screen", CUBE, M_RED, desk, (-26, 0, 92), (20, 0, 0), scale=(0.02, 0.5, 0.2))
light("FX_Desk_L", unreal.PointLight, desk, (-40, 0, 110), (0, 0, 0), (1.0, 0.15, 0.1), 30.0, 250.0)

# ================= audience =================
# (v2, user: "관객들이 언리얼 기본 모델인데 에셋 찾아서 넣어줘") Quaternius casual characters (CC0, poly.pizza,
# crowd_import_1212): each has its own skeleton with Run / Idle clips. Forward = local +Y like Leon (yaw = facing - 90).
CROWD_KINDS = [("CasualMan", 1.0), ("CasualWoman", 0.4), ("Hoodie", 1.0), ("Punk", 1.0), ("Woman2", 1.02)]


def crowd_asset(kind, suffix):
    base = D + "Crowd2/%s/" % kind
    for p in eal.list_assets(base, True, False):
        n = p.split(".")[-1]
        if (suffix == "MESH" and n == "Crowd_" + kind) or (suffix != "MESH" and n.endswith(suffix)):
            return ld(p.split(".")[0])
    raise RuntimeError("no %s for %s" % (suffix, kind))


START = [(9980, -420), (10120, -150), (10260, 120), (10040, 330), (10380, -300), (10420, 60), (10200, 520), (9880, -60), (10400, 380), (10060, 660)]
for i, (x, y) in enumerate(START):
    kind, ksc = CROWD_KINDS[i % len(CROWD_KINDS)]
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(x, y, FZ), R(0, 0, 0))
    a.set_actor_label("FX_Crowd_%d" % i)
    sk = a.skeletal_mesh_component
    sk.set_skeletal_mesh_asset(crowd_asset(kind, "MESH"))
    sk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    ad = sk.get_editor_property("animation_data"); ad.set_editor_property("anim_to_play", crowd_asset(kind, "_Idle")); ad.set_editor_property("saved_looping", True)
    sk.set_editor_property("animation_data", ad)
    sk.set_editor_property("bounds_scale", 1.0)
    sc = ksc * (0.96 + 0.03 * (i % 3))
    a.set_actor_scale3d(V(sc, sc, sc))
    tag_hide(a)
    # marks: start (facing the exit), waiting in front of the door, through the door, the lane past Kane
    for nm, p in (("S", (x, y)), ("Q", (DX - 170 + (i % 5) * 85, WALL - 150 - (i // 5) * 110 - (i % 2) * 30)),
                  ("D", (DX + (i % 3 - 1) * 30, WALL + 20)), ("L", (9650 + (i % 5) * 120, 150 + (i // 5) * 260 + (i % 2) * 60))):
        dx, dy = DX - p[0], WALL - p[1]
        m = eas.spawn_actor_from_class(unreal.TargetPoint, V(p[0], p[1], FZ), R(0, math.degrees(math.atan2(dy, dx)) - 90.0, 0))
        m.set_actor_label("FX_M_Crowd%d_%s" % (i, nm)); m.set_folder_path(FOLDER)

# ================= emergency light over the audience (too dark there to see the crowd) =================
house = mover("FX_HouseLights", (10000.0, 600.0, 650.0), flicker_hz=1.6, flicker_min=0.55)
for j, (x, y, z, col, inten) in enumerate([(9750, 0, 620, (1.0, 0.12, 0.06), 260.0), (10150, 900, 560, (1.0, 0.12, 0.06), 240.0),
                                         (9800, 1350, 560, (1.0, 0.15, 0.08), 200.0), (10250, 300, 480, (1.0, 0.75, 0.5), 90.0)]):
    light("FX_HouseLights_L%d" % j, unreal.PointLight, house, (x - 10000.0, y - 600.0, z - 650.0), (0, 0, 0), col, inten, 1500.0)

# ================= the restored clip breaks up =================
mover("FX_SignalCut", (10900.0, 0.0, 300.0), screen_cut_time=0.55, screen_cut_sound=S_STATIC)

# ================= cameras =================
def cam(label, pos, look_at, fov):
    rot = unreal.MathLibrary.find_look_at_rotation(V(*pos), V(*look_at))
    c = eas.spawn_actor_from_class(unreal.CameraActor, V(*pos), rot)
    c.set_actor_label(label); c.set_folder_path(FOLDER)
    cc = c.camera_component
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


LP = A["CS04_FB_M_LeonPanel"].get_actor_location()
KR = A["CS04_FB_M_KaneRun"].get_actor_location()
dd = (0.682, 0.732); pp = (-0.732, 0.682)
cam("FX_Cam_Collapse", (9420, -980, 410), (10850, 120, 300), 68)
cam("FX_Cam_OverKane", (KR.x - dd[0] * 240 - pp[0] * 120, KR.y - dd[1] * 240 - pp[1] * 120, 300), (11330, 90, 360), 52)
cam("FX_Cam_LeonFace", (LP.x + dd[0] * 200 + pp[0] * 130, LP.y + dd[1] * 200 + pp[1] * 130, 250), (LP.x, LP.y, 310), 55)
# (v2) over Leon's right shoulder: his hands working the panel and the EXIT text beyond them
cam("FX_Cam_ConsoleTop", (LP.x - dd[0] * 50 + pp[0] * 70, LP.y - dd[1] * 50 + pp[1] * 70, STAGE + 215), (ct.x - dd[0] * 6, ct.y - dd[1] * 6, ct.z), 48)
cam("FX_Cam_Beacon", (10790, -1190, 570), (10700, -1290, 522), 45)
cam("FX_Cam_Exit", (DX - 450, WALL - 700, FZ + 220), (DX, WALL, FZ + 150), 55)
# from upstage, past the tower: Kane's face, the tower leaning over him, the audience running behind him
cam("FX_Cam_KaneHold", (KX + 330, KY + 120, STAGE + 150), (KX + 10, KY, STAGE + 160), 55)
# (v2) 3/4 from his side: the strained body under the leaning tower
cam("FX_Cam_KaneHoldB", (KX + 40, KY - 230, STAGE + 110), (KX + 30, KY, STAGE + 135), 55)   # front-left, low: strain + face (the +Y side is inside a speaker stack)
cam("FX_Cam_Eve", (EV[0] + f[0] * 190 + f[1] * 50, EV[1] + f[1] * 190 - f[0] * 50, STAGE + 150), (EV[0], EV[1], STAGE + 140), 42)
cam("FX_Cam_Wide2", (9600, 0, 520), (10900, 300, 250), 70)

# ================= the Kane-fight memory (kane_aftermath_place), patched in place =================
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
FX = {k: v for k, v in A.items() if k.startswith("FX_")}
CONSOLE = ld("/Game/BeatBreaker/Characters/Anims/Story/BB_Leon_ConsoleWork")    # (v2) leon_console_anim_1212


def crowd_anims(i):
    kind = CROWD_KINDS[i % len(CROWD_KINDS)][0]
    return crowd_asset(kind, "_Run"), crowd_asset(kind, "_Idle")


def cue(actor=None, delay=0.0, move=None, move_time=0.0, move_anim=None, a=None, loop=False, show=None, hide=None, rate=1.0, sound=None, vol=1.0):
    c = unreal.BBCue()
    c.set_editor_property("actor", actor); c.set_editor_property("delay", delay)
    c.set_editor_property("move_to", move); c.set_editor_property("move_time", move_time)
    c.set_editor_property("move_anim", move_anim); c.set_editor_property("anim", a)
    c.set_editor_property("loop", loop); c.set_editor_property("play_rate", rate)
    c.set_editor_property("show", show); c.set_editor_property("hide", hide)
    c.set_editor_property("sound", sound); c.set_editor_property("sound_volume", vol)
    return c


def crowd_run(t0, dur, src="S", dst="Q", hide_at_end=False):
    cs = []
    for i in range(len(START)):
        c = FX["FX_Crowd_%d" % i]
        dl = t0 + 0.07 * i
        run, idle = crowd_anims(i)
        cs += [cue(c, delay=dl, move=FX["FX_M_Crowd%d_%s" % (i, src)], a=run, loop=True), cue(c, delay=dl, show=c),
               cue(c, delay=dl + 0.02, move=FX["FX_M_Crowd%d_%s" % (i, dst)], move_time=dur * (0.85 + 0.03 * (i % 5)), move_anim=run, a=run if hide_at_end else idle, loop=True)]
        if hide_at_end:
            cs.append(cue(c, delay=dl + 0.02 + dur * (0.85 + 0.03 * (i % 5)), hide=c))
    return cs


def show(*labels, delay=0.0):
    return [cue(FX[l], delay=delay, show=FX[l]) for l in labels]


COLLAPSE_SET = ["FX_TrussL", "FX_TrussR", "FX_TrussFall", "FX_ParFall1", "FX_ParFall2", "FX_Beacon1", "FX_Beacon2", "FX_Beacon3",
                "FX_HouseLights", "FX_ExitFrame", "FX_ExitGate", "FX_ExitSign", "FX_ConsoleTxtLocked", "FX_ConsoleBlink"]


def is_fx(c):
    objs = [c.get_editor_property(k) for k in ("actor", "show", "hide", "move_to")]
    for o in objs:
        if o is not None and o.get_actor_label().startswith("FX_"):
            return True
    # a cue of an earlier run whose FX_ actor was destroyed and re-made: nothing left in it
    return all(o is None for o in objs) and c.get_editor_property("sound") is None and str(c.get_editor_property("set_flag")) == "None"


n = 0
for act in eas.get_all_level_actors():
    try:
        lines = list(act.get_editor_property("lines"))
    except Exception:
        continue
    if not any(l.get_editor_property("text") == "(경고음 — 3년 전, 그날의 무대)" for l in lines):
        continue
    for i, l in enumerate(lines):
        t = l.get_editor_property("text")
        cues = [c for c in l.get_editor_property("cues") if not is_fx(c)]
        if t == "(경고음 — 3년 전, 그날의 무대)":
            l.set_editor_property("shot", FX["FX_Cam_Collapse"])
            for c in cues:
                if c.get_editor_property("actor") == A["FB_Leon"] and c.get_editor_property("anim") is not None:
                    c.set_editor_property("anim", CONSOLE); c.set_editor_property("play_rate", 1.0); c.set_editor_property("loop", True)
            cues += show(*COLLAPSE_SET) + show("FX_TrussOverB") + crowd_run(0.3, 3.4)
            n += 1
        elif t == "(리온이 돌아본다 — 그리고 다시 제어 장치로 손을 뻗는다)":
            for c in cues:
                if c.get_editor_property("actor") == A["FB_Leon"] and c.get_editor_property("anim") is not None and c.get_editor_property("delay") > 1.0:
                    c.set_editor_property("anim", CONSOLE); c.set_editor_property("play_rate", 1.0); c.set_editor_property("loop", True)
            n += 1
        l.set_editor_property("cues", cues)
        lines[i] = l
    act.modify()
    act.set_editor_property("lines", lines)
    print("patched Kane-fight memory in", act.get_actor_label(), n)

les.save_current_level()
print("collapse rig:", len([a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("FX_")]), "actors")
