# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: look through a placed camera (optionally with the flashback set shown) and take Saved\Shots\cam_<label>.png
CAMS, SHOW_FB = "Reu_KaneClose".split(","), False
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "BBFlashback"):
    a.set_actor_hidden_in_game(not SHOW_FB)
for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "BBHideInFlashback"):
    a.set_actor_hidden_in_game(SHOW_FB)
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
if pawn:
    pawn.set_actor_hidden_in_game(SHOW_FB)
cams = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)}
c = cams[CAMS[0]]
pc.set_view_target_with_blend(c, 0.0)
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/cam_%s.png" % CAMS[0])
print("CAMSHOT", CAMS[0])
# [AI] 끝
