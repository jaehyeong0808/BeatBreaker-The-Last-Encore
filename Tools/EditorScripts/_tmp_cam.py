# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cams = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)}
for lab, f, l in (("Cam_Inspect_AuxPower", (11560, -1830, 360), (11910, -2250, 170)), ("Cam_Inspect_SpineGate", (12250, -2150, 330), (11880, -2300, 180))):
    c = cams[lab]; f = unreal.Vector(*f)
    c.set_actor_location(f, False, False)
    c.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(f, unreal.Vector(*l)), False)
    c.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", 80.0)
print("moved (PIE only)")
# [AI] 끝
