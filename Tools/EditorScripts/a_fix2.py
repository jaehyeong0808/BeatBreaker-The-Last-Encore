# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
idx = {str(a.asset_name): str(a.package_name) + "." + str(a.asset_name) for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"}
def sm(name, loc, yaw, folder):
    act = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(idx[name]), unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    act.set_folder_path(folder)
sm("SM_Wall_Plain_Outward_200", (3400, -2050, 0), 0.0, "A/Surround/Left")
sm("SM_Wall_Plain_Outward_300", (3300, -2050, 400), 0.0, "A/Surround/Left")
sm("SM_Wall_Plain_Outward_200", (3600, 2050, 0), 180.0, "A/Surround/Right")
sm("SM_Wall_Plain_Outward_300", (3600, 2050, 400), 180.0, "A/Surround/Right")
sm("SM_Wall_Plain_Outward_100", (-500, 2050, 0), -90.0, "A/Surround/Back")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("ok")
# [AI] 끝
