# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Act_HallReveal looks at TP_HallRevealLook (left of / below the control-room window), so that the window sits
# upper-right of Rion instead of behind his back. Run with L_B_Lobby open (editor, not PIE).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.set_current_level_by_name("L_CD_Hall")
tp = None
act = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "TP_HallRevealLook":
        tp = a
    if a.get_actor_label() == "Act_HallReveal":
        act = a
if not tp:
    tp = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    tp.set_actor_label("TP_HallRevealLook")
    tp.set_folder_path("Story/ControlWindow")
tp.set_actor_location(unreal.Vector(__LOOK__), False, False)
act.set_editor_property("look_target", tp)
act.set_editor_property("look_time", 1.8)
print("look", tp.get_actor_location())
les.set_current_level_by_name("L_B_Lobby")
print("saved", les.save_all_dirty_levels())
# [AI] 끝
