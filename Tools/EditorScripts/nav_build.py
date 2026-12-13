# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "RebuildNavigation")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print([a.get_name() for a in eas.get_all_level_actors() if "Nav" in a.get_class().get_name() or "Recast" in a.get_class().get_name()])
# [AI] 끝
