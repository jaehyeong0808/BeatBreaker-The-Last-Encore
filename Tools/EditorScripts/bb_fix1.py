# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
pp = {str(a.asset_name): str(a.package_name) for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"}
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
cut = seats = 0
for a in eas.get_all_level_actors():
    f = str(a.get_folder_path())
    l = a.get_actor_location()
    if f.startswith("C/Shell/SideWalls") and l.y < 0 and abs(a.get_actor_rotation().yaw) < 1 and l.x >= 8625 - 1:
        eas.destroy_actor(a)
        cut += 1
    elif f.startswith("C/Shell/BackJoin") and l.y < -1200 and abs(l.x - 9030) < 2:
        eas.destroy_actor(a)
        cut += 1
    elif f.startswith("C/Seats") and l.x > 7100:
        eas.destroy_actor(a)
        seats += 1
for z in (0, 400, 800):
    act = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(pp["SM_Wall_Plain_100"]), unreal.Vector(8625, -1400, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    act.set_actor_scale3d(unreal.Vector(1.5, 1.0, 1.0))
    act.set_folder_path("C/Shell/SideWalls")
les.save_current_level()
print("hall walls cut", cut, "front seats removed", seats)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("BB/Lights"):
        c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_editor_property("intensity", c.get_editor_property("intensity") * 0.45)
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
