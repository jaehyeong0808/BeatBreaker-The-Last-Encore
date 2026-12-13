# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
k=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.SkeletalMeshActor) if a.get_actor_label()=='Kane_StandIn'][0]
sk=k.skeletal_mesh_component
print('KANE loc',k.get_actor_location(),'hidden',k.is_hidden_ed() if hasattr(k,'is_hidden_ed') else '-', k.get_editor_property('hidden'), 'vis', sk.is_visible())
print('hips',sk.get_socket_location('Hips'),'head',sk.get_socket_location('Head'))
o,e=k.get_actor_bounds(False)
print('bounds',o,e)
cam=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.CameraActor) if a.get_actor_label()=='Cam_EveIntro_Stage'][0]
print('cam',cam.get_actor_location(),cam.get_actor_rotation())
# [AI] 끝
