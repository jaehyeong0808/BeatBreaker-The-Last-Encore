# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Live-tune the running opening cutscene in PIE. __STEP__ = "index|field=value|field=value" (vectors as x,y,z)
STEP = "__STEP__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
oc = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBOpeningCutscene)[0]
parts = STEP.split("|")
idx = int(parts[0])
shots = oc.get_editor_property("shots")
s = shots[idx]
for kv in parts[1:]:
    k, v = kv.split("=")
    if "," in v:
        x, y, z = [float(a) for a in v.split(",")]
        s.set_editor_property(k, unreal.Vector(x, y, z))
    elif v in ("True", "False"):
        s.set_editor_property(k, v == "True")
    elif k == "look_bone":
        s.set_editor_property(k, v)
    else:
        s.set_editor_property(k, float(v))
shots[idx] = s
oc.set_editor_property("shots", shots)
print("shot", idx, "->", STEP, "| state", oc.get_state_name(), "t=%.1f" % oc.get_time())
# [AI] 끝
