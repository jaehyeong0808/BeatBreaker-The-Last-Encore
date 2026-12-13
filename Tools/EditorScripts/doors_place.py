# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
M = "/Game/BeatBreaker/Maps/"
reg = unreal.AssetRegistryHelpers.get_asset_registry()
leaf = None
for a in reg.get_assets_by_path("/Game/AbandonedPowerPlant", recursive=True):
    if str(a.asset_name) == "SM_Door_Single_01":
        leaf = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
AutoDoor = unreal.load_class(None, "/Script/Asset_Test.BBAutoDoor")
LevelDoor = unreal.load_class(None, "/Script/Asset_Test.BBLevelDoor")
print("classes:", AutoDoor, LevelDoor)
def clear(labels):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() in labels:
            eas.destroy_actor(a)
les.load_level(M + "L_CD_Hall")
clear(("HallDoor_Door",))
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PlayerStart):
        eas.destroy_actor(a)
les.save_current_level()
les.load_level(M + "L_A_EntrancePlaza")
clear(("Door_ToLobby",))
d = eas.spawn_actor_from_class(LevelDoor, unreal.Vector(3450, 0, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
d.set_actor_label("Door_ToLobby")
d.set_folder_path("A/Gameplay")
d.set_editor_property("target_level", unreal.EditorAssetLibrary.load_asset(M + "L_B_Lobby"))
d.set_editor_property("prompt_offset", unreal.Vector(-60, 0, 230))
print("A door target:", d.get_editor_property("target_level"))
les.save_current_level()
les.load_level(M + "L_B_Lobby")
clear(("HallDoor_Door", "HallDoor_Auto", "CounterLight"))
ad = eas.spawn_actor_from_class(AutoDoor, unreal.Vector(5635, 0, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
ad.set_actor_label("HallDoor_Auto")
ad.set_folder_path("B/Gameplay")
ad.set_editor_property("leaf_mesh", leaf)
ad.set_editor_property("leaf_mesh_width", 140.0)
ad.set_editor_property("opening_width", 380.0)
lt = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(4350, -330, 260))
c = lt.get_component_by_class(unreal.PointLightComponent)
c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
c.set_editor_property("intensity", 14.0)
c.set_editor_property("light_color", unreal.Color(r=255, g=185, b=120, a=255))
c.set_editor_property("attenuation_radius", 450.0)
lt.set_actor_label("CounterLight")
lt.set_folder_path("B/Lights")
world = ues.get_editor_world()
streaming = unreal.EditorLevelUtils.add_level_to_world(world, M + "L_CD_Hall", unreal.LevelStreamingAlwaysLoaded)
print("streamed:", streaming)
les.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("done")
# [AI] 끝
