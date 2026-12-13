# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Find piano-like actors in the open map and report transform, bounds, mesh.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("map", w.get_path_name())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    lab = a.get_actor_label()
    meshes = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if m:
            meshes.append(m.get_path_name())
    txt = (lab + " " + " ".join(meshes)).lower()
    if "piano" in txt or "keyboard" in txt or "grand" in txt:
        o, e = a.get_actor_bounds(False)
        print("==", lab, a.get_class().get_name())
        print("   loc", a.get_actor_location(), "rot", a.get_actor_rotation(), "scale", a.get_actor_scale3d())
        print("   bounds origin", o, "extent", e)
        print("   meshes", meshes[:6], len(meshes))
        par = a.get_attach_parent_actor()
        print("   parent", par.get_actor_label() if par else None)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
    for p in ["opponent", "partner", "player_start", "opponent_start"]:
        try:
            v = a.get_editor_property(p)
            print(a.get_actor_label(), p, v.get_actor_label() if v else None, v.get_actor_location() if v else None)
        except Exception as ex:
            pass
# [AI] 끝
