# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
print("GeometryScript", hasattr(unreal, "GeometryScript_AssetUtils"), hasattr(unreal, "GeometryScriptLibrary_StaticMeshFunctions"), hasattr(unreal, "GeometryScriptLibrary_MeshSelectionFunctions"))
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
md = sm.get_static_mesh_description(0)
print("md", type(md).__name__, "tris", md.get_triangle_count() if md else None, "verts", md.get_vertex_count() if md else None)
refs = unreal.EditorAssetLibrary.find_package_referencers_for_asset(sm.get_path_name().split(".")[0], False)
print("referencers", refs)
# [AI] 끝
