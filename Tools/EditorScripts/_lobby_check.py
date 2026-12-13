# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Lobby movement check: which GameMode / pawn the lobby uses, and the pawn's camera + movement settings.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/BeatBreaker/Maps/L_B_Lobby')
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ws = w.get_world_settings()
gm = ws.get_editor_property("default_game_mode")
print("map", w.get_name(), "gamemode override", gm)
if gm:
    cdo = unreal.get_default_object(gm)
    print("pawn", cdo.get_editor_property("default_pawn_class"), "pc", cdo.get_editor_property("player_controller_class"))
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    c = a.get_class().get_name()
    if "Character" in c or "PlayerStart" in c or "Camera" in c or "Pawn" in c:
        print(" actor", a.get_actor_label(), c, a.get_actor_location())
# [AI] 끝
