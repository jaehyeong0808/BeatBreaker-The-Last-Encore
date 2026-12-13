# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, random
random.seed(7)
LEVEL = "/Game/BeatBreaker/Maps/L_CD_Hall"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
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
chair = unreal.EditorAssetLibrary.load_asset(idx["theater_chair_red_plaid"])
ns = chair.get_editor_property("nanite_settings")
if not ns.enabled:
    ns.enabled = True
    chair.set_editor_property("nanite_settings", ns)
    unreal.EditorAssetLibrary.save_asset(idx["theater_chair_red_plaid"])
cbs = chair.get_editor_property("body_setup")
if cbs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
    cbs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    chair.set_editor_property("body_setup", cbs)
    unreal.EditorAssetLibrary.save_asset(idx["theater_chair_red_plaid"])
def sm(name, loc, yaw=0.0, folder="C", label=None, scale=None, pitch=0.0, roll=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
def place(name, cx, cy, yaw=0.0, z=0.0, folder="C/Props", label=None, pitch=0.0, roll=0.0, scale=None):
    act = sm(name, (cx, cy, 2000), yaw, folder, label, scale, pitch, roll)
    o, e = act.get_actor_bounds(False)
    loc = act.get_actor_location()
    act.set_actor_location(unreal.Vector(loc.x + cx - o.x, loc.y + cy - o.y, loc.z + z - (o.z - e.z)), False, False)
    return act
def light(cls, loc, rot, cd, color, attn, label, cone=None, shadows=True, folder="C/Lights"):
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
XB, XS, XSB = 5625.0, 8145.0, 9545.0
YW, YS, H, SH = 1400.0, 1000.0, 1200.0, 100.0
for i in range(13):
    for j in range(10):
        sm("SM_Floor_01", (XB + i * 300, -1200 + j * 300, 0), 0.0, "C/Shell/Floor")
for i in range(5):
    for j in range(7):
        sm("SM_Floor_01", (XS + i * 300, -750 + j * 300, SH), 0.0, "D/Stage/Top")
for i in range(20):
    for yc in (-1200, -800, -400, 0, 400, 800, 1200):
        sm("SM_Ceiling_02", (XB + i * 200, yc, H + 42), 0.0, "C/Shell/Ceiling")
sm("SM_Wall_Door_Large_01", (XB, -150, 0), 90.0, "C/Shell/BackWall", "HallDoor_Wall")
sm("SM_Door_01", (XB, -150, 0), 90.0, "C/Shell/BackWall", "HallDoor_Door")
for y in (-600, -400, 200, 400):
    sm("SM_Wall_Plain_200", (XB, y, 0), 90.0, "C/Shell/BackWall")
for k in range(4):
    sm("SM_Wall_Plain_300", (XB, -600 + k * 300, 400), 90.0, "C/Shell/BackWall")
for y in (-1400, -1000, 600, 1000):
    for z in (0, 400):
        sm("SM_Wall_Plain_200", (XB, y, z), 90.0, "C/Shell/BackWall")
        sm("SM_Wall_Plain_200", (XB, y + 200, z), 90.0, "C/Shell/BackWall")
row800 = [("SM_Wall_Plain_300", 300)] * 3 + [("SM_Wall_Window_Wide_02", 600)] + [("SM_Wall_Plain_300", 300)] * 2 + [("SM_Wall_Window_Wide_02", 600)] + [("SM_Wall_Plain_300", 300)] * 3
y = -1400.0
for n, ln in row800:
    if y >= 1400:
        break
    sm(n, (XB, y, 800), 90.0, "C/Shell/BackWall")
    y += ln
for z in (0, 400, 800):
    x = XB
    k = 0
    while x < XS + 1500:
        n = "SM_Wall_Plain_300"
        sm(n, (x, -YW, z), 0.0, "C/Shell/SideWalls")
        sm(n, (x + 300, YW, z), 180.0, "C/Shell/SideWalls")
        x += 300
        k += 1
for x in (6300, 7100, 7900):
    for z in (0, 400, 800):
        sm("SM_Pillar_Half_01", (x, -YW, z), 0.0, "C/Shell/Pillars")
        sm("SM_Pillar_Half_01", (x, YW, z), 180.0, "C/Shell/Pillars")
for y0 in (-YW, YS):
    y = y0
    while y < y0 + (YW - YS) - 1:
        for z in (0, 400, 800):
            sm("SM_Wall_Plain_200", (XS, y, z), 90.0, "D/Proscenium")
        y += 200
for k in range(7):
    sm("SM_Wall_Plain_300", (XS, -YS + k * 300, 800), 90.0, "D/Proscenium")
for k in range(7):
    sm("SM_Wall_Plain_300", (XS, -YS + k * 300, 0), 90.0, "D/Stage/Front", None, (1.0, 1.0, SH / 400.0))
stairs = sm("SM_Stairs_02", (XS, -100, 0), 90.0, "D/Stage/Front", "StageStairs", (2.0, 1.0, 1.0))
for z in (0, 400):
    x = XS
    while x < XSB:
        n = "SM_Wall_Door_200" if (z == 0 and abs(x - (XS + 900)) < 1) else "SM_Wall_Plain_300"
        ln = 200 if n == "SM_Wall_Door_200" else 300
        sm(n, (x, -YS, z), 0.0, "D/Stage/Wings")
        sm(n, (x + ln, YS, z), 180.0, "D/Stage/Wings")
        x += ln
for side, y, yaw in (("L", -YS + 7, 0.0), ("R", YS - 7, 180.0)):
    sm("SM_Door_Single_01", (XS + 930 if side == "L" else XS + 1070, y, SH), yaw, "D/Stage/Wings", "WingDoor_" + side)
cw = [("SM_Wall_Plain_300", 300)] * 2 + [("SM_Wall_Window_Wide_02", 600)] + [("SM_Wall_Plain_300", 300)] * 2
for z in (0, 400):
    for k in range(7):
        sm("SM_Wall_Plain_300", (XSB, -YS + k * 300, z), 90.0, "D/Stage/BackWall")
y = -YS
for n, ln in cw:
    sm(n, (XSB, y, 800), 90.0, "D/Stage/BackWall", "ControlRoomWindow" if "Wide" in n else None)
    y += ln
sm("SM_Wall_Plain_300", (XSB, 500, 800), 90.0, "D/Stage/BackWall")
for k in range(2):
    sm("SM_Wall_Plain_300", (XSB + 320, -300 + k * 300, 800), 90.0, "D/ControlRoom")
for i in range(2):
    sm("SM_Floor_01", (XSB + 20 + i * 150, 300 - 0, 800), 0.0, "D/ControlRoom", None, (0.5, 2.0, 1.0))
sm("SM_Wall_Plain_300", (XSB + 20, -300, 800), 0.0, "D/ControlRoom", None, (1.0, 1.0, 1.0))
sm("SM_Wall_Plain_300", (XSB + 320, 300, 800), 180.0, "D/ControlRoom", None, (1.0, 1.0, 1.0))
sm("SM_Ceiling_02", (XSB + 20, 0, 1242), 0.0, "D/ControlRoom", None, (1.5, 1.5, 1.0))
place("SM_ComputerMonitor_A01_N1", XSB + 220, -120, 180.0, 900.0, "D/ControlRoom")
place("SM_ComputerMonitor_A02_N1", XSB + 220, 80, 200.0, 900.0, "D/ControlRoom")
place("SM_Table_1", XSB + 220, -20, 90.0, 800.0, "D/ControlRoom")
PURPLE = unreal.Color(r=170, g=90, b=255, a=255)
light(unreal.PointLight, (XSB + 200, 0, 1020), (0.0, 0.0), 220.0, PURPLE, 900.0, "ControlRoomPurple", None, True, "D/Lights")
light(unreal.RectLight, (XSB + 40, 0, 1000), (0.0, 180.0), 60.0, PURPLE, 1600.0, "ControlRoomSpill", None, False, "D/Lights")
CHAIR_YAW = -90.0
seats = 0
for r in range(15):
    x = 6100 + r * 110
    for side in (-1, 1):
        for s in range(15):
            yy = side * (230 + s * 75)
            roll = random.random()
            if roll < 0.07:
                continue
            if roll < 0.10:
                place("theater_chair_red_plaid", x, yy, CHAIR_YAW + random.uniform(-40, 40), 0.0, "C/Seats/Fallen", None, 0.0, 90.0)
            else:
                a = sm("theater_chair_red_plaid", (x, yy, 0), CHAIR_YAW + random.uniform(-4, 4), "C/Seats/Rows")
                if roll > 0.96:
                    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-12.0, yaw=CHAIR_YAW + random.uniform(-20, 20)), False)
            seats += 1
BLUE = unreal.Color(r=110, g=170, b=255, a=255)
RED = unreal.Color(r=255, g=40, b=30, a=255)
GREEN = unreal.Color(r=60, g=255, b=120, a=255)
for k, x in enumerate(range(5800, 8100, 150)):
    for y in (-140, 140):
        sm("SM_Sci_Fi_Step_Light", (x, y, 0), 0.0 if y < 0 else 180.0, "C/Lights/AisleGuide")
    if k % 3 == 0:
        light(unreal.PointLight, (x, 0, 20), (0.0, 0.0), 5.0, BLUE, 300.0, "AisleGuideLight_%d" % k, None, False)
for k, (x, y, yaw) in enumerate(((6000, -YW + 22, 0.0), (7500, -YW + 22, 0.0), (6700, YW - 22, 180.0), (8000, YW - 22, 180.0))):
    sm("SM_Sci_Fi_Patterned_Wall_Light", (x, y, 360), yaw, "C/Lights/Fixtures", "EmergencyLamp_%d" % k)
    light(unreal.PointLight, (x, y + (40 if y < 0 else -40), 350), (0.0, 0.0), 8.0, RED, 700.0, "EmergencyLight_%d" % k)
for y in (-900, 900):
    tr = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(XB + 25, y, 330), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    c = tr.get_component_by_class(unreal.TextRenderComponent)
    c.set_text("EXIT")
    c.set_world_size(40.0)
    c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    c.set_text_render_color(unreal.Color(r=120, g=255, b=150, a=255))
    tr.set_folder_path("C/Props/Signs")
    light(unreal.PointLight, (XB + 60, y, 340), (0.0, 0.0), 6.0, GREEN, 350.0, "ExitGlow", None, False)
light(unreal.SpotLight, (XS + 700, 0, 1150), (-90.0, 0.0), 120.0, unreal.Color(r=200, g=210, b=255, a=255), 1800.0, "StageWorkLight", 35.0, True, "D/Lights")
place("SM_Rubble_03", 7300, 0, 20.0, 0.0, "C/Props/Rubble")
place("SM_Rubble_02", 6400, -60, 80.0, 0.0, "C/Props/Rubble")
place("SM_Rubble_04", XS - 250, 500, 0.0, 0.0, "C/Props/Rubble")
for k, n in enumerate(("SM_BooksPamphlets_B01_N1", "SM_BooksPamphlets_E01_N1", "SM_BooksPamphlets_H01_N1", "SM_BooksPamphlets_K01_N1")):
    place(n, 6000 + k * 520, (-1) ** k * 70, 40.0 * k, 0.0, "C/Props/Flyers")
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(7000, 0, 0))
fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property("fog_density", 0.02)
fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.002, 0.002, 0.004, 1.0))
fc.set_editor_property("enable_volumetric_fog", True)
fog.set_folder_path("C/Lighting")
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(7000, 0, 300))
ppv.set_actor_label("PP_Hall")
ppv.set_editor_property("unbound", True)
s = ppv.settings
s.set_editor_property("override_auto_exposure_min_brightness", True)
s.set_editor_property("auto_exposure_min_brightness", -3.0)
s.set_editor_property("override_auto_exposure_max_brightness", True)
s.set_editor_property("auto_exposure_max_brightness", 0.0)
ppv.set_editor_property("settings", s)
ppv.set_folder_path("C/Lighting")
ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(5800, 0, 120), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
ps.set_folder_path("C")
les.save_current_level()
print("seats", seats, "actors", len(eas.get_all_level_actors()))
# [AI] 끝
