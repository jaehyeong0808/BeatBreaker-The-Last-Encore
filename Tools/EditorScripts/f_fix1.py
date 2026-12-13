# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("F_PowerDeviceLamp", "F_ControlMonitorGlow"):
        eas.destroy_actor(a)
    if a.get_actor_label().startswith("F_RehearsalLight_"):
        a.get_component_by_class(unreal.LocalLightComponent).set_editor_property("intensity", 90.0)
def light(loc, cd, color, attn, label):
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*loc))
    c = a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("light_color", color)
    c.set_editor_property("attenuation_radius", attn)
    a.set_actor_label(label)
    a.set_folder_path("F/Lights")
light((9900, -3100, 420), 35.0, unreal.Color(r=255, g=170, b=90, a=255), 600.0, "F_PowerDeviceLamp")
light((10600, -2800, 260), 18.0, unreal.Color(r=140, g=190, b=255, a=255), 380.0, "F_ControlMonitorGlow")
les.save_current_level()
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
# [AI] 끝
