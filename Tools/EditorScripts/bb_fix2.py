# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
pp = {str(a.asset_name): str(a.package_name) for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True) if str(a.asset_class_path.asset_name) == "StaticMesh"}
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "BB_StageFrontStairs":
        eas.destroy_actor(a)
st = eas.spawn_actor_from_object(unreal.EditorAssetLibrary.load_asset(pp["SM_Stairs_02"]), unreal.Vector(8026, -200, 30), unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))
st.set_actor_scale3d(unreal.Vector(4.0, 1.0, 0.6))
st.set_actor_label("BB_StageFrontStairs")
st.set_folder_path("BB/Added")
o, e = st.get_actor_bounds(False)
print("stairs x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.NavMeshBoundsVolume):
        eas.destroy_actor(a)
nv = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(7200, -350, 500))
nv.set_actor_scale3d(unreal.Vector(38.0, 20.0, 7.0))
nv.set_actor_label("NavBounds_Test")
les.save_current_level()
print("nav bounds placed", nv.get_actor_bounds(False))
# [AI] 끝
