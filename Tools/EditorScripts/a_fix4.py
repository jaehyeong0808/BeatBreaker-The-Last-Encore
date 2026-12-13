# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
plain = None
for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True):
    if str(a.asset_name) == "SM_Wall_Plain_Outward_300":
        plain = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
sw = mv = 0
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    m = a.static_mesh_component.static_mesh
    if m and m.get_name().startswith("SM_Wall_Structure"):
        a.static_mesh_component.set_static_mesh(plain)
        sw += 1
    if str(a.get_folder_path()).startswith("A/Surround/Backing"):
        l = a.get_actor_location()
        if abs(l.y + 2300) < 1:
            l.y = -2110.0
        elif abs(l.y - 2300) < 1:
            l.y = 2110.0
        elif abs(l.x + 750) < 1:
            l.x = -560.0
        elif abs(l.x - 3875) < 1:
            l.x = 3685.0
        a.set_actor_location(l, False, False)
        mv += 1
les.save_current_level()
print("structure walls replaced", sw, "backing moved", mv)
# [AI] 끝
