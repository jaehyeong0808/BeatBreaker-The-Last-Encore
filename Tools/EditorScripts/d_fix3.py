# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {str(a.asset_name): str(a.package_name) for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"}
def mesh(n):
    return unreal.EditorAssetLibrary.load_asset(idx[n])
XSB = 9545.0
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("StageBackDoorWall", "StageBackThreshold", "StageBackDoorFill"):
        eas.destroy_actor(a)
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) != "D/Stage/BackWall":
        continue
    l = a.get_actor_location()
    if abs(l.x - XSB) < 1 and abs(l.z) < 1 and abs(l.y - 200) < 1:
        a.static_mesh_component.set_static_mesh(mesh("SM_Wall_Plain_200"))
        a.set_actor_label("StageBackDoorFill")
def sm(n, loc, yaw, label, scale=None):
    act = eas.spawn_actor_from_object(mesh(n), unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    act.set_folder_path("D/Stage/BackWall")
    act.set_actor_label(label)
    if scale:
        act.set_actor_scale3d(unreal.Vector(*scale))
    return act
door = sm("SM_Wall_Door_Large_01", (XSB, 450, 100), 90.0, "StageBackDoorWall")
o, e = door.get_actor_bounds(False)
print("door wall bounds x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
th = sm("SM_Platform_200x100", (XSB - 30, 800, 101), 0.0, "StageBackThreshold", (0.6, 4.0, 1.0))
les.save_current_level()
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for z in range(110, 460, 30):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(XSB - 100, 600, z), unreal.Vector(XSB + 150, 600, z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    print("z=%d" % z, "blocked" if hit else "open")
for y in range(380, 840, 40):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(XSB - 100, y, 200), unreal.Vector(XSB + 150, y, 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    print("y=%d" % y, "blocked" if hit else "open")
# [AI] 끝
