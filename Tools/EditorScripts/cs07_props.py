# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math, os
# (2026-12-13) Cutscene 07 (main-stage reunion) props. Re-runnable (destroys and rebuilds every CS07_ prop actor).
#  - Eve's monitor cart next to her keyboard: stand + bezel + 3 screen faces (timeline / split tracks / safety state), only
#    one shown at a time by the cutscene cues. Screen material: unlit texture whose brightness pulses at the rehearsal
#    song's tempo (Shiny Tech 138 BPM = 2.3 Hz) - the one beat-synced touch in this quiet scene.
#  - Emergency stop on the REHEARSAL READY pedestal (yellow housing, red mushroom) + a red lamp shown during Kane's test.
#  - Kane's two sticks lying on the snare (hidden until he puts them down).
#  - Act_CS07_Hum: equipment hum while the reunion plays (stage_center_reached -> reunion_done); as staged music it pauses the
#    area track, which is what the flow asks for (music down, only the gear humming).
# Screen pictures: Tools/Reference/CS07_Screens/*.png (drawn with System.Drawing, see the 55 chapter of the handover).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
FOLDER = "Story/CS07"
DST = "/Game/BeatBreaker/Story/CS07"
PNG = os.path.join(unreal.Paths.project_dir(), "Tools", "Reference", "CS07_Screens")
V = unreal.Vector

A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in list(A.items()):
    if lab.startswith("CS07_") and not lab.startswith(("CS07_M_", "CS07_Cam_")):
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

# ---------------- textures ----------------
tasks = []
for n in ("T_CS07_Timeline", "T_CS07_Tracks", "T_CS07_Safety"):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(PNG, n + ".png"))
    t.set_editor_property("destination_path", DST)
    t.set_editor_property("destination_name", n)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tasks.append(t)
at.import_asset_tasks(tasks)
TEX = {n: unreal.load_asset(DST + "/" + n) for n in ("T_CS07_Timeline", "T_CS07_Tracks", "T_CS07_Safety")}

# ---------------- screen material ----------------
MP = DST + "/M_CS07_Screen"
if eal.does_asset_exist(MP):
    mat = unreal.load_asset(MP)
    mel.delete_all_material_expressions(mat)
else:
    mat = at.create_asset("M_CS07_Screen", DST, unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
tex.set_editor_property("parameter_name", "Tex")
tex.set_editor_property("texture", TEX["T_CS07_Timeline"])
tm = mel.create_material_expression(mat, unreal.MaterialExpressionTime, -900, 300)
hz = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 400)
hz.set_editor_property("parameter_name", "PulseHz")
hz.set_editor_property("default_value", 2.3)
m1 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -700, 300)
mel.connect_material_expressions(tm, "", m1, "A")
mel.connect_material_expressions(hz, "", m1, "B")
sn = mel.create_material_expression(mat, unreal.MaterialExpressionSine, -550, 300)
mel.connect_material_expressions(m1, "", sn, "")
amt = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -550, 400)
amt.set_editor_property("parameter_name", "PulseAmount")
amt.set_editor_property("default_value", 0.1)
m2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -400, 300)
mel.connect_material_expressions(sn, "", m2, "A")
mel.connect_material_expressions(amt, "", m2, "B")
one = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 420)
one.set_editor_property("r", 1.0)
ad = mel.create_material_expression(mat, unreal.MaterialExpressionAdd, -250, 300)
mel.connect_material_expressions(m2, "", ad, "A")
mel.connect_material_expressions(one, "", ad, "B")
br = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -250, 450)
br.set_editor_property("parameter_name", "Brightness")
br.set_editor_property("default_value", 1.6)
m3 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -100, 300)
mel.connect_material_expressions(ad, "", m3, "A")
mel.connect_material_expressions(br, "", m3, "B")
m4 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, 50, 100)
mel.connect_material_expressions(tex, "RGB", m4, "A")
mel.connect_material_expressions(m3, "", m4, "B")
mel.connect_material_property(m4, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(mat)
eal.save_loaded_asset(mat, False)


def screen_mi(name, t):
    p = DST + "/" + name
    mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, mat)
    mel.set_material_instance_texture_parameter_value(mi, "Tex", t)
    eal.save_loaded_asset(mi, False)
    return mi


SCR = {k: screen_mi("MI_CS07_" + k, TEX["T_CS07_" + k]) for k in ("Timeline", "Tracks", "Safety")}

BASIC = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")


def color_mi(name, rgb):
    p = DST + "/" + name
    mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, BASIC)
    mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    eal.save_loaded_asset(mi, False)
    return mi


M_DARK = color_mi("MI_CS07_DarkMetal", (0.018, 0.018, 0.022))
M_YELLOW = color_mi("MI_CS07_EStopYellow", (0.75, 0.55, 0.02))
M_RED = color_mi("MI_CS07_EStopRed", (0.6, 0.01, 0.01))
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")


def part(label, mesh, mi, loc, scale, yaw=0.0, hidden=False, pitch=0.0):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(mesh)
    c.set_material(0, mi)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", not label.startswith("CS07_Screen"))
    a.set_actor_scale3d(V(*scale))
    if hidden:
        a.set_actor_hidden_in_game(True)
    return a


# ---------------- monitor cart ----------------
FLOOR = 117.0
CART = (11335.0, 560.0)
look = (11240.0, 350.0)                      # roughly where the three of them stand
yaw = math.degrees(math.atan2(look[1] - CART[1], look[0] - CART[0]))
fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
part("CS07_Cart_Base", CUBE, M_DARK, (CART[0], CART[1], FLOOR + 2), (0.6, 0.6, 0.04), yaw)
part("CS07_Cart_Pole", CYL, M_DARK, (CART[0], CART[1], FLOOR + 66), (0.06, 0.06, 1.24), yaw)
SC_Z = FLOOR + 162.0
part("CS07_Cart_Bezel", CUBE, M_DARK, (CART[0], CART[1], SC_Z), (0.05, 0.94, 0.56), yaw)
for k in ("Timeline", "Tracks", "Safety"):
    # a very thin box: its +X face (the side toward the group) shows the whole picture
    part("CS07_Screen_" + k, CUBE, SCR[k], (CART[0] + fx * 2.7, CART[1] + fy * 2.7, SC_Z), (0.003, 0.88, 0.495), yaw, hidden=True)
print("cart yaw %.1f, screen centre (%.0f, %.0f, %.0f)" % (yaw, CART[0] + fx * 2.7, CART[1] + fy * 2.7, SC_Z))

# ---------------- emergency stop on the REHEARSAL READY pedestal (top z 226, front edge x 11466) ----------------
ES = (11482.0, 30.0, 220.5)   # (2026-12-13) housing set 5.5 cm into the pedestal: button top z 229.5 = where Kane's finger lands in MX_K_ButtonPush
part("CS07_EStop_Housing", CUBE, M_YELLOW, (ES[0], ES[1], ES[2] + 2.5), (0.11, 0.11, 0.05))
part("CS07_EStop_Collar", CYL, M_DARK, (ES[0], ES[1], ES[2] + 5.6), (0.075, 0.075, 0.012))
part("CS07_EStop_Button", CYL, M_RED, (ES[0], ES[1], ES[2] + 7.5), (0.065, 0.065, 0.03))
lamp = eas.spawn_actor_from_class(unreal.PointLight, V(ES[0] - 10, ES[1], ES[2] + 30))
lamp.set_actor_label("CS07_EStop_Lamp")
lamp.set_folder_path(FOLDER)
lc = lamp.point_light_component
lc.set_editor_property("intensity", 1800.0)
lc.set_editor_property("intensity_units", unreal.LightUnits.UNITLESS)
lc.set_editor_property("light_color", unreal.Color(255, 30, 20, 255))
lc.set_editor_property("attenuation_radius", 420.0)
lc.set_editor_property("cast_shadows", False)
lamp.set_actor_hidden_in_game(True)

# ---------------- sticks on the snare (post top z 200) ----------------
STICK = unreal.load_asset("/Game/BeatBreaker/Props/KaneDrums/SM_DrumStick")
MSTICK = unreal.load_asset("/Game/BeatBreaker/Props/KaneDrums/MI_DrumStick")
# (2026-12-13) lying flat across the snare head (standing upright they looked stuck into the drum). The pivot is 10.5 cm from
# the butt of the 41 cm stick, so it is set back to centre the stick on the drum.
SNARE_Z = 214.0
for i, (dy, yw) in enumerate(((-3.0, 18.0), (3.5, 31.0))):
    c, s_ = math.cos(math.radians(yw)), math.sin(math.radians(yw))
    s = part("CS07_SnareStick_%d" % i, STICK, MSTICK, (11295.0 - c * 10.5, -447.0 + dy - s_ * 10.5, SNARE_Z + i * 1.2), (1, 1, 1), yw, hidden=True, pitch=0.0)

# ---------------- equipment hum ----------------
hum = A.get("Act_CS07_Hum")
if hum is None:
    hum = eas.spawn_actor_from_class(unreal.load_class(None, "/Script/Asset_Test.BBFlagAction"), V(11250, 450, 600))
    hum.set_actor_label("Act_CS07_Hum")
    hum.set_folder_path(FOLDER)
hum.set_editor_property("trigger_flag", "cs07_never")   # (2026-12-13) off: as staged music it silenced the stage track (cs07_reunion_place)
hum.set_editor_property("music", unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_CS07_StageHum"))
hum.set_editor_property("music_volume", 0.32)
hum.set_editor_property("music_stop_flag", "reunion_done")
hum.set_editor_property("lock_player", False)
hum.set_editor_property("lines", [])

les.save_current_level()
print("props done")
# [AI] 끝
