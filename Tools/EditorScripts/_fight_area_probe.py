# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Where things are around the Kane / Eve fights (editor world).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
def p(lab):
    a = acts.get(lab)
    if not a:
        print("missing", lab); return
    l = a.get_actor_location(); r = a.get_actor_rotation()
    print("%-34s (%.0f, %.0f, %.0f) yaw %.0f  %s" % (lab, l.x, l.y, l.z, r.yaw, a.get_class().get_name()))
for lab in ("Act_KanePush", "Act_KaneAppear", "Act_RehearsalStart", "Act_Reunion2", "Act_Reunion3", "Act_ReunionFree", "Act_ReunionFreeKane", "Act_StageCast", "Act_Final", "Act_LiveLink"):
    a = acts.get(lab)
    if not a: continue
    for n in ("move_target", "player_target", "look_target"):
        t = a.get_editor_property(n)
        if t:
            l = t.get_actor_location()
            print("%s.%s -> %s (%.0f, %.0f, %.0f) yaw %.0f" % (lab, n, t.get_actor_label(), l.x, l.y, l.z, t.get_actor_rotation().yaw))
    for n in ("lights_on", "lights_off", "show_actors", "hide_actors"):
        v = a.get_editor_property(n)
        if v:
            print("   %s %s = %s" % (lab, n, [x.get_actor_label() for x in v if x]))
for lab in sorted(acts):
    l = acts[lab].get_actor_location()
    if 12300 < l.x < 13700 and -2300 < l.y < -900 and ("Light" in acts[lab].get_class().get_name() or "BBL" in lab or "Camera" in acts[lab].get_class().get_name()):
        p(lab)
print("---- stage")
for lab in sorted(acts):
    l = acts[lab].get_actor_location()
    if 10300 < l.x < 11800 and -900 < l.y < 900 and ("Camera" in acts[lab].get_class().get_name() or "StandIn" in lab or "Target" in lab or "Spot" in lab and "Light" not in acts[lab].get_class().get_name()):
        p(lab)
# [AI] 끝
