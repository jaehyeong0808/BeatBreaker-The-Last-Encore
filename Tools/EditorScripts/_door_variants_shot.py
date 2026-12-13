# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Spawns the 4 AbandonedPowerPlant door meshes side by side high above the map, takes a shot, deletes them.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
names = ["SM_Door_01", "SM_Door_02", "SM_Door_03", "SM_Door_Single_01"]
made = []
for i, n in enumerate(names):
    sm = unreal.load_asset("/Game/AbandonedPowerPlant/Assets/Doors/" + n)
    a = eas.spawn_actor_from_object(sm, unreal.Vector(5000, -1000 + i * 520, 5000), unreal.Rotator(0, 0, 90))
    a.set_actor_label("TMP_" + n)
    made.append(a)
ues.set_level_viewport_camera_info(unreal.Vector(3400, 0, 5170), unreal.Rotator(0, 0, 0))
w = ues.get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x600 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/door_variants.png")
print("spawned", len(made))
# [AI] 끝
