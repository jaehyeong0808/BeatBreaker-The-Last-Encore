# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 2026-12-07 (37장): warm spot over Kane's drum throne so he reads from the stage (kit is dark behind the toms).
# Turned on with EveWorkLight (Act_StageCast lights_on) and off at rehearsal_start.
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)}
L = acts.get("KaneDrumLight")
if not L:
    L = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(11390, -470, 676), unreal.Rotator(pitch=-90, yaw=0, roll=0))
    L.set_actor_label("KaneDrumLight")
L.set_actor_location_and_rotation(unreal.Vector(11370, -470, 676), unreal.Rotator(pitch=-84, yaw=0, roll=0), False, False)
L.set_folder_path("Lights")
lc = L.get_component_by_class(unreal.LightComponent)
lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
lc.set_editor_property("intensity", 90.0)
lc.set_editor_property("light_color", unreal.Color(r=255, g=128, b=56, a=255))
lc.set_editor_property("attenuation_radius", 1000.0)
lc.set_editor_property("inner_cone_angle", 16.0)
lc.set_editor_property("outer_cone_angle", 30.0)
lc.set_editor_property("cast_shadows", True)
def add(act, prop):
    v = list(acts[act].get_editor_property(prop))
    if L not in v:
        v.append(L)
    acts[act].set_editor_property(prop, v)
add("Act_StageCast", "lights_on")
add("Act_RehearsalStart", "lights_off")
print("KaneDrumLight", L.get_actor_location(), lc.get_editor_property("intensity"))
# [AI] 끝
