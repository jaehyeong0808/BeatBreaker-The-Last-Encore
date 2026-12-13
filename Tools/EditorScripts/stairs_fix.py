# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_CD_Hall")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "StageStairs":
        a.set_actor_location_and_rotation(unreal.Vector(8175, -100, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0), False, False)
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
origins = {"CR_Stairs_0": (10700.0, 100.0), "CR_Stairs_1": (10501.0, 300.0), "CR_Stairs_2": (10302.0, 500.0), "CR_Stairs_3": (10103.0, 700.0)}
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l in origins:
        x, z = origins[l]
        a.set_actor_location_and_rotation(unreal.Vector(x, 600, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False, False)
    if l == "SM_Rubble_04" or (a.get_folder_path() and str(a.get_folder_path()) == "E/ControlRoomStairs/Blocked" and isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh.get_name() == "SM_Rubble_04"):
        a.set_actor_location(unreal.Vector(10380, 500, 470), False, False)
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
print("ok")
# [AI] 끝
