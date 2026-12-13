# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
plain = None
for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True):
    if str(a.asset_name) == "SM_Wall_Plain_300":
        plain = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
swapped = 0
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if m and m.get_name().startswith("SM_Wall_Structure"):
            a.static_mesh_component.set_static_mesh(plain)
            swapped += 1
    if a.get_actor_label() == "ExitSign_Hall":
        eas.destroy_actor(a)
        continue
    if a.get_actor_label().startswith("EmergencyLight_"):
        a.get_component_by_class(unreal.PointLightComponent).set_editor_property("intensity", 9.0)
    if a.get_actor_label() == "HallDoorGlow":
        a.get_component_by_class(unreal.PointLightComponent).set_editor_property("intensity", 18.0)
    if a.get_actor_label() == "Sign_HALL":
        a.get_component_by_class(unreal.TextRenderComponent).set_world_size(80.0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("swapped", swapped)
# [AI] 끝
