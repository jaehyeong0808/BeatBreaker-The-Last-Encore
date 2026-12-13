# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
STEP = "__STEP__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
LevelDoor = unreal.load_class(None, "/Script/Asset_Test.BBLevelDoor")
if STEP == "promptA":
    pawn.set_actor_location(unreal.Vector(3400, 0, 100), False, True)
elif STEP == "promptA_check":
    for d in unreal.GameplayStatics.get_all_actors_of_class(w, LevelDoor):
        for c in d.get_components_by_class(unreal.TextRenderComponent):
            print("prompt hidden in game:", c.get_editor_property("hidden_in_game"), "text:", c.get_editor_property("text"))
elif STEP == "climb":
    cm = pawn.get_component_by_class(unreal.CharacterMovementComponent)
    cm.set_editor_property("ground_friction", 0.0)
    cm.set_editor_property("braking_deceleration_walking", 0.0)
    pawn.set_actor_location(unreal.Vector(7950, 0, 100), False, True)
    cm.set_editor_property("velocity", unreal.Vector(280, 0, 0))
    print("pushed toward stage stairs from", pawn.get_actor_location())
elif STEP.startswith("push:"):
    x, y, z, vx, vy = [float(v) for v in STEP[5:].split(",")]
    cm = pawn.get_component_by_class(unreal.CharacterMovementComponent)
    cm.set_editor_property("ground_friction", 0.0)
    cm.set_editor_property("braking_deceleration_walking", 0.0)
    pawn.set_actor_location(unreal.Vector(x, y, z), False, True)
    cm.set_editor_property("velocity", unreal.Vector(vx, vy, 0))
    print("pushed from", pawn.get_actor_location())
elif STEP == "where":
    l = pawn.get_actor_location()
    cm = pawn.get_component_by_class(unreal.CharacterMovementComponent)
    print("now at (%.0f, %.0f, %.0f) mode %s" % (l.x, l.y, l.z, cm.get_editor_property("movement_mode")))
elif STEP == "climb_check":
    l = pawn.get_actor_location()
    cm = pawn.get_component_by_class(unreal.CharacterMovementComponent)
    print("after push: (%.0f, %.0f, %.0f) velocity %s" % (l.x, l.y, l.z, cm.get_editor_property("velocity")))
    print("ON STAGE" if l.z > 170 and l.x > 8365 else "NOT ON STAGE")
# [AI] 끝
