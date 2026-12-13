# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cams = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)}
c = cams["Cam_Poster_KainHiatus"]
FOV = 80.0
hv = math.atan(math.tan(math.radians(FOV / 2)) * 9 / 16)
frame_h = 2 * 97.5 / 0.74
d = frame_h * 0.5 / math.tan(hv)
shift = (0.42 - 0.5) * frame_h
pos = unreal.Vector(4667 - d, 1365, 221 + shift)
c.set_actor_location(pos, False, False)
c.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, unreal.Vector(4667, 1365, 221 + shift)), False)
c.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", FOV)
print("dist", d, pos)
# [AI] 끝
