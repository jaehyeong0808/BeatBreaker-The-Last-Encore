# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {}
for root in ["/Game/AbandonedPowerPlant", "/Game/Factory_Pack_V1", "/Game/Deko_MatrixDemo", "/Game/Sci_Fi_Light", "/Game/StageProps", "/Game/StadiumOnly", "/Game/NeonStrips"]:
    for a in reg.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) == "StaticMesh":
            idx[str(a.asset_name)] = str(a.package_name) + "." + str(a.asset_name)
for n in ("SM_Stairs_01", "SM_Stairs_02", "SM_Stairs_03", "SM_01", "SM_03", "SM_04", "SM_55"):
    m = unreal.EditorAssetLibrary.load_asset(idx[n])
    bs = m.get_editor_property("body_setup")
    if bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        m.set_editor_property("body_setup", bs)
        unreal.EditorAssetLibrary.save_asset(idx[n])
les.load_level("/Game/StageProps/Overview/AssetsOverview")
SRC = (2646.0, 0.0, 0.0)
rig = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        l = a.get_actor_location()
        if abs(l.x - SRC[0]) < 700 and abs(l.y) < 700:
            rig.append((a.static_mesh_component.static_mesh.get_name(), (l.x, l.y, l.z), a.get_actor_rotation(), a.get_actor_scale3d()))
print("rig pieces", len(rig))
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
def sm(name, loc, yaw=0.0, folder="D", label=None, scale=None, pitch=0.0, roll=0.0):
    mesh = unreal.EditorAssetLibrary.load_asset(idx[name] if not name.startswith("/") else name)
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    act.set_folder_path(folder)
    if label:
        act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
def place(name, cx, cy, yaw=0.0, z=0.0, folder="D/Props", label=None, pitch=0.0, roll=0.0, scale=None):
    act = sm(name, (cx, cy, 3000), yaw, folder, label, scale, pitch, roll)
    o, e = act.get_actor_bounds(False)
    loc = act.get_actor_location()
    act.set_actor_location(unreal.Vector(loc.x + cx - o.x, loc.y + cy - o.y, loc.z + z - (o.z - e.z)), False, False)
    return act
def light(cls, loc, rot, cd, color, attn, label, cone=None, shadows=True, folder="D/Lights"):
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
kill_folders = ("D/Stage/Front", "D/Stage/Top", "D/Set", "D/Props", "D/StageLights")
for a in eas.get_all_level_actors():
    f = str(a.get_folder_path())
    if any(f.startswith(k) for k in kill_folders) or a.get_actor_label() in ("StageStairs",) or a.get_actor_label().startswith("StageLight_"):
        eas.destroy_actor(a)
XSB = 9545.0
DECK_C = (8955.0, 0.0, 0.0)
for name, l, r, s in rig:
    dx, dy = l[0] - SRC[0], l[1] - SRC[1]
    nx, ny = DECK_C[0] - dy, DECK_C[1] + dx
    a = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(idx[name]), unreal.Vector(nx, ny, l[2]), unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + 90.0))
    a.set_actor_scale3d(s)
    a.set_folder_path("D/Set/Rig" if name != "SM_01" else "D/Set")
    if name == "SM_01":
        a.set_actor_label("StageDeck")
        o, e = a.get_actor_bounds(False)
        print("deck bounds x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
st = sm("SM_Stairs_02", (8365, 100, 0), -90.0, "D/Set", "StageStairs", (2.0, 1.6, 1.0))
o, e = st.get_actor_bounds(False)
print("stairs x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
for i in range(13):
    sm("SM_Floor_01", (8145 + (i % 1) * 0, -1000 + i * 150, 0), 0.0, "D/Set/Apron", None, (0.74, 0.5, 1.0)) if False else None
place("SM_55", 9250, 620, 0.0, 100.0, "D/Props/KainDrum", "DrumRiser_Kain")
tr = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(9250, 620, 200), unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
c = tr.get_component_by_class(unreal.TextRenderComponent)
c.set_text("DRUM KIT (placeholder)")
c.set_world_size(16.0)
c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
tr.set_actor_hidden_in_game(True)
tr.set_folder_path("D/Props/KainDrum")
place("SM_Table_1", 9250, -620, 90.0, 100.0, "D/Props/EveStation", "EveDesk")
o, e = eas.get_all_level_actors()[-1].get_actor_bounds(False) if False else (None, None)
desk_top = 100.0
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "EveDesk":
        o, e = a.get_actor_bounds(False)
        desk_top = o.z + e.z
place("SM_ComputerKeyboard_A01_N1", 9230, -620, 90.0, desk_top, "D/Props/EveStation", None, 0.0, 0.0, (1.6, 1.6, 1.6))
place("SM_ComputerMonitor_A01_N1", 9300, -560, 180.0, desk_top, "D/Props/EveStation")
place("SM_ComputerSpeakers_A01_N1", 9300, -760, 180.0, desk_top, "D/Props/EveStation")
place("SM_ComputerSpeakers_B01_N1", 9300, -480, 180.0, desk_top, "D/Props/EveStation")
place("SM_Sci_Fi_Battery_Unit", 8820, 0, 180.0, 100.0, "D/Props/Center", "RehearsalStartDevice")
scr = sm("SM_StadiumScreen", (XSB - 12, 0, 525), 180.0, "D/Set", "StageScreen", (1.0, 12.0, 5.0))
COLORS = {"Blue": unreal.Color(r=60, g=110, b=255, a=255), "Red": unreal.Color(r=255, g=40, b=40, a=255), "Purple": unreal.Color(r=170, g=80, b=255, a=255)}
spots = [("Blue", 8700, -450), ("Blue", 9200, -450), ("Purple", 8700, 0), ("Purple", 9200, 0), ("Red", 8700, 450), ("Red", 9200, 450)]
for k, (col, x, y) in enumerate(spots):
    light(unreal.SpotLight, (x, y, 960), (-75.0, 180.0), 70.0, COLORS[col], 1600.0, "StageLight_%s_%d" % (col, k), 30.0, True, "D/StageLights")
back = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == "D/Stage/BackWall"]
for a in back:
    l = a.get_actor_location()
    if abs(l.x - XSB) < 1 and abs(l.y - 500) < 1 and abs(l.z) < 1:
        a.static_mesh_component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(idx["SM_Wall_Door_300_01"]))
        a.set_actor_label("StageBackDoorWall")
        print("stage back wall door made")
cr = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == "D/ControlRoom"]
for a in cr:
    l = a.get_actor_location()
    if abs(l.y - 300) < 1 and abs(l.x - (XSB + 320)) < 1 and abs(a.get_actor_rotation().yaw) > 90:
        a.static_mesh_component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(idx["SM_Wall_Door_200"]))
        a.set_actor_label("ControlRoomDoorWall")
        print("control room door wall made")
sm("SM_Door_Single_01", (XSB + 70, 307, 800), 0.0, "D/ControlRoom", "ControlRoomDoor_Locked")
les.save_current_level()
print("actors", len(eas.get_all_level_actors()))
# [AI] 끝
