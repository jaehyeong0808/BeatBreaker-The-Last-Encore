# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Every BBInteractSpot in the four story maps (+ ad kiosks / boards in L_A): label, location, prompt, flags, lines, shots.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for m in ("L_A_EntrancePlaza", "L_B_Lobby", "L_CD_Hall", "L_E_Backstage"):
    les.load_level("/Game/BeatBreaker/Maps/" + m)
    print("=====", m)
    for a in eas.get_all_level_actors():
        c = a.get_class().get_name()
        lab = a.get_actor_label()
        if c == "BBInteractSpot":
            l = a.get_actor_location()
            lines = a.get_editor_property("lines")
            shots = [x.get_editor_property("shot").get_actor_label() if x.get_editor_property("shot") else "-" for x in lines]
            print("SPOT %s (%.0f,%.0f,%.0f) prompt '%s' beat %s req %s hideWhen %s lock %s | shots %s" % (
                lab, l.x, l.y, l.z, a.get_editor_property("prompt_text"), a.get_editor_property("beat_mode"),
                [str(f) for f in a.get_editor_property("required_flags")], [str(f) for f in a.get_editor_property("hide_when_flags")],
                a.get_editor_property("lock_player"), shots))
            for x in lines[:4]:
                print("      %s: %s" % (x.get_editor_property("speaker"), x.get_editor_property("text")[:70]))
        elif m == "L_A_EntrancePlaza" and c == "StaticMeshActor":
            smc = a.get_component_by_class(unreal.StaticMeshComponent)
            mesh = smc.static_mesh.get_name() if smc and smc.static_mesh else ""
            low = (mesh + lab).lower()
            if any(k in low for k in ("ad", "board", "billboard", "kiosk", "poster", "plywood", "sign", "panel", "stand")):
                o, e = a.get_actor_bounds(False)
                print("PROP %s mesh %s loc (%.0f,%.0f,%.0f) rot %.0f ext (%.0f,%.0f,%.0f) mats %s" % (
                    lab, mesh, o.x, o.y, o.z, a.get_actor_rotation().yaw, e.x, e.y, e.z, [x.get_name() if x else None for x in smc.get_materials()]))
# [AI] 끝
