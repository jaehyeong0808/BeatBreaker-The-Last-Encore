# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Ad kiosk (SM_StandingSignAd_A01) in L_A: material slots, their textures, mesh sockets / section bounds.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
k = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "SM_StandingSignAd_A01_N1"][0]
smc = k.get_component_by_class(unreal.StaticMeshComponent)
mesh = smc.static_mesh
print("mesh", mesh.get_path_name(), "loc", k.get_actor_location(), "rot", k.get_actor_rotation(), "scale", k.get_actor_scale3d())
print("mesh bounds", mesh.get_bounding_box())
for i, m in enumerate(smc.get_materials()):
    print("slot", i, smc.get_material_slot_names()[i] if i < len(smc.get_material_slot_names()) else "?", m.get_path_name())
    try:
        for p in unreal.MaterialEditingLibrary.get_texture_parameter_names(m):
            t = unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(m, p)
            print("    tex", p, t.get_name() if t else None, (t.blueprint_get_size_x(), t.blueprint_get_size_y()) if t else None)
    except Exception as e:
        print("    ", e)
sm_lib = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
print("lod0 sections", sm_lib.get_number_materials(mesh) if hasattr(sm_lib, "get_number_materials") else "?")
# [AI] 끝
