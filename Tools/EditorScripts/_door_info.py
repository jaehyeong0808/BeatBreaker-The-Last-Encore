# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Prints BBLevelDoor / BBAutoDoor actors in the loaded editor world with their key settings.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
AutoDoor = unreal.load_class(None, "/Script/Asset_Test.BBAutoDoor")
LevelDoor = unreal.load_class(None, "/Script/Asset_Test.BBLevelDoor")
for a in eas.get_all_level_actors():
    c = a.get_class()
    if c != AutoDoor and c != LevelDoor:
        continue
    out = [a.get_actor_label(), c.get_name(), str(a.get_actor_location()), "yaw %.0f" % a.get_actor_rotation().yaw, a.get_level().get_outer().get_name()]
    for p in ("door_mesh", "push_anim", "push_contact", "approach_distance", "trigger_extent", "push_open", "left_door", "right_door", "open_speed", "hinge_side", "swing_angle"):
        try:
            v = a.get_editor_property(p)
            if hasattr(v, "get_actor_label"):
                v = "%s@%s" % (v.get_actor_label(), v.get_actor_location())
            elif hasattr(v, "get_name"):
                v = v.get_name()
            out.append("%s=%s" % (p, v))
        except Exception:
            pass
    print(" | ".join(out))
    for comp in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = comp.static_mesh
        o, e = comp.get_local_bounds() if hasattr(comp, "get_local_bounds") else (None, None)
        print("   comp", comp.get_name(), sm.get_name() if sm else None, comp.get_world_location(), comp.get_world_rotation().yaw, e)
# [AI] 끝
