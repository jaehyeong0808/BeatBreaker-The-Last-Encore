# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("HouseLight_") or a.get_actor_label() == "TEMP_TestLight":
        eas.destroy_actor(a)
def light(cls, loc, rot, cd, color, attn, label, cone=None, shadows=True, folder="C/Lights"):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=rot[0], yaw=rot[1]))
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("light_color", color)
    c.set_editor_property("attenuation_radius", attn)
    c.set_editor_property("cast_shadows", shadows)
    if cone:
        c.set_editor_property("outer_cone_angle", cone)
        c.set_editor_property("inner_cone_angle", cone * 0.4)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a
COOL = unreal.Color(r=150, g=165, b=220, a=255)
for k, (x, y) in enumerate(((6500, -750), (7400, 760), (6900, -800))):
    light(unreal.SpotLight, (x, y, 1150), (-90.0, 0.0), 70.0 if k < 2 else 25.0, COOL, 1700.0, "HouseLight_%d" % k, 40.0)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "StageWorkLight":
        a.get_component_by_class(unreal.LocalLightComponent).set_editor_property("intensity", 350.0)
t = light(unreal.PointLight, (7000, -500, 250), (0.0, 0.0), 300.0, unreal.Color(r=255, g=255, b=255, a=255), 600.0, "TEMP_TestLight", None, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("ok")
# [AI] 끝
