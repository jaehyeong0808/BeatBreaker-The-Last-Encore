# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or "L_B_Lobby" not in w.get_name():
    les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("world", w.get_name())
acts = eas.get_all_level_actors()
def lvl(a):
    return a.get_outer().get_outer().get_name()
def p(v):
    return "(%.0f, %.0f, %.0f)" % (v.x, v.y, v.z)
for a in acts:
    cls = a.get_class().get_name()
    lab = a.get_actor_label()
    if cls.startswith("BB") or lab.startswith("MK_"):
        extra = ""
        if cls == "BBInteractSpot":
            extra = " req=%s set=%s hideWhen=%s obj=%s" % (list(a.get_editor_property("required_flags")), list(a.get_editor_property("flags_to_set")), list(a.get_editor_property("hide_when_flags")), a.get_editor_property("objective"))
        elif cls == "BBStoryGate":
            extra = " open=%s close=%s ext=%s" % (a.get_editor_property("open_flag"), a.get_editor_property("close_flag"), a.get_editor_property("extent"))
        elif cls == "BBStoryTrigger":
            extra = " req=%s set=%s" % (list(a.get_editor_property("required_flags")), list(a.get_editor_property("flags_to_set")))
        print("%s | %s | %s | %s yaw %.0f%s" % (lvl(a), cls, lab, p(a.get_actor_location()), a.get_actor_rotation().yaw, extra))
print("---- lights in L_E")
for a in acts:
    if lvl(a) != "L_E_Backstage":
        continue
    lc = a.get_component_by_class(unreal.LightComponent)
    if lc:
        c = lc.get_editor_property("light_color")
        print("%s | %s | %s | I=%.1f mob=%s col=(%d,%d,%d)" % (a.get_class().get_name(), a.get_actor_label(), p(a.get_actor_location()), lc.get_editor_property("intensity"), lc.get_editor_property("mobility"), c.r, c.g, c.b))
# [AI] 끝
