# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Leon's soles were 3.15 cm above the floor (mesh relative z -89, capsule half height 92.2). -> -92.3 (2026-12-04)
bp = unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
cdo = unreal.get_default_object(bp.generated_class())
mesh = cdo.get_editor_property("mesh")
rl = mesh.get_editor_property("relative_location")
print("before", rl)
# The inherited component template lives on the CDO; set it there and on the SCS override if any.
mesh.set_editor_property("relative_location", unreal.Vector(rl.x, rl.y, -92.3))
subs = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = subs.k2_gather_subobject_data_for_blueprint(bp)
for h in handles:
    d = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
    if isinstance(o, unreal.SkeletalMeshComponent):
        o.set_editor_property("relative_location", unreal.Vector(rl.x, rl.y, -92.3))
        print("set on", o.get_name())
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
print("after", unreal.get_default_object(bp.generated_class()).get_editor_property("mesh").get_editor_property("relative_location"))
# [AI] 끝
