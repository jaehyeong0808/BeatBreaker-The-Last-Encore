# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Before the QER PIE test: keep the editor at full speed when it is not the front window, open L_E_Backstage.
s = unreal.find_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
print("throttle before:", s.get_editor_property("bThrottleCPUWhenNotForeground"))
s.set_editor_property("bThrottleCPUWhenNotForeground", False)
try:
    s.save_config()
except Exception as e:
    print("save_config:", e)
print("throttle now:", s.get_editor_property("bThrottleCPUWhenNotForeground"))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
maps = [str(a.package_name) for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "World")) if "Backstage" in str(a.package_name)]
print("maps:", maps)
les.load_level(maps[0])
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("loaded", w.get_path_name())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
    print(" fight", a.get_actor_label(), a.get_actor_location())
# [AI] 끝
