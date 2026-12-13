# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
bs = sme.get_lod_build_settings(sm, 0)
print("build_scale3d", bs.get_editor_property("build_scale3d"))
md = sm.get_static_mesh_description(0)
mn = [1e9]*3; mx = [-1e9]*3
for i in range(0, md.get_vertex_count(), 50):
    p = md.get_vertex_position(unreal.VertexID(i))
    for k, v in enumerate((p.x, p.y, p.z)):
        mn[k] = min(mn[k], v); mx[k] = max(mx[k], v)
print("vertex range", mn, mx)
print("render bounds", sm.get_bounding_box())
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
fit = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "BB_02___Fittings_and_signage_001"][0]
print("actor xf", fit.get_actor_location(), fit.get_actor_rotation(), fit.get_actor_scale3d())
print("pg count", md.get_polygon_group_count(), "materials on mesh", len(sm.static_materials))
# [AI] 끝
