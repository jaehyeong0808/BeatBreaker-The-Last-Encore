# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for v in ("r.MegaLights.EnableForProject", "r.MegaLights", "r.RayTracing", "r.RayTracing.Shadows", "r.Nanite.AllowMaskedMaterials", "r.Shadow.Virtual.Enable", "r.Lumen.HardwareRayTracing"):
    try:
        print(v, unreal.SystemLibrary.get_console_variable_int_value(v))
    except Exception as e:
        print(v, "?", e)
# [AI] 끝
