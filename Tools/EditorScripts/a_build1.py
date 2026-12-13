# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
LEVEL = "/Game/BeatBreaker/Maps/L_A_EntrancePlaza"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if cur.startswith(LEVEL):
    for a in eas.get_all_level_actors():
        if not isinstance(a, (unreal.WorldSettings, unreal.Brush)):
            eas.destroy_actor(a)
elif unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    les.load_level(LEVEL)
    for a in eas.get_all_level_actors():
        if not isinstance(a, (unreal.WorldSettings, unreal.Brush)):
            eas.destroy_actor(a)
else:
    les.new_level(LEVEL)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Deko_MatrixDemo/City"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
def sm(name, loc, yaw=0.0, folder="A", label=None, scale=None):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name])
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
X0 = 3600.0
def row_along_y(pieces, y_start, z, x=X0, yaw=90.0, folder="A/Building/Front"):
    y = y_start
    for name, length in pieces:
        sm(name, (x, y, z), yaw, folder)
        y += length
P3, P2 = ("SM_Wall_Plain_Outward_300", 300), ("SM_Wall_Plain_Outward_200", 200)
row_along_y([("SM_Wall_Window_Medium_03", 300), P3, P2, ("SM_Wall_Window_Small_01", 200)], -1200, 0)
sm("SM_Wall_Door_Large_01", (X0, -150, 0), 90.0, "A/Building/Front", "Entrance_Wall")
sm("SM_Door_01", (X0, -150, 0), 90.0, "A/Building/Front", "Entrance_Door")
row_along_y([("SM_Wall_Window_Small_01", 200), P2, P3, ("SM_Wall_Window_Medium_03", 300)], 200, 0)
T = ("SM_Wall_Window_Tall_01", 300)
row_along_y([T, P3, T, P3, P3, T, P3, T], -1200, 400)
S = ("SM_Wall_Window_Small_02", 300)
row_along_y([S, P3, P3, P3, P3, P3, P3, S], -1200, 800)
for z in (0, 400, 800):
    for i in range(3):
        sm("SM_Wall_Plain_Outward_300", (X0 + i * 300, -1200, z), 0.0, "A/Building/Sides")
        sm("SM_Wall_Plain_Outward_300", (X0 + i * 300 + 300, 1200, z), 180.0, "A/Building/Sides")
    for i in range(8):
        sm("SM_Wall_Plain_300", (X0 + 900, -1200 + i * 300, z), 90.0, "A/Building/Back")
for ix in range(5):
    for iy in range(6):
        sm("SM_Ceiling_02", (X0 + ix * 200, -1000 + iy * 400, 1242), 0.0, "A/Building/Roof")
sm("SM_street_2", (-500, 1050, 0), 0.0, "A/Ground", "Street")
ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(300, 0, 120), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
ps.set_folder_path("A")
moon = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(roll=0.0, pitch=-35.0, yaw=200.0))
moon.set_actor_label("Moonlight")
mc = moon.get_component_by_class(unreal.DirectionalLightComponent)
mc.set_editor_property("intensity", 0.3)
mc.set_editor_property("light_color", unreal.Color(r=150, g=170, b=255, a=255))
mc.set_editor_property("atmosphere_sun_light", True)
sky = eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
sl = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 300))
slc = sl.get_component_by_class(unreal.SkyLightComponent)
slc.set_editor_property("real_time_capture", True)
slc.set_editor_property("intensity", 0.4)
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property("fog_density", 0.03)
fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.01, 0.012, 0.025, 1.0))
fc.set_editor_property("enable_volumetric_fog", True)
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
ppv.set_actor_label("PP_Night")
ppv.set_editor_property("unbound", True)
s = ppv.settings
s.set_editor_property("override_auto_exposure_min_brightness", True)
s.set_editor_property("auto_exposure_min_brightness", -3.0)
s.set_editor_property("override_auto_exposure_max_brightness", True)
s.set_editor_property("auto_exposure_max_brightness", -1.0)
ppv.set_editor_property("settings", s)
for a in (sky, sl, fog, ppv, moon):
    a.set_folder_path("A/Lighting")
les.save_current_level()
print("actors:", len(eas.get_all_level_actors()))
# [AI] 끝
