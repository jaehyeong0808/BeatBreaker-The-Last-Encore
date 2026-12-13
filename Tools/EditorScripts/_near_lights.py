# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
c0 = unreal.Vector(9500, 860, 200)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for lc in a.get_components_by_class(unreal.LightComponent):
        l = lc.get_world_location()
        d = (l - c0).length()
        if d < 1500:
            col = lc.get_editor_property("light_color")
            r = lc.get_editor_property("attenuation_radius") if hasattr(lc, "attenuation_radius") or True else 0
            print("%-38s %-22s d=%5.0f I=%7.2f units=%s col=(%d,%d,%d) rad=%s vis=%s" % (a.get_actor_label(), type(lc).__name__, d, lc.get_editor_property("intensity"),
                  lc.get_editor_property("intensity_units") if hasattr(lc, "get_editor_property") else "", col.r, col.g, col.b, r, lc.is_visible()))
# [AI] 끝
