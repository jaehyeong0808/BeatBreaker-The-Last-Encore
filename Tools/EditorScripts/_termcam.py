# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Cam_Inspect"):
        print(a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation().pitch)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if w:
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor):
        if a.get_actor_label() == "Cam_Inspect_ArchiveTerminal": print("PIE", a.get_actor_location())
# [AI] 끝
