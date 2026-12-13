# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 12-04: zone lighting choices (Kane D / Training C / Stair B). Multiplies current editor intensity once.
import unreal
MULT = {
    "BBL_02Kane_redrig_spill": 0.35, "BBL_02Kane_reartasklight": 2.5,
    "BBL_01Training_bluerig_spill": 0.25, "BBL_01Training_keyfill": 1.5,
    "BBL_Lower_fluorescent": 0.3, "BBL_Stair_emergency": 0.3, "BBL_Upper_": 0.3, "BBL_Shortcut_lastlanding": 0.3,
}
COLOR = {"BBL_01Training_keyfill": (235, 235, 245)}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sorted(eas.get_all_level_actors(), key=lambda a: a.get_actor_label()):
    lab = a.get_actor_label()
    for pre, m in MULT.items():
        if lab.startswith(pre):
            c = a.get_component_by_class(unreal.LightComponent)
            a.modify(); c.modify()
            old = c.get_editor_property("intensity")
            c.set_editor_property("intensity", round(old * m, 2))
            msg = "%-38s %.2f -> %.2f" % (lab, old, c.get_editor_property("intensity"))
            if pre in COLOR:
                r, g, b = COLOR[pre]
                c.set_editor_property("light_color", unreal.Color(r=r, g=g, b=b, a=255)); msg += " color %s" % (COLOR[pre],)
            print(msg)
print("saved:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels())
# [AI] 끝
