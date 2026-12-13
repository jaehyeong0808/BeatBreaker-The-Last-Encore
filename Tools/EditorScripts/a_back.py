# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {str(a.asset_name): str(a.package_name) + "." + str(a.asset_name) for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"}
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()).startswith("A/Surround/Backing"):
        eas.destroy_actor(a)
mesh = unreal.EditorAssetLibrary.load_asset(idx["SM_Wall_Plain_300"])
def put(loc, yaw):
    act = eas.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    act.set_folder_path("A/Surround/Backing")
    act.static_mesh_component.set_collision_profile_name("NoCollision")
n = 0
for z in (0, 400):
    for i in range(14):
        put((-500 + i * 300, -2300, z), 0.0)
        put((-500 + i * 300 + 300, 2300, z), 180.0)
        put((-750, -2050 + i * 300 + 300, z), -90.0)
        n += 3
    for i in range(3):
        put((3875, -2075 + i * 300, z), 90.0)
        put((3875, 1175 + i * 300, z), 90.0)
        n += 2
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("backing", n)
# [AI] 끝
