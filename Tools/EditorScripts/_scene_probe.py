# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab in ("LiveLink_ScreenCover", "LiveLink_Glow", "StageScreen_Cover", "Spot_ArchiveTerminal", "TP_EveWork", "TP_EveFace", "TP_KaneNear", "Trig_StageCenter"):
    a = acts.get(lab)
    if not a:
        print("missing", lab); continue
    o, e = a.get_actor_bounds(False)
    r = a.get_actor_rotation(); s = a.get_actor_scale3d()
    sm = a.get_component_by_class(unreal.StaticMeshComponent)
    print("SC %-24s loc %s rot (%.0f,%.0f,%.0f) scale (%.2f,%.2f,%.2f) bounds o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f) mesh %s" % (
        lab, a.get_actor_location(), r.pitch, r.yaw, r.roll, s.x, s.y, s.z, o.x, o.y, o.z, e.x, e.y, e.z,
        sm.get_editor_property("static_mesh").get_name() if sm and sm.get_editor_property("static_mesh") else None))
a = acts["Act_KaneToArchive"]
t = a.get_editor_property("move_target")
print("SC KaneArchive", t.get_actor_label(), t.get_actor_location(), t.get_actor_rotation().yaw)
for lab in ("Act_LiveLink", "Act_KaneDefeated", "Act_RecordReplay"):
    a = acts[lab]
    print("SC", lab, "player_target", a.get_editor_property("player_target").get_actor_label() if a.get_editor_property("player_target") else None)
# anything big around z -3000 under the stage?
hits = [l for l, a in acts.items() if a.get_actor_location().z < -1500]
print("SC deep actors", hits[:10])
# stage props near centre
for l, a in sorted(acts.items()):
    p = a.get_actor_location()
    if 10500 < p.x < 11800 and -900 < p.y < 900 and isinstance(a, unreal.StaticMeshActor) and 90 < p.z < 400:
        o, e = a.get_actor_bounds(False)
        if max(e.x, e.y) > 40:
            print("SP %-36s (%.0f,%.0f,%.0f) ext (%.0f,%.0f,%.0f)" % (l, o.x, o.y, o.z, e.x, e.y, e.z))
# [AI] 끝
