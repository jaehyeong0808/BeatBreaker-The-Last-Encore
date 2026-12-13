# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
for p in ["/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"]:
    bp = unreal.load_asset(p)
    cls = bp.generated_class()
    cdo = unreal.get_default_object(cls)
    print("==", p, "parent:", cls.get_super_class() if hasattr(cls, "get_super_class") else None, type(cdo).__name__)
    if isinstance(cdo, unreal.Character):
        m = cdo.get_editor_property("mesh")
        print("  mesh:", m.get_editor_property("skeletal_mesh_asset"), "anim:", m.get_editor_property("anim_class"))
        print("  rel loc/rot:", m.get_editor_property("relative_location"), m.get_editor_property("relative_rotation"), m.get_editor_property("relative_scale3d"))
        cap = cdo.get_editor_property("capsule_component")
        print("  capsule:", cap.get_editor_property("capsule_half_height"), cap.get_editor_property("capsule_radius"))
    else:
        print("  default pawn:", cdo.get_editor_property("default_pawn_class"))
print([n for n in dir(unreal) if "Retarget" in n or n.startswith("IKRig")])
# [AI] 끝
