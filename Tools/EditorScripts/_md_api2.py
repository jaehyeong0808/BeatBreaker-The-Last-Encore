# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
print([n for n in dir(unreal) if "MeshDescription" in n and "Param" in n])
print(unreal.StaticMesh.build_from_static_mesh_descriptions.__doc__)
sm = unreal.load_asset("/Game/BB_Layout/BB_Backstage_Layout/StaticMeshes/BB_02___Fittings_and_signage_001")
print("lods", sm.get_num_lods(), "static materials", len(sm.static_materials))
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
print([m for m in dir(sme) if "lod" in m.lower() or "build" in m.lower()][:40])
# [AI] 끝
