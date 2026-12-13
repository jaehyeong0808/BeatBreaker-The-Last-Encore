# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Dumps the practice-area story actors of L_E (class, location, flags, lines) -> Saved\rehearsal_dump.txt
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
out = []
KEYS = ("Spot_AuxPower", "Spot_RehearsalRobot", "PracticeRobot_Placeholder", "Spot_RestoredRecord", "F_ControlDevice", "F_PowerDevice", "F_ControlMonitor")
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab not in KEYS and not lab.startswith("F_Rehearsal") and "Rehearsal" not in lab and "Aux" not in lab:
        continue
    out.append("== %s  [%s]  %s  yaw %.0f  folder %s" % (lab, a.get_class().get_name(), a.get_actor_location(), a.get_actor_rotation().yaw, a.get_folder_path()))
    for p in ("required_flags", "blocked_flags", "flags_on_done", "set_flags", "objective", "prompt", "hud_prompt", "done_flag", "flag", "hide_until_required",
              "music", "music_bpm", "next_objective", "objective_cue", "start_flag", "trigger_flags", "required_flag"):
        try:
            v = a.get_editor_property(p)
            out.append("   %s = %s" % (p, v))
        except Exception:
            pass
    try:
        for i, l in enumerate(a.get_editor_property("lines")):
            out.append("   L%2d %-8s %-8s %s" % (i, l.get_editor_property("speaker"), str(l.get_editor_property("style")).split(".")[-1].split(":")[0],
                                               l.get_editor_property("text").replace("\n", " / ")[:120]))
    except Exception:
        pass
open(unreal.Paths.project_saved_dir() + "rehearsal_dump.txt", "w", encoding="utf-8").write("\n".join(out))
print("DUMP ok", len(out))
# [AI] 끝
