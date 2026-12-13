# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
fit = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "BB_02___Fittings_and_signage_001"][0]
xf = fit.get_actor_transform()
md = sm.get_static_mesh_description(0)
inv = unreal.MathLibrary.invert_transform(xf)
c = unreal.MathLibrary.transform_location(inv, unreal.Vector(11895, -2318, 245))
print("robot centre local", c)
cnt = 0; sample = None
for i in range(md.get_vertex_count()):
    p = md.get_vertex_position(unreal.VertexID(i))
    if abs(p.x - c.x) < 120 and abs(p.y - c.y) < 120 and abs(p.z - c.z) < 120:
        cnt += 1; sample = sample or (i, p, unreal.MathLibrary.transform_location(xf, p))
print("verts near robot (local)", cnt, sample)
t = md.get_triangle_vertices(unreal.TriangleID(0))
print("tri0 verts", [v.id_value for v in t])
# [AI] 끝
