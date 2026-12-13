# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Deko_MatrixDemo/City"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
fixed = 0
for n, p in idx.items():
    if p.startswith("/Game/AbandonedPowerPlant/") and any(k in n for k in ("Wall", "Door", "Corner", "Pillar", "Platform")) or n.startswith("SM_Fence_ChainLink") or n.startswith("SM_PlywoodBoards"):
        m = unreal.EditorAssetLibrary.load_asset(p)
        bs = m.get_editor_property("body_setup")
        if bs and bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            m.set_editor_property("body_setup", bs)
            unreal.EditorAssetLibrary.save_asset(p)
            fixed += 1
print("collision set on", fixed, "meshes")
for a in eas.get_all_level_actors():
    f = str(a.get_folder_path())
    if f.startswith("A/Surround") or f.startswith("A/Building/Trim") or f.startswith("A/Blockers"):
        eas.destroy_actor(a)
def sm(name, loc, yaw=0.0, folder="A/Surround", label=None, scale=None):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
L = {"P3": ("SM_Wall_Plain_Outward_300", 300), "P2": ("SM_Wall_Plain_Outward_200", 200), "S": ("SM_Wall_Window_Small_02", 300), "T": ("SM_Wall_Window_Tall_01", 300), "M": ("SM_Wall_Window_Medium_03", 300), "W": ("SM_Wall_Window_Wide_01", 600), "ST": ("SM_Wall_Structure_01", 300), "SS": ("SM_Wall_Window_Small_01", 200)}
def run(seq, start, axis, sign, fixed, yaw, z, folder, end_origin=False):
    pos = start
    for key in seq:
        name, length = L[key]
        if axis == "x":
            ox = pos + (length if end_origin else 0) * 1.0
            loc = (ox, fixed, z)
        else:
            oy = pos + (length if end_origin else 0) * 1.0
            loc = (fixed, oy, z)
        sm(name, loc, yaw, folder)
        pos += length
    return pos
X0, XB, YL, YR = 3600.0, -500.0, -2050.0, 2050.0
ground0 = ["M", "P3", "SS", "P3", "ST", "M", "P3", "P2", "S", "P3", "ST", "M", "P3", "P2"]
upper = ["S", "P3", "T", "P3", "W", "P3", "T", "S", "P3", "W", "P3", "P2"]
for z, seq in ((0, ground0), (400, upper)):
    run(seq, XB, "x", 1, YL, 0.0, z, "A/Surround/Left")
    run(seq, XB, "x", 1, YR, 180.0, z, "A/Surround/Right", end_origin=True)
back0 = ["P3", "M", "P3", "ST", "P3", "P2", "M", "P3", "ST", "P3", "M", "P3", "P3", "P2"]
back1 = ["T", "P3", "S", "P3", "W", "P3", "T", "P3", "S", "P3", "W", "P2"]
for z, seq in ((0, back0), (400, back1)):
    run(seq, YL, "y", 1, XB, -90.0, z, "A/Surround/Back", end_origin=True)
for z in (0, 400):
    run(["ST", "P3", "S" if z else "M"], -2075.0, "y", 1, X0, 90.0, z, "A/Surround/BuildingGapL")
    run(["S" if z else "M", "P3", "ST"], 1175.0, "y", 1, X0, 90.0, z, "A/Surround/BuildingGapR")
for z in (0, 400):
    for (x, y, yaw) in ((XB, YL, 0.0), (XB, YR, -90.0), (X0, YL, 90.0), (X0, YR, 180.0)):
        sm("SM_Corner_01", (x, y, z), yaw, "A/Surround/Corners")
for z in (0, 400, 800):
    sm("SM_Corner_01", (X0, -1200, z), 90.0, "A/Building/Trim")
    sm("SM_Corner_01", (X0, 1200, z), 180.0, "A/Building/Trim")
y = -1200.0
while y < 1200:
    sm("SM_Platform_200x100", (X0 - 100, y, 1220), 0.0, "A/Building/Trim", None, (1.0, 1.0, 1.0))
    y += 100.0 if False else 100.0
for i in range(9):
    sm("SM_Platform_200x100", (X0 + i * 100, -1100, 1220), 90.0, "A/Building/Trim")
    sm("SM_Platform_200x100", (X0 + i * 100 + 100, 1100, 1220), -90.0, "A/Building/Trim")
for name, loc, yaw in (("SM_BLDG_Prop_Lamp_Wall_C01_N1", (1200, YL, 330), 0.0), ("SM_BLDG_Prop_Lamp_Wall_C01_N1", (2400, YR, 330), 180.0), ("SM_BLDG_Prop_Lamp_Wall_C01_N1", (XB, 600, 330), -90.0)):
    sm(name, loc, yaw, "A/Surround/Details")
for (y, x) in ((-1900, 300), (-1950, 2300), (1950, 3100)):
    sm("SM_PlywoodBoards_F01_N1", (x, y if y < 0 else 2030, 60), 0.0 if y < 0 else 180.0, "A/Surround/Details")
lt = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(1200, YL + 80, 320))
c = lt.get_component_by_class(unreal.PointLightComponent)
c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
c.set_editor_property("intensity", 60.0)
c.set_editor_property("light_color", unreal.Color(r=255, g=170, b=110, a=255))
c.set_editor_property("attenuation_radius", 800.0)
lt.set_actor_label("SideWallLampLight")
lt.set_folder_path("A/Lights")
cube = "/Engine/BasicShapes/Cube.Cube"
def blocker(center, size, label):
    b = sm(cube, center, 0.0, "A/Blockers", label, (size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    b.set_actor_hidden_in_game(True)
    b.static_mesh_component.set_collision_profile_name("BlockAll")
    b.static_mesh_component.set_editor_property("cast_shadow", False)
    b.static_mesh_component.set_visibility(True)
    return b
H = 1500.0
blocker(((XB + X0) / 2, YL - 60, H / 2), (X0 - XB + 200, 100, H), "Blocker_Left")
blocker(((XB + X0) / 2, YR + 60, H / 2), (X0 - XB + 200, 100, H), "Blocker_Right")
blocker((XB - 60, 0, H / 2), (100, YR - YL + 200, H), "Blocker_Back")
blocker((X0 + 60, 0, H / 2), (100, YR - YL + 200, H), "Blocker_Front")
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SkyLight):
        slc = a.get_component_by_class(unreal.SkyLightComponent)
        slc.set_editor_property("real_time_capture", False)
        slc.recapture_sky()
les.save_current_level()
print("actors:", len(eas.get_all_level_actors()))
# [AI] 끝
