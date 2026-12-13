# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Dump story actors (flag actions, triggers, interact spots, markers) of the open map whose label matches KEYS.
KEYS = __KEYS__
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def nm(v):
    if v is None:
        return None
    if isinstance(v, unreal.Actor):
        return v.get_actor_label()
    if isinstance(v, unreal.Object):
        return v.get_name()
    if isinstance(v, (list, unreal.Array)):
        return [nm(x) for x in v]
    return v


def lines(v):
    return [("%s: %s" % (l.get_editor_property("speaker"), l.get_editor_property("text")))[:70] for l in v]


SPEC = {
    "BBFlagAction": ["trigger_flag", "delay", "show_actors", "hide_actors", "move_actor", "move_target", "anim_actor", "actor_anim",
                     "player_target", "look_target", "flags_to_set", "objective", "clear_objective", "lock_player"],
    "BBStoryTrigger": ["trigger_extent", "required_flags", "skip_if_flags", "flags_to_set", "objective", "lock_player"],
    "BBInteractSpot": ["prompt_text", "trigger_extent", "required_flags", "hide_when_flags", "flags_to_set", "objective", "b_once", "b_hide_until_required"],
    "BBObjectiveMarker": ["show_flag", "hide_flag", "label", "follow_actor", "hide_within"],
}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    cls = a.get_class().get_name()
    lab = a.get_actor_label()
    if cls not in SPEC or not any(k in lab for k in KEYS):
        continue
    L = a.get_actor_location()
    out = []
    for p in SPEC[cls]:
        try:
            out.append("%s=%s" % (p, nm(a.get_editor_property(p))))
        except Exception as e:
            out.append("%s=?" % p)
    try:
        ls = lines(a.get_editor_property("lines"))
    except Exception:
        ls = []
    print("== %s [%s] (%.0f,%.0f,%.0f)" % (lab, cls, L.x, L.y, L.z))
    print("   " + " | ".join(out))
    for l in ls[:6]:
        print("     > " + l)
# [AI] 끝
