# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# (2026-12-13) Developer key F9 (UBBStorySubsystem::DevJumpToRadio) puts the player on the TargetPoint tagged
# BBDevJumpRadio: MK_BB_ShortcutAfterLogs, in the archive in front of the side door (Gate_Shortcut), facing it.
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
done = False
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "MK_BB_ShortcutAfterLogs":
        tags = list(a.tags)
        if "BBDevJumpRadio" not in [str(t) for t in tags]:
            tags.append("BBDevJumpRadio")
            a.tags = tags
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=0.0), False)   # toward the gate (+X)
        p = a.get_actor_location()
        print("tagged", a.get_actor_label(), "(%.0f,%.0f,%.0f)" % (p.x, p.y, p.z), [str(t) for t in a.tags])
        done = True
if not done:
    raise RuntimeError("MK_BB_ShortcutAfterLogs not found (open L_E_Backstage)")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
# [AI] 끝
