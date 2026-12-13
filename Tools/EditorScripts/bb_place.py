# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, json
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
DUMP = r"C:\Users\USER\AppData\Local\Temp\claude\bfdcaf334104ec5b\0a1f67e4-3f2b-454a-a217-70f08b349979\scratchpad\blend_dump.json"
OX = 7645.0
def bw(bx, by, bz):
    return unreal.Vector(by * 100.0 + OX, bx * 100.0, bz * 100.0)
bb = [(str(a.asset_name), str(a.package_name)) for a in reg.get_assets_by_path("/Game/BB_Layout", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"]
NOCOLL = ("BB_03_LIGHTING", "BB_CR_05_LIGHTS_CAMERAS_MARKERS", "BB_CR_04_CABLES_WEAR", "BB_15_FAILING_DISPLAY_SIGNAL")
for n, p in bb:
    m = unreal.EditorAssetLibrary.load_asset(p)
    bs = m.get_editor_property("body_setup")
    if n not in NOCOLL and bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        m.set_editor_property("body_setup", bs)
        unreal.EditorAssetLibrary.save_asset(p)
pp = {str(a.asset_name): str(a.package_name) for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"}
def ppm(n):
    return unreal.EditorAssetLibrary.load_asset(pp[n])
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
removed = trimmed = 0
for a in eas.get_all_level_actors():
    f = str(a.get_folder_path())
    if f.startswith("D"):
        eas.destroy_actor(a)
        removed += 1
        continue
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    l = a.get_actor_location()
    yaw = a.get_actor_rotation().yaw
    if f.startswith("C/Shell/SideWalls"):
        start = l.x if abs(yaw) < 1 else l.x - 300
        if start >= 9225 - 1:
            eas.destroy_actor(a)
            trimmed += 1
        elif start >= 8925 - 1:
            a.static_mesh_component.set_static_mesh(ppm("SM_Wall_Plain_100"))
            a.set_actor_scale3d(unreal.Vector(1.2, 1.0, 1.0))
            if abs(yaw) > 1:
                a.set_actor_location(unreal.Vector(9045, l.y, l.z), False, False)
            trimmed += 1
    elif f.startswith("C/Shell/Ceiling") and l.x >= 9025 - 1:
        eas.destroy_actor(a)
        trimmed += 1
    elif f.startswith("C/Shell/Floor") and l.x >= 9225 - 1:
        eas.destroy_actor(a)
        trimmed += 1
def wall(n, loc, yaw, scale=None):
    act = eas.spawn_actor_from_object(ppm(n), unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    act.set_folder_path("C/Shell/BackJoin")
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
for k in range(10):
    wall("SM_Wall_Plain_300", (9068, -1500 + k * 300, 900), 90.0, (1.0, 1.0, 0.75))
for y0 in (-1430, 1300):
    for z in (0, 400, 800):
        wall("SM_Wall_Plain_100", (9030, y0, z), 90.0, (1.3, 1.0, 1.0))
les.save_current_level()
print("hall: removed old stage", removed, "trimmed", trimmed)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if not isinstance(a, (unreal.WorldSettings, unreal.Brush)):
        eas.destroy_actor(a)
for n, p in bb:
    act = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(p), unreal.Vector(OX, 0, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
    act.set_actor_label(n)
    act.set_folder_path("BB/Layout")
    if n in NOCOLL:
        act.static_mesh_component.set_collision_profile_name("NoCollision")
d = json.load(open(DUMP, encoding="utf-8"))
nl = 0
for o in d["objects"]:
    if o["type"] != "LIGHT" or o["loc"][1] < 2.5:
        continue
    kind, watts, col = o["light"]
    if watts <= 0:
        continue
    loc = bw(*o["loc"])
    color = unreal.LinearColor(col[0], col[1], col[2], 1.0).to_rgbe() if False else unreal.Color(r=int(min(1, col[0]) * 255), g=int(min(1, col[1]) * 255), b=int(min(1, col[2]) * 255), a=255)
    if kind == "SPOT":
        a = eas.spawn_actor_from_class(unreal.SpotLight, loc, unreal.Rotator(roll=0.0, pitch=-60.0, yaw=0.0))
        cd = min(watts * 0.25, 350.0)
    else:
        a = eas.spawn_actor_from_class(unreal.PointLight, loc)
        cd = min(watts * 0.9, 280.0)
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("light_color", color)
    c.set_editor_property("attenuation_radius", 900.0 if watts < 150 else 1500.0)
    a.set_actor_label("BBL_" + o["name"].replace("/", "_").replace("|", "_").replace(" ", "")[:40])
    a.set_folder_path("BB/Lights")
    nl += 1
nm = 0
for o in d["objects"]:
    if o["type"] != "EMPTY":
        continue
    if not (o["name"].startswith("BB_") or o["name"].startswith("LINK_") or o["name"].startswith("CR_") or o["name"] in ("KaneSpawn", "EveSpawn")):
        continue
    t = eas.spawn_actor_from_class(unreal.TargetPoint, bw(*o["loc"]))
    t.set_actor_label("MK_" + o["name"])
    t.set_folder_path("BB/Markers")
    nm += 1
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(9500, 0, 0))
fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property("fog_density", 0.02)
fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.002, 0.002, 0.004, 1.0))
fc.set_editor_property("enable_volumetric_fog", True)
fog.set_folder_path("BB/Lighting")
les.save_current_level()
print("backstage: meshes", len(bb), "lights", nl, "markers", nm)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
