# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
STEP = "__STEP__"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
AutoDoor = unreal.load_class(None, "/Script/Asset_Test.BBAutoDoor")
LevelDoor = unreal.load_class(None, "/Script/Asset_Test.BBLevelDoor")
if STEP == "loadB":
    les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
    print("loaded", ues.get_editor_world().get_path_name())
elif STEP == "loadA":
    les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
    print("loaded", ues.get_editor_world().get_path_name())
elif STEP == "play":
    les.editor_request_begin_play()
    print("play requested")
elif STEP == "stop":
    les.editor_request_end_play()
    print("stop requested")
else:
    w = ues.get_game_world()
    print("game world:", w.get_path_name() if w else None)
    if w:
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        print("pawn:", pawn.get_name() if pawn else None, pawn.get_actor_location() if pawn else None)
        if STEP == "doorB" and pawn:
            pawn.set_actor_location(unreal.Vector(5420, 0, 100), False, True)
            print("teleported into hall door trigger")
        if STEP == "checkB":
            doors = unreal.GameplayStatics.get_all_actors_of_class(w, AutoDoor)
            print("auto doors:", len(doors))
            for d in doors:
                for c in d.get_components_by_class(unreal.SceneComponent):
                    print("  comp", c.get_name(), c.get_editor_property("relative_rotation"))
            seats = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
            print("static mesh actors in PIE (lobby + streamed hall):", len(seats))
        if STEP == "doorA" and pawn:
            pawn.set_actor_location(unreal.Vector(3450, 0, 100), False, True)
            for d in unreal.GameplayStatics.get_all_actors_of_class(w, LevelDoor):
                d.start_transition()
                print("transition started on", d.get_name())
# [AI] 끝
