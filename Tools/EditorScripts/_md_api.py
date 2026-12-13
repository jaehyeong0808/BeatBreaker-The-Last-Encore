# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
print([m for m in dir(sm) if "description" in m.lower() or "commit" in m.lower() or "build" in m.lower()])
md = sm.get_static_mesh_description(0)
print([m for m in dir(md) if any(k in m.lower() for k in ("delete", "triangle_vert", "vertex_position", "get_triangle", "compact", "polygon_triangles"))])
# [AI] 끝
