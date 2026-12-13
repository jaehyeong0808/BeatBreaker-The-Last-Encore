# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: runtime animation state of the player and the stand-ins in PIE
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_character(w, 0)
m = p.get_editor_property("mesh")
print("player loc", p.get_actor_location(), "yaw", round(p.get_actor_rotation().yaw), "mode", m.get_editor_property("animation_mode"),
      "anim inst", m.get_anim_instance().get_class().get_name() if m.get_anim_instance() else None,
      "move mode", p.get_editor_property("character_movement").movement_mode)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor):
    c = a.get_component_by_class(unreal.SkeletalMeshComponent)
    print(a.get_actor_label(), "hidden", a.is_hidden_ed() if False else a.get_editor_property("hidden"), "loc", a.get_actor_location(), "yaw", round(a.get_actor_rotation().yaw),
          "head", c.get_socket_location("Head"))
# [AI] 끝
