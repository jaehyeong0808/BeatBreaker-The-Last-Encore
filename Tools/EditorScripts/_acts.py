# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in sorted(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBFlagAction), key=lambda x: x.get_actor_label()):
    lab = a.get_actor_label()
    if any(k in lab for k in ("StageCast", "ReunionFree", "Reunion", "Rehearsal", "LiveLink", "Final")):
        print(lab, "<-", a.get_editor_property("trigger_flag"))
# [AI] 끝
