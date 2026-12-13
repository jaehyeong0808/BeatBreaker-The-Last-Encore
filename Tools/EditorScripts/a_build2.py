# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Deko_MatrixDemo/City", "/Game/NeonStrips", "/Game/Scene_Warehouse"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
for a in eas.get_all_level_actors():
    if a.get_folder_path() and str(a.get_folder_path()).startswith("A/Props") or isinstance(a, unreal.SkyAtmosphere) or str(a.get_folder_path()).startswith("A/Lights"):
        eas.destroy_actor(a)
def sm(name, loc, yaw=0.0, folder="A/Props", label=None, scale=None, pitch=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
def bounds(name):
    b = unreal.EditorAssetLibrary.load_asset(idx[name]).get_bounding_box()
    return b
def light(cls, loc, rot, intensity, color, attn, label, cone=None):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=rot[0], yaw=rot[1]))
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("light_color", color)
    c.set_editor_property("attenuation_radius", attn)
    if cone:
        c.set_editor_property("outer_cone_angle", cone)
        c.set_editor_property("inner_cone_angle", cone * 0.6)
    a.set_actor_label(label)
    a.set_folder_path("A/Lights")
    return a
X0 = 3600.0
WARM = unreal.Color(r=255, g=190, b=120, a=255)
sm("SM_street_2", (3600, 1050, 0), 0.0, "A/Ground", "Street_UnderBuilding")
lamps = [(800, -700, 90.0, True), (800, 700, -90.0, False), (1800, -700, 90.0, False), (1800, 700, -90.0, True), (2800, -700, 90.0, True), (2800, 700, -90.0, False)]
for i, (x, y, yaw, lit) in enumerate(lamps):
    sm("SM_Lantern", (x, y, 0), yaw, "A/Props/StreetLamps", "StreetLamp_%d" % i)
    if lit:
        hy = y + (150 if yaw > 0 else -150)
        light(unreal.SpotLight, (x, hy, 610), (-90.0, 0.0), 900.0, WARM, 1800.0, "LampLight_%d" % i, 60.0)
for side, y in (("L", -280), ("R", 280)):
    sm("SM_BLDG_Prop_Lamp_Wall_A01_N1", (X0, y, 340), 90.0, "A/Props/Entrance", "EntranceLamp_" + side)
light(unreal.PointLight, (X0 - 60, -280, 320), (0.0, 0.0), 120.0, WARM, 700.0, "EntranceLampLight_L")
sm("SM_Sign_1a", (X0 - 40, -300, 430), 90.0, "A/Props/Entrance", "Marquee_ECHO_Sign")
for i, y in enumerate((-96, 108, 312)):
    sm("SM_NeonStrip_2m", (X0 - 60, y, 420), 0.0, "A/Props/Entrance", "Marquee_Neon_%d" % i)
light(unreal.RectLight, (X0 - 150, 0, 400), (20.0, 0.0), 60.0, unreal.Color(r=170, g=110, b=255, a=255), 900.0, "MarqueeGlow")
poster = sm("/Engine/BasicShapes/Cube.Cube", (X0 - 5, -520, 165), 0.0, "A/Props/Entrance", "POSTER_PLACEHOLDER", (0.04, 1.0, 1.4))
for y in (-1050, -300, 300, 1050):
    w = 1.5 if abs(y) > 1000 else 1.0
    sm("SM_PlywoodBoards_A01_N1", (X0 - 6, y, 60), 90.0, "A/Props/Boards", None, (w, 1.0, 1.0))
sm("SM_StandingSignAd_A01_N1", (X0 - 320, 420, 0), 205.0, "A/Props/Street")
sm("SM_barrel_1", (X0 - 420, -880, 0), 0.0, "A/Props/Street")
sm("SM_barrel_1", (X0 - 360, -960, 0), 40.0, "A/Props/Street")
sm("SM_barrel_1", (X0 - 470, -980, 0), 75.0, "A/Props/Street", None, None, 88.0)
for k in range(3):
    sm("SM_WoodenPallet_B01_N1", (X0 - 520, 980, 12 * k), 10.0 * k, "A/Props/Street")
sm("SM_Rubble_03", (X0 - 380, -480, 0), 0.0, "A/Props/Rubble")
sm("SM_Rubble_02", (2100, 320, 0), 30.0, "A/Props/Rubble")
sm("SM_Rubble_04", (X0 - 260, 820, 0), 120.0, "A/Props/Rubble")
sm("SM_Rubble_01", (1300, -350, 0), 70.0, "A/Props/Rubble")
sm("SM_Scaffolding_G01_N1", (X0 - 230, 760, 0), 90.0, "A/Props/Street", "Scaffolding")
x = -200.0
while x < X0 - 100:
    sm("SM_Fence_ChainLink_A01_N1", (x, -1900, 0), 0.0, "A/Props/Boundary")
    x += 405.0
cb = bounds("SM_ShippingContainer_A01_N1")
print("container dims", cb.max.x - cb.min.x, cb.max.y - cb.min.y, cb.max.z - cb.min.z, cb.min)
cx = cb.max.x - cb.min.x
for i, x in enumerate((-100, -100 + cx + 80, -100 + 2 * (cx + 80))):
    n = ["SM_ShippingContainer_A01_N1", "SM_ShippingContainer_B01_N1", "SM_ShippingContainer_A01_N1"][i]
    sm(n, (x - cb.min.x, 1900 - cb.min.y, 0), 0.0, "A/Props/Boundary")
y = -2000.0
while y < 2000:
    sm("SM_fence_2_a", (-300, y, 0), 90.0, "A/Props/Boundary")
    y += 320.0
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.DirectionalLight):
        dc = a.get_component_by_class(unreal.DirectionalLightComponent)
        dc.set_editor_property("intensity", 0.15)
        dc.set_editor_property("atmosphere_sun_light", False)
    if isinstance(a, unreal.SkyLight):
        a.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity", 1.0)
    if isinstance(a, unreal.PostProcessVolume):
        s = a.settings
        s.set_editor_property("auto_exposure_min_brightness", -2.0)
        s.set_editor_property("auto_exposure_max_brightness", 2.0)
        a.set_editor_property("settings", s)
les.save_current_level()
print("actors:", len(eas.get_all_level_actors()))
# [AI] 끝
