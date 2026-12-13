# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()
print("pawn", p.get_actor_location())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBInteractSpot):
    if "Rehearsal" in a.get_name() or a.get_actor_location().x > 11800 and a.get_actor_location().y < -1800:
        print("spot", a.get_name(), a.get_actor_location(), "overlap", a.is_overlapping_actor(p))
# [AI] 끝
