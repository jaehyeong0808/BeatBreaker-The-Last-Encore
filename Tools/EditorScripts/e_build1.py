# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
LEVEL = "/Game/BeatBreaker/Maps/L_E_Backstage"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Scene_Warehouse", "/Game/Sci_Fi_Light"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
cur = ues.get_editor_world().get_path_name()
if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    if not cur.startswith(LEVEL):
        les.load_level(LEVEL)
    for a in eas.get_all_level_actors():
        if not isinstance(a, (unreal.WorldSettings, unreal.Brush)):
            eas.destroy_actor(a)
else:
    les.new_level(LEVEL)
def sm(name, loc, yaw=0.0, folder="E", label=None, scale=None, pitch=0.0, roll=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
def place(name, cx, cy, yaw=0.0, z=0.0, folder="E/Props", label=None, pitch=0.0, roll=0.0, scale=None):
    act = sm(name, (cx, cy, 3000), yaw, folder, label, scale, pitch, roll)
    o, e = act.get_actor_bounds(False)
    loc = act.get_actor_location()
    act.set_actor_location(unreal.Vector(loc.x + cx - o.x, loc.y + cy - o.y, loc.z + z - (o.z - e.z)), False, False)
    return act
def light(cls, loc, rot, cd, color, attn, label, cone=None, shadows=True):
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
    a.set_folder_path("E/Lights")
    return a
X0, X1, YW, FZ = 9565.0, 11065.0, 1000.0, 100.0
for i in range(5):
    for j in range(7):
        sm("SM_Floor_01", (X0 + i * 300, -700 + j * 300, FZ), 0.0, "E/Shell/Floor")
for i in range(8):
    for yc in (-800, -400, 0, 400, 800):
        sm("SM_Ceiling_02", (X0 + i * 200, yc, 1242), 0.0, "E/Shell/Ceiling")
for z in (0, 400, 800):
    for i in range(5):
        sm("SM_Wall_Plain_300", (X0 + i * 300, -YW, z), 0.0, "E/Shell/Walls")
        sm("SM_Wall_Plain_300", (X0 + i * 300 + 300, YW, z), 180.0, "E/Shell/Walls")
    for k in range(7):
        sm("SM_Wall_Plain_300", (X1, -YW + k * 300, z), 90.0, "E/Shell/Walls")
flights = [("SM_Stairs_01", 10501.0, FZ), ("SM_Stairs_01", 10302.0, FZ + 200), ("SM_Stairs_01", 10103.0, FZ + 400), ("SM_Stairs_02", 9984.0, FZ + 600)]
for k, (n, ox, z) in enumerate(flights):
    sm(n, (ox, 400, z), 90.0, "E/ControlRoomStairs", "CR_Stairs_%d" % k, (2.0, 1.0, 1.0))
landing = sm("SM_Platform_200x100", (X0, 600, 800), 0.0, "E/ControlRoomStairs", "CR_Landing", (2.1, 2.75, 1.0))
for k, x in enumerate((9700, 9950, 10200, 10450)):
    sm("SM_Pillar_Reinforce_01", (x, 600, FZ), 0.0, "E/ControlRoomStairs", None, (1.0, 1.0, (800 - FZ) / 400.0 if k < 2 else 1.0))
place("SM_Barriere_8", 10760, 500, 90.0, FZ, "E/ControlRoomStairs/Blocked", "CR_Barrier", 0.0, 0.0, (1.3, 1.0, 1.0))
place("SM_Barriere_6", 10760, 395, 0.0, FZ, "E/ControlRoomStairs/Blocked")
place("SM_Barriere_6", 10760, 605, 0.0, FZ, "E/ControlRoomStairs/Blocked")
place("SM_Rubble_04", 10350, 500, 30.0, FZ + 190, "E/ControlRoomStairs/Blocked", None, -45.0)
place("SM_PlywoodBoards_A01_N1", 10600, 500, 90.0, FZ, "E/ControlRoomStairs/Blocked", None, -20.0) if "SM_PlywoodBoards_A01_N1" in idx else None
tr = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(10790, 500, FZ + 120), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
c = tr.get_component_by_class(unreal.TextRenderComponent)
c.set_text("NO ENTRY")
c.set_world_size(26.0)
c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
c.set_text_render_color(unreal.Color(r=255, g=60, b=50, a=255))
tr.set_actor_label("CR_Sign_NoEntry")
tr.set_folder_path("E/ControlRoomStairs/Blocked")
blk = sm("/Engine/BasicShapes/Cube.Cube", (10650, 500, FZ + 250), 0.0, "E/Blockers", "Blocker_CRStairs", (5.0, 2.4, 5.0))
blk.set_actor_hidden_in_game(True)
blk.static_mesh_component.set_collision_profile_name("BlockAll")
blk.static_mesh_component.set_editor_property("cast_shadow", False)
COOL = unreal.Color(r=170, g=185, b=230, a=255)
light(unreal.SpotLight, (10300, 500, 1150), (-90.0, 0.0), 90.0, COOL, 1300.0, "CR_StairsWorkLight", 45.0)
light(unreal.PointLight, (9750, 650, 400), (0.0, 0.0), 12.0, unreal.Color(r=255, g=60, b=40, a=255), 600.0, "E_EmergencyLight")
les.save_current_level()
print("E actors", len(eas.get_all_level_actors()))
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("ControlRoomDoor_Locked", "ControlRoomWallFill"):
        eas.destroy_actor(a)
dw = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "ControlRoomDoorWall"][0]
o, e = dw.get_actor_bounds(False)
print("cr door wall x %.0f..%.0f y %.0f..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y))
fill = sm("SM_Wall_Plain_100", (o.x - e.x, 300, 800), 180.0, "D/ControlRoom", "ControlRoomWallFill")
door = sm("SM_Door_Single_01", (o.x - 70, 312, 801), 0.0, "D/ControlRoom", "ControlRoomDoor_Locked")
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
w = ues.get_editor_world()
s = unreal.EditorLevelUtils.add_level_to_world(w, LEVEL, unreal.LevelStreamingAlwaysLoaded)
print("streamed E into lobby:", s)
les.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
# [AI] 끝
