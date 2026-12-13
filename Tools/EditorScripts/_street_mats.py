# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
st = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Street"][0]
smc = st.get_component_by_class(unreal.StaticMeshComponent)
names = smc.get_material_slot_names()
for i, m in enumerate(smc.get_materials()):
    print(i, names[i] if i < len(names) else "?", m.get_path_name() if m else None)
mesh = smc.static_mesh
print("collision complex as simple?", mesh.get_editor_property("body_setup").get_editor_property("collision_trace_flag"))
# [AI] 끝
