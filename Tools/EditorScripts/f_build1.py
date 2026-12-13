# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Scene_Warehouse", "/Game/Sci_Fi_Light", "/Game/Deko_MatrixDemo/Apartment"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    f = str(a.get_folder_path())
    if f.startswith("F") or f.startswith("E/Doors") or f.startswith("Corridor"):
        eas.destroy_actor(a)
def sm(name, loc, yaw=0.0, folder="F", label=None, scale=None, pitch=0.0, roll=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
def place(name, cx, cy, yaw=0.0, z=0.0, folder="F/Props", label=None, pitch=0.0, roll=0.0, scale=None):
    act = sm(name, (cx, cy, 3000), yaw, folder, label, scale, pitch, roll)
    o, e = act.get_actor_bounds(False)
    loc = act.get_actor_location()
    act.set_actor_location(unreal.Vector(loc.x + cx - o.x, loc.y + cy - o.y, loc.z + z - (o.z - e.z)), False, False)
    return act
def light(cls, loc, rot, cd, color, attn, label, cone=None, shadows=True, folder="F/Lights"):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=rot[0], yaw=rot[1]))
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("light_color", color)
    c.set_editor_property("attenuation_radius", attn)
    c.set_editor_property("cast_shadows", shadows)
    if cone:
        c.set_editor_property("outer_cone_angle", cone)
        c.set_editor_property("inner_cone_angle", cone * 0.5)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a
FZ = 100.0
plain200 = unreal.EditorAssetLibrary.load_asset(idx["SM_Wall_Plain_200"])
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) != "E/Shell/Walls" or not isinstance(a, unreal.StaticMeshActor):
        continue
    l = a.get_actor_location()
    if abs(l.z) > 1:
        continue
    if abs(l.y + 1000) < 1 and abs(l.x - 10165) < 1:
        eas.destroy_actor(a)
    elif abs(l.y + 1000) < 1 and abs(l.x - 10465) < 1:
        a.static_mesh_component.set_static_mesh(plain200)
        a.set_actor_location(unreal.Vector(10565, -1000, 0), False, False)
    elif abs(l.y - 1000) < 1 and abs(l.x - 10465) < 1:
        eas.destroy_actor(a)
    elif abs(l.y - 1000) < 1 and abs(l.x - 10765) < 1:
        a.static_mesh_component.set_static_mesh(plain200)
sm("SM_Wall_Door_Large_01", (10215, -1000, FZ), 0.0, "E/Doors", "E_Door_ToCorridor")
sm("SM_Wall_Door_Large_01", (10515, 1000, FZ), 180.0, "E/Doors", "E_Door_ToG_Wall")
sm("SM_Door_Single_01", (10275, 1010, FZ + 1), 0.0, "E/Doors", "Door_ToG_Locked", (1.43, 1.0, 1.0))
place("SM_Controller_1", 10620, 950, 180.0, FZ, "E/Doors", "E_GuidePanel")
place("SM_Screen_1", 10620, 975, 180.0, FZ + 110, "E/Doors", "E_GuidePanelScreen")
RED = unreal.Color(r=255, g=50, b=40, a=255)
BLUE = unreal.Color(r=70, g=130, b=255, a=255)
light(unreal.PointLight, (10400, 880, 380), (0.0, 0.0), 14.0, RED, 500.0, "E_LockLight", None, True, "E/Doors")
CX0, CX1, CY0, CY1 = 10235.0, 10535.0, -1000.0, -2500.0
for j in range(5):
    sm("SM_Floor_01", (CX0, CY0 - 300 * j, FZ), 0.0, "Corridor/Floor")
    sm("SM_Wall_Plain_300", (CX0 - 20, CY1 + 300 * j, FZ), 90.0, "Corridor/Walls")
    sm("SM_Wall_Plain_300", (CX1, CY1 + 300 * j, FZ), 90.0, "Corridor/Walls")
for yc in (-1200, -1600, -2000, -2400):
    for xc in (CX0, CX0 + 200):
        sm("SM_Ceiling_02", (xc, yc, FZ + 442), 0.0, "Corridor/Ceiling")
for k, y in enumerate((-1250, -1650, -2050, -2400)):
    side = -1 if k % 2 == 0 else 1
    x = CX0 + 2 if side < 0 else CX1 - 2
    sm("SM_Sci_Fi_Louver_Light", (x, y, FZ + 300), 90.0 if side < 0 else -90.0, "Corridor/Lights")
    light(unreal.PointLight, (x + 40 * (-side), y, FZ + 300), (0.0, 0.0), 10.0, BLUE, 450.0, "Corridor_BlueLight_%d" % k, None, True, "Corridor/Lights")
FX0, FX1, FY0, FY1, FH = 9635.0, 10835.0, -2500.0, -3700.0, 800.0
for i in range(4):
    for j in range(4):
        sm("SM_Floor_01", (FX0 + 300 * i, FY0 - 300 * j, FZ), 0.0, "F/Shell/Floor")
for i in range(6):
    for yc in (-2700, -3100, -3500):
        sm("SM_Ceiling_02", (FX0 + 200 * i, yc, FZ + FH + 42), 0.0, "F/Shell/Ceiling")
for z in (FZ, FZ + 400):
    for i in range(4):
        x = FX0 + 300 * i
        if not (z == FZ and abs(x - CX0) < 1):
            sm("SM_Wall_Plain_300", (x, FY0, z), 0.0, "F/Shell/Walls")
        sm("SM_Wall_Plain_300", (x + 300, FY1 - 20, z), 180.0, "F/Shell/Walls")
    for k in range(4):
        sm("SM_Wall_Plain_300", (FX0 - 20, FY1 + 300 * k, z), 90.0, "F/Shell/Walls")
        sm("SM_Wall_Plain_300", (FX1, FY1 + 300 * k, z), 90.0, "F/Shell/Walls")
place("SM_power_box_1", FX0 + 140, -3100, 90.0, FZ, "F/Props/Power", "F_PowerDevice")
place("SM_Ind_Fac_Panel_ElectricalBox_Metal_Worn_03", FX0 + 30, -2800, 90.0, FZ + 120, "F/Props/Power")
place("SM_Controller_1", FX1 - 120, -2800, -90.0, FZ, "F/Props/Control", "F_ControlDevice")
place("SM_ComputerMonitor_A01_N1", FX1 - 120, -2800, -90.0, FZ + 101, "F/Props/Control", "F_ControlMonitor")
dummy_cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Variant_Combat/Blueprints/Interactables/BP_CombatDummy")
dm = eas.spawn_actor_from_class(dummy_cls, unreal.Vector(10385, -3250, FZ + 5), unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
dm.set_actor_label("PracticeRobot_Placeholder")
dm.set_folder_path("F/Gameplay")
gl = unreal.EditorAssetLibrary.load_blueprint_class("/Game/STAGE/Blueprint/light_props/BP_ground_SquareLight")
for k, (x, y, yaw) in enumerate(((10085, -2850, 45.0), (10685, -2850, 135.0), (10085, -3550, -45.0), (10685, -3550, -135.0))):
    g = eas.spawn_actor_from_class(gl, unreal.Vector(x, y, FZ), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    g.set_actor_label("F_RehearsalGroundLight_%d" % k)
    g.set_folder_path("F/Props/RehearsalLights")
for k, (x, y) in enumerate(((10235, -3100), (10535, -3100))):
    light(unreal.SpotLight, (x, y, FZ + 780), (-90.0, 0.0), 40.0, BLUE, 1200.0, "F_RehearsalLight_%d" % k, 40.0)
light(unreal.PointLight, (9800, -2650, FZ + 600), (0.0, 0.0), 10.0, RED, 700.0, "F_EmergencyLight")
for k, (x, y, r) in enumerate(((10700, -3550, 0), (10760, -3450, 30), (9760, -3600, 70))):
    place("SM_Ind_Aba_Storage_Barrel_Metal_Rust_01" if k != 1 else "SM_Ind_Aba_Storage_Barrel_Metal_Blue_01", x, y, r, FZ, "F/Props/Clutter")
place("SM_Ind_Aba_Box_Dusty_Metal_Pristine_01", 9800, -2650, 10.0, FZ, "F/Props/Clutter")
place("SM_Ind_Aba_Tarp_Wrinkled_01", 10600, -3620, 0.0, FZ, "F/Props/Clutter")
for x in (9900, 10850):
    pass
les.save_current_level()
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def open_line(a, b):
    return not unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*a), unreal.Vector(*b), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
print("E -> corridor open:", open_line((10385, -800, 200), (10385, -1300, 200)))
print("corridor -> F open:", open_line((10385, -2300, 200), (10385, -2800, 200)))
print("E -> G door blocked:", not open_line((10345, 800, 200), (10345, 1200, 200)))
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
