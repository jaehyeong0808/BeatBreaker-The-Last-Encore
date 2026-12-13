# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Put the editor viewport camera at __LOC__ looking with (pitch, yaw) = __ROT__.
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
loc = unreal.Vector(*__LOC__)
p, y = __ROT__
rot = unreal.Rotator(pitch=p, yaw=y, roll=0.0)
ues.set_level_viewport_camera_info(loc, rot)
print("cam", loc, rot)
# [AI] 끝
