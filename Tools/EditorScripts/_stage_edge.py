# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# Finale stage: floor height on a polar grid around Fight_Final (arena 600) -> where the stage top ends.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w.get_name().endswith("L_E_Backstage"):
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
ff = acts["Fight_Final"]
c = ff.get_actor_location()
ps = ff.get_editor_property("player_start")
print("Fight_Final", c, "arena", ff.get_editor_property("arena_radius"), "player_start", ps.get_actor_location() if ps else None,
      "eve", acts["Eve_StandIn"].get_actor_location(), "kane", acts["Kane_StandIn"].get_actor_location())


def floor(x, y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, c.z + 400), unreal.Vector(x, y, c.z - 600),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if not h:
        return None, None
    t = h.to_tuple()
    return t[4].z, (t[9].get_actor_label() if t[9] else "?")


# Rays from the centre every 30 deg: distance where the floor drops > 30 cm below the centre's floor.
z0, who0 = floor(c.x, c.y)
print("centre floor", z0, who0)
for ang in range(0, 360, 30):
    a = math.radians(ang)
    edge = None
    for r in range(0, 1201, 25):
        z, who = floor(c.x + r * math.cos(a), c.y + r * math.sin(a))
        if z is None or z < z0 - 30:
            edge = (r, z, who)
            break
    print("dir %3d (%.2f,%.2f): edge at %s" % (ang, math.cos(a), math.sin(a), edge))
# Stage mesh actors near the centre
for lab, a in acts.items():
    l = a.get_actor_location()
    if abs(l.x - c.x) < 1500 and abs(l.y - c.y) < 1500 and isinstance(a, unreal.StaticMeshActor) and ("stage" in lab.lower() or "floor" in lab.lower() or "plat" in lab.lower()):
        o, e = a.get_actor_bounds(False)
        print(" mesh", lab, "centre", o, "extent", e)
# [AI] 끝
