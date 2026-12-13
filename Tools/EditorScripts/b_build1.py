# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
LEVEL = "/Game/BeatBreaker/Maps/L_B_Lobby"
TOOLS = r"C:\Users\USER\Documents\Unreal Projects\Asset_Test\Tools\ZoneA"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
cur = ues.get_editor_world().get_path_name()
if cur.startswith(LEVEL) or unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    if not cur.startswith(LEVEL):
        les.load_level(LEVEL)
    for a in eas.get_all_level_actors():
        if not isinstance(a, (unreal.WorldSettings, unreal.Brush)):
            eas.destroy_actor(a)
else:
    les.new_level(LEVEL)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Deko_MatrixDemo", "/Game/NeonStrips", "/Game/Sci_Fi_Light", "/Game/TheaterChair", "/Game/Scene_Warehouse"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
for n in ("SM_Floor_01", "SM_Ceiling_01", "SM_Ceiling_02"):
    m = unreal.EditorAssetLibrary.load_asset(idx[n])
    bs = m.get_editor_property("body_setup")
    if bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        m.set_editor_property("body_setup", bs)
        unreal.EditorAssetLibrary.save_asset(idx[n])
def sm(name, loc, yaw=0.0, folder="B", label=None, scale=None, pitch=0.0, roll=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
def place(name, cx, cy, yaw=0.0, z=0.0, folder="B/Props", label=None, pitch=0.0, roll=0.0, scale=None):
    act = sm(name, (cx, cy, 500), yaw, folder, label, scale, pitch, roll)
    o, e = act.get_actor_bounds(False)
    loc = act.get_actor_location()
    act.set_actor_location(unreal.Vector(loc.x + cx - o.x, loc.y + cy - o.y, loc.z + z - (o.z - e.z)), False, False)
    return act
def light(cls, loc, rot, cd, color, attn, label, cone=None, shadows=True, folder="B/Lights"):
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
X0, XE, YW, H = 3600.0, 5625.0, 600.0, 800.0
for i in range(7):
    for j in range(4):
        sm("SM_Floor_01", (X0 + i * 300, -300 + j * 300, 0), 0.0, "B/Shell/Floor")
for i in range(11):
    for yc in (-400, 0, 400):
        sm("SM_Ceiling_02", (X0 + i * 200, yc, H + 42), 0.0, "B/Shell/Ceiling")
for x, tag in ((X0, "Entrance"), (XE, "HallDoor")):
    sm("SM_Wall_Door_Large_01", (x, -150, 0), 90.0, "B/Shell/Walls", tag + "_Wall")
    sm("SM_Door_01", (x, -150, 0), 90.0, "B/Shell/Walls", tag + "_Door")
    for y in (-600, -400, 200, 400):
        sm("SM_Wall_Plain_200", (x, y, 0), 90.0, "B/Shell/Walls")
    for k in range(4):
        sm("SM_Wall_Plain_300", (x, -600 + k * 300, 400), 90.0, "B/Shell/Walls")
side = ["SM_Wall_Plain_300", "SM_Wall_Structure_01", "SM_Wall_Plain_300", "SM_Wall_Plain_300", "SM_Wall_Structure_02", "SM_Wall_Plain_300", "SM_Wall_Plain_300"]
for z in (0, 400):
    for i, n in enumerate(side):
        sm(n, (X0 + i * 300, -YW, z), 0.0, "B/Shell/Walls")
        sm(n, (X0 + i * 300 + 300, YW, z), 180.0, "B/Shell/Walls")
for x in (4200, 4800, 5400):
    for z in (0, 400):
        sm("SM_Pillar_Half_01", (x, -YW, z), 0.0, "B/Shell/Pillars")
        sm("SM_Pillar_Half_01", (x, YW, z), 180.0, "B/Shell/Pillars")
RED = unreal.Color(r=255, g=40, b=30, a=255)
GREEN = unreal.Color(r=60, g=255, b=120, a=255)
BLUE = unreal.Color(r=110, g=170, b=255, a=255)
for k, (x, y, yaw) in enumerate(((3950, -YW + 2, 0.0), (5150, -YW + 2, 0.0), (4550, YW - 2, 180.0))):
    sm("SM_Sci_Fi_Patterned_Wall_Light", (x, y, 330), yaw, "B/Lights/Fixtures", "EmergencyLamp_%d" % k)
    light(unreal.PointLight, (x, y + (40 if y < 0 else -40), 320), (0.0, 0.0), 25.0, RED, 650.0, "EmergencyLight_%d" % k)
sm("SM_Sci_Fi_X_Frame_Neon_Sign", (XE - 4, 30, 440), 90.0, "B/Lights/Fixtures", "ExitSign_Hall", None)
light(unreal.PointLight, (XE - 60, 0, 430), (0.0, 0.0), 30.0, GREEN, 500.0, "HallDoorGlow")
xs = list(range(3800, 5500, 200))
for k, x in enumerate(xs):
    for y in (-180, 180):
        sm("SM_NeonStrip_1m", (x, y, 1), 90.0, "B/Lights/FloorGuide", None, (1.0, 1.0, 0.6))
    if k % 2 == 0:
        light(unreal.PointLight, (x + 50, 0, 25), (0.0, 0.0), 6.0, BLUE, 320.0, "FloorGuideLight_%d" % k, None, False)
light(unreal.SpotLight, (X0 - 400, 0, 330), (-12.0, 0.0), 400.0, unreal.Color(r=140, g=160, b=255, a=255), 2600.0, "MoonThroughDoor", 22.0)
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(4600, 0, 0))
fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property("fog_density", 0.02)
fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.002, 0.002, 0.004, 1.0))
fc.set_editor_property("enable_volumetric_fog", True)
fog.set_folder_path("B/Lighting")
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(4600, 0, 300))
ppv.set_actor_label("PP_Lobby")
ppv.set_editor_property("unbound", True)
s = ppv.settings
s.set_editor_property("override_auto_exposure_min_brightness", True)
s.set_editor_property("auto_exposure_min_brightness", -3.0)
s.set_editor_property("override_auto_exposure_max_brightness", True)
s.set_editor_property("auto_exposure_max_brightness", 0.0)
ppv.set_editor_property("settings", s)
ppv.set_folder_path("B/Lighting")
place("SM_Counter", 4350, -470, 0.0, 0.0, "B/Props/Counter", "TicketCounter")
for k, n in enumerate(("SM_BooksPamphlets_A01_N1", "SM_BooksPamphlets_C01_N1", "SM_BooksPamphlets_F01_N1", "SM_BooksPamphlets_J01_N1", "SM_BooksPamphlets_M01_N1")):
    place(n, 4150 + k * 140, -260 + (k % 2) * 90, 25.0 * k, 0.0, "B/Props/Flyers")
for k in range(6):
    place("SM_Barriere_6", 4000 + k * 120, -170 if k != 4 else -150, 0.0, 0.0, "B/Props/Stanchions", None, 0.0, 0.0 if k != 4 else 85.0)
place("theater_chair_red_plaid", 4700, 420, 70.0, 0.0, "B/Props/Chairs")
place("theater_chair_red_plaid", 4880, 470, 160.0, 0.0, "B/Props/Chairs", None, 0.0, 90.0)
place("SM_Sci_Fi_Info_Terminal", 5350, 470, 200.0, 0.0, "B/Props/Guide", "GuideBoard")
place("SM_Rubble_02", 4500, 200, 30.0, 0.0, "B/Props/Rubble")
place("SM_Rubble_04", 5200, -420, 100.0, 0.0, "B/Props/Rubble")
place("SM_Rubble_01", 3900, 380, 15.0, 0.0, "B/Props/Rubble")
place("SM_PlywoodBoards_B01_N1", 5480, 560, 180.0, 0.0, "B/Props/Rubble", None, -8.0)
def poster(png, name, loc, xaxis):
    dst = "/Game/BeatBreaker/Posters"
    if not unreal.EditorAssetLibrary.does_asset_exist(dst + "/" + name):
        t = unreal.AssetImportTask()
        t.filename = TOOLS + "\\" + name + ".png"
        t.destination_path = dst
        t.automated = True
        t.save = True
        at.import_asset_tasks([t])
    mpath = dst + "/M_" + name[2:]
    if not unreal.EditorAssetLibrary.does_asset_exist(mpath):
        mat = at.create_asset("M_" + name[2:], dst, unreal.Material, unreal.MaterialFactoryNew())
        ts = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, 0)
        ts.set_editor_property("texture", unreal.EditorAssetLibrary.load_asset(dst + "/" + name))
        mel.connect_material_property(ts, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        r = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 250)
        r.set_editor_property("r", 0.85)
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.recompile_material(mat)
        unreal.EditorAssetLibrary.save_asset(mpath)
    p = sm("/Engine/BasicShapes/Plane.Plane", loc, 0.0, "B/Props/Posters", name.replace("T_", ""))
    p.set_actor_rotation(unreal.MathLibrary.make_rot_from_xy(unreal.Vector(*xaxis), unreal.Vector(0, 0, -1)), False)
    p.set_actor_scale3d(unreal.Vector(1.0, 1.5, 1.0))
    p.static_mesh_component.set_material(0, unreal.EditorAssetLibrary.load_asset(mpath))
    p.static_mesh_component.set_collision_profile_name("NoCollision")
poster("T_Poster_LUMINA_Scratched", "T_Poster_LUMINA_Scratched", (4400, YW - 3, 175), (-1, 0, 0))
poster("T_Poster_ECHO_Scribble", "T_Poster_ECHO_Scribble", (5000, YW - 3, 175), (-1, 0, 0))
tr = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(XE - 6, 0, 520), unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
trc = tr.get_component_by_class(unreal.TextRenderComponent)
trc.set_text("HALL")
trc.set_world_size(60.0)
trc.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
trc.set_text_render_color(unreal.Color(r=120, g=255, b=150, a=255))
tr.set_actor_label("Sign_HALL")
tr.set_folder_path("B/Props/Guide")
ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(3800, 0, 120), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
ps.set_folder_path("B")
les.save_current_level()
print("actors:", len(eas.get_all_level_actors()))
# [AI] 끝
