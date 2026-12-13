# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: collision of L_E meshes that may block the player (signs over the shortcut / control-room stairs, drum kit).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
KEYS = ("sign", "stair", "drum", "instrument", "fitting", "equip", "shortcut", "label", "plate", "cymbal", "kit")
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    lvl = a.get_outer().get_outer().get_name()
    if lvl != "L_E_Backstage":
        continue
    m = a.static_mesh_component.static_mesh
    if not m:
        continue
    lab = a.get_actor_label()
    txt = (lab + " " + m.get_name()).lower()
    if not any(k in txt for k in KEYS):
        continue
    smc = a.static_mesh_component
    o, e = a.get_actor_bounds(False)
    bs = m.get_editor_property("body_setup")
    flag = bs.get_editor_property("collision_trace_flag") if bs else None
    try:
        nprim = unreal.EditorStaticMeshLibrary.get_simple_collision_count(m)
    except Exception:
        nprim = -1
    print("%-40s %-40s prof=%-18s %s simple=%d size %5.0fx%5.0fx%4.0f at (%6.0f,%6.0f,%5.0f)" % (
        lab[:40], m.get_name()[:40], smc.get_collision_profile_name(), flag, nprim, 2 * e.x, 2 * e.y, 2 * e.z, o.x, o.y, o.z))
# [AI] 끝
