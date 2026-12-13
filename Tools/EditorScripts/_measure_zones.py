# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: size of each level (all static meshes) and of the Blender zone meshes in L_E, to compare with BeatBreaker_흐름.txt.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
by_level = {}
zones = []
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    lvl = a.get_outer().get_outer().get_name() if a.get_outer() else "?"
    o, e = a.get_actor_bounds(False)
    if e.x > 20000 or e.y > 20000:
        continue
    mn = o - e
    mx = o + e
    b = by_level.setdefault(lvl, [mn, mx, 0])
    b[0] = unreal.Vector(min(b[0].x, mn.x), min(b[0].y, mn.y), min(b[0].z, mn.z))
    b[1] = unreal.Vector(max(b[1].x, mx.x), max(b[1].y, mx.y), max(b[1].z, mx.z))
    b[2] += 1
    m = a.static_mesh_component.static_mesh
    if m and "/BB_Layout/" in m.get_path_name():
        zones.append((a.get_actor_label(), m.get_name(), o, e))
for lvl, (mn, mx, n) in by_level.items():
    print("LEVEL %-22s n=%4d  X %7.0f..%7.0f (%5.0f)  Y %7.0f..%7.0f (%5.0f)  Z %6.0f..%6.0f" % (lvl, n, mn.x, mx.x, mx.x - mn.x, mn.y, mx.y, mx.y - mn.y, mn.z, mx.z))
for lab, mesh, o, e in sorted(zones, key=lambda z: z[0]):
    print("ZONE %-34s %-40s size %5.0f x %5.0f x %4.0f  centre (%6.0f,%6.0f,%5.0f)" % (lab, mesh, 2 * e.x, 2 * e.y, 2 * e.z, o.x, o.y, o.z))
# [AI] 끝
