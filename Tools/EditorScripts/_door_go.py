# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: put Leon where a player would press F at the entrance door (edge of the trigger, off-centre) and start the transition.
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn.set_actor_location_and_rotation(unreal.Vector(4330, 170, 100), unreal.Rotator(0, 0, 20), False, True)
pc.set_control_rotation(unreal.Rotator(0, -8, 10))
LevelDoor = unreal.load_class(None, "/Script/Asset_Test.BBLevelDoor")
for d in unreal.GameplayStatics.get_all_actors_of_class(w, LevelDoor):
    d.start_transition()
    print("door go", d.get_name())
# [AI] 끝
