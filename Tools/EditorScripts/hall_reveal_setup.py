# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 흐름 4 (2026-12-04): "객석 입구에 도착하면 … 무대 뒤 위층의 제어실 창에는 보라색 불빛이 켜져있지만 이브의 모습은 보이지 않음."
# Adds a lit control-room window high on the hall back wall (L_CD, above the stage, X 11788 after the 1.3 scale):
#   M_BB_WindowGlow (unlit, Color * Glow) + MI_BB_WindowPurple / MI_BB_WindowFrame,
#   ControlWindow_Glass / _Frame* / _Blind* cubes, ControlWindow_Light (purple rect light toward the hall),
#   Act_HallReveal (BBFlagAction on hall_entered): the view turns to the window, Rion's short line.
# Run with L_B_Lobby open (L_CD streamed). Re-runnable.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
DIR = "/Game/BeatBreaker/Materials"
MP = DIR + "/M_BB_WindowGlow"
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
if not eal.does_asset_exist(MP):
    m = tools.create_asset("M_BB_WindowGlow", DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.2, 1.0, 1.0))
    glow = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 200)
    glow.set_editor_property("parameter_name", "Glow")
    glow.set_editor_property("default_value", 6.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, 80)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(glow, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_asset(MP)
m = unreal.load_asset(MP)


def mi(name, color, glow):
    p = DIR + "/" + name
    if not eal.does_asset_exist(p):
        tools.create_asset(name, DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    i = unreal.load_asset(p)
    mel.set_material_instance_parent(i, m)
    mel.set_material_instance_vector_parameter_value(i, "Color", color)
    mel.set_material_instance_scalar_parameter_value(i, "Glow", glow)
    eal.save_asset(p)
    return i


purple = mi("MI_BB_WindowPurple", unreal.LinearColor(0.55, 0.22, 1.0, 1.0), 7.0)
frame = mi("MI_BB_WindowFrame", unreal.LinearColor(0.01, 0.01, 0.015, 1.0), 1.0)

les.set_current_level_by_name("L_CD_Hall")
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("ControlWindow_"):
        eas.destroy_actor(a)
cube = unreal.load_asset("/Engine/BasicShapes/Cube")
WX, WY, WZ, W, H = 11772.0, 380.0, 1390.0, 900.0, 250.0


def box(label, c, size, mat):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, c, unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    a.set_folder_path("Story/ControlWindow")
    smc = a.static_mesh_component
    smc.set_static_mesh(cube)
    smc.set_material(0, mat)
    smc.set_collision_profile_name("NoCollision")
    smc.set_editor_property("cast_shadow", False)
    a.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    return a


glass = box("ControlWindow_Glass", unreal.Vector(WX, WY, WZ), (4, W, H), purple)
T = 14.0
box("ControlWindow_FrameTop", unreal.Vector(WX - 4, WY, WZ + H / 2 + T / 2), (12, W + 2 * T, T), frame)
box("ControlWindow_FrameBottom", unreal.Vector(WX - 4, WY, WZ - H / 2 - T / 2), (12, W + 2 * T, T + 6), frame)
box("ControlWindow_FrameL", unreal.Vector(WX - 4, WY - W / 2 - T / 2, WZ), (12, T, H), frame)
box("ControlWindow_FrameR", unreal.Vector(WX - 4, WY + W / 2 + T / 2, WZ), (12, T, H), frame)
for k, y in enumerate((-W / 6, W / 6)):
    box("ControlWindow_Mullion%d" % k, unreal.Vector(WX - 3, WY + y, WZ), (8, 6, H), frame)
for k in range(6):
    box("ControlWindow_Blind%d" % k, unreal.Vector(WX - 3, WY, WZ + H / 2 - 26 - k * 16), (6, W, 5), frame)
light = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(WX - 40, WY, WZ), unreal.Rotator(0, 0, 180))
light.set_actor_label("ControlWindow_Light")
light.set_folder_path("Story/ControlWindow")
lc = light.get_component_by_class(unreal.RectLightComponent)
lc.set_editor_property("light_color", unreal.Color(170, 80, 255, 255))
lc.set_editor_property("intensity", 60.0)
lc.set_editor_property("attenuation_radius", 3200.0)
lc.set_editor_property("source_width", W)
lc.set_editor_property("source_height", H)
lc.set_editor_property("barn_door_angle", 60.0)
lc.set_editor_property("barn_door_length", 40.0)
lc.set_mobility(unreal.ComponentMobility.MOVABLE)
light.set_actor_rotation(unreal.Rotator(0, 0, 180), False)

act = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "Act_HallReveal":
        act = a
if not act:
    act = eas.spawn_actor_from_class(unreal.BBFlagAction, unreal.Vector(9100, 0, 910), unreal.Rotator(0, 0, 0))
    act.set_actor_label("Act_HallReveal")
    act.set_folder_path("Story")
act.set_editor_property("trigger_flag", "hall_entered")
act.set_editor_property("lines_delay", 0.6)
act.set_editor_property("lock_player", True)
line = unreal.BBLine()
line.set_editor_property("speaker", "리온")
line.set_editor_property("text", "……저 위, 제어실에 불이 켜져 있어.")
line.set_editor_property("duration", 2.8)
act.set_editor_property("lines", [line])
try:
    act.set_editor_property("look_target", glass)
    act.set_editor_property("look_time", 1.8)
    print("look target set")
except Exception as e:
    print("look target not available yet (build first):", e)
print("window", glass.get_actor_location(), "light", light.get_actor_location(), light.get_actor_rotation())
les.set_current_level_by_name("L_B_Lobby")
print("saved", les.save_all_dirty_levels())
# [AI] 끝
