# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 2026-12-12: the backstage passage door (Gate_SpineAux) looks like a sliding door but sank into the floor.
# -> two leaves that part in the middle and slide into the wall (C++ ABBStoryGate.bSlide / bSlidePair). Re-runnable.
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
g = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Gate_SpineAux"][0]
g.set_editor_property("slide", True)
g.set_editor_property("slide_pair", True)
g.set_editor_property("move_time", 1.1)
# set_editor_property does not rerun OnConstruction: nudge the actor so the leaves are rebuilt
at = g.get_actor_location()
g.set_actor_location(at + unreal.Vector(0, 0, 1), False, False)
g.set_actor_location(at, False, False)
les.save_current_level()
print("Gate_SpineAux slide:", g.get_editor_property("slide"), g.get_editor_property("slide_pair"), g.get_editor_property("extent"))
# [AI] 끝
