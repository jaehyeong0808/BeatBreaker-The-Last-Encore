# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
out = []
for lab in ("Spot_ArchiveTerminal", "Act_KaneDefeated", "Spot_RestoredRecord", "Act_RecordReplay", "Act_Reunion1", "Act_Reunion2", "Act_Reunion3",
            "Act_LiveLink", "Trig_Radio1", "Trig_Radio2", "Spot_RehearsalRobot", "Act_KaneAppear"):
    a = acts[lab]
    out.append("== " + lab)
    for i, l in enumerate(a.get_editor_property("lines")):
        out.append("  %2d %-10s %-12s %s" % (i, l.get_editor_property("speaker"), str(l.get_editor_property("style")).split(".")[-1].split(":")[0],
                                          l.get_editor_property("text").replace("\n", " / ")[:110]))
open(unreal.Paths.project_saved_dir() + "lines_dump.txt", "w", encoding="utf-8").write("\n".join(out))
print("LINES ok")
# [AI] 끝
