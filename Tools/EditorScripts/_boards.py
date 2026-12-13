# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    l = a.get_actor_label()
    if l.startswith("SM_PlywoodBoards") or l.startswith("Scaffold"):
        o, e = a.get_actor_bounds(False)
        print(l, "x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (o.x-e.x, o.x+e.x, o.y-e.y, o.y+e.y, o.z-e.z, o.z+e.z), a.get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_name())
# [AI] 끝
