# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: labels of the fight opponents and every skeletal mesh actor (who is on the stage in the finale).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("Fight_Eve", "Fight_Kane"):
        for p in ("opponent", "opponent_start", "player_start"):
            o = a.get_editor_property(p)
            print(a.get_actor_label(), p, o.get_actor_label() if o else None, o.get_actor_location() if o else None)
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SkeletalMeshActor):
        c = a.skeletal_mesh_component
        print("SKM", a.get_actor_label(), a.get_name(), c.get_editor_property("skeletal_mesh_asset").get_name() if c.get_editor_property("skeletal_mesh_asset") else None,
              a.get_actor_location(), "hiddenInGame", a.get_editor_property("hidden"))
# who hides / shows FB_Eve: flag actions that reference it
for a in eas.get_all_level_actors():
    if a.get_class().get_name() == "BBFlagAction":
        refs = []
        for p in ("move_actor", "anim_actor", "show_actors", "hide_actors"):
            try:
                v = a.get_editor_property(p)
            except Exception:
                continue
            if isinstance(v, unreal.Array):
                refs += ["%s:%s" % (p, x.get_actor_label()) for x in v if x]
            elif v:
                refs.append("%s:%s" % (p, v.get_actor_label()))
        if any(("FB_" in r) or ("Kane" in r) for r in refs):
            print("ACT", a.get_actor_label(), a.get_editor_property("trigger_flag"), refs)
# [AI] 끝
