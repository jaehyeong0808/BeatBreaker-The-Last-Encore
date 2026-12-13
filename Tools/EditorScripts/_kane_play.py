# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, time
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
k = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "Kane_StandIn"][0]
m = k.get_component_by_class(unreal.SkeletalMeshComponent)
inst = m.get_anim_instance()
print("anim mode", m.get_editor_property("animation_mode"), "single", m.get_editor_property("animation_data").get_editor_property("anim_to_play"))
print("pos", m.get_position() if hasattr(m, "get_position") else "?", "playing", m.is_playing() if hasattr(m, "is_playing") else "?")
for b in ("RightHand", "LeftHand", "mixamorig:RightHand"):
    try:
        print(b, m.get_socket_location(b))
    except Exception as e:
        pass
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label().startswith("KaneStick"):
        print(a.get_actor_label(), "hidden", a.get_editor_property("hidden"), a.get_actor_location())
# [AI] 끝
