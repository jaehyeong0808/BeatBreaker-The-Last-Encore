# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/StageProps/Overview/AssetsOverview")
out = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        l = a.get_actor_location()
        out.append((a.static_mesh_component.static_mesh.get_name(), int(l.x), int(l.y), int(l.z)))
print(len(out))
for o in sorted(out):
    print(o)
# [AI] 끝
