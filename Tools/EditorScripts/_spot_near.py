# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Actors near the inspect spots (L_B + streamed L_E): which object is each spot about?
SPOTS = ("Spot_Memorial", "Spot_SpineGate", "Spot_AuxPower", "Spot_ArchiveBadge", "Spot_ShortcutLocked", "Spot_ArchiveTerminal", "Spot_RehearsalRobot")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
acts = eas.get_all_level_actors()
by = {a.get_actor_label(): a for a in acts}
for s in SPOTS:
    sp = by.get(s)
    if not sp:
        print("missing", s)
        continue
    p = sp.get_actor_location()
    ext = sp.get_editor_property("trigger_extent")
    print("==== %s at (%.0f,%.0f,%.0f) yaw %.0f extent (%.0f,%.0f,%.0f) level %s" % (s, p.x, p.y, p.z, sp.get_actor_rotation().yaw, ext.x, ext.y, ext.z, sp.get_outer().get_outer().get_name()))
    near = []
    for a in acts:
        if a == sp or a.get_class().get_name() in ("BBInteractSpot", "PointLight", "SpotLight", "RectLight", "PostProcessVolume", "BBFlagAction", "BBStoryTrigger"):
            continue
        o, e = a.get_actor_bounds(False)
        if e.length() < 3 or e.length() > 600:
            continue
        d = ((o.x - p.x) ** 2 + (o.y - p.y) ** 2) ** 0.5
        if d < 380 and abs(o.z - p.z) < 300:
            near.append((d, a.get_actor_label(), a.get_class().get_name(), o, e))
    near.sort(key=lambda t: t[0])
    for d, lab, c, o, e in near[:14]:
        print("   %4.0f %-34s %-22s o(%.0f,%.0f,%.0f) e(%.0f,%.0f,%.0f)" % (d, lab, c, o.x, o.y, o.z, e.x, e.y, e.z))
# [AI] 끝
