# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Kane fight -> ForceWin, then report the fight state and the player's movement/anim settings (A/D arc hunt).
CMD = "__CMD__"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cls = unreal.load_class(None, "/Script/Asset_Test.BBBeatFight")
fights = {f.get_actor_label(): f for f in unreal.GameplayStatics.get_all_actors_of_class(w, cls)}
print("fights", {k: v.get_state_name() for k, v in fights.items()})
f = fights.get("Fight_Kane")
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
if CMD == "start":
    f.start_fight()
    f.skip_intro()
elif CMD == "win":
    f.force_win()
elif CMD == "info":
    mv = pawn.get_editor_property("character_movement")
    mesh = pawn.get_editor_property("mesh")
    ai = mesh.get_anim_instance()
    print("orient", mv.get_editor_property("orient_rotation_to_movement"), "desired", mv.get_editor_property("use_controller_desired_rotation"),
          "rate", mv.get_editor_property("rotation_rate"), "accel", mv.get_editor_property("max_acceleration"),
          "mode", mesh.get_editor_property("animation_mode"), "anim", ai.get_class().get_name() if ai else None,
          "rm", ai.get_editor_property("root_motion_mode") if ai else None, "pos", pawn.get_actor_location())
# [AI] 끝
