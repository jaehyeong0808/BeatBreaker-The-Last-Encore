# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# L_A: list interact spots and poster-like actors (location, bounds, lines).
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    c = a.get_class().get_name()
    if c == "BBInteractSpot":
        print("SPOT", lab, a.get_actor_location(), a.get_actor_rotation(), "prompt", a.get_editor_property("prompt_text"))
        for p in ("required_flags", "flags_to_set", "objective", "lock_player", "once", "trigger_extent"):
            print("   ", p, a.get_editor_property(p))
        for l in a.get_editor_property("lines"):
            print("    line:", l.get_editor_property("speaker"), "|", l.get_editor_property("text"), "|", l.get_editor_property("duration"))
    elif "oster" in lab or "ECHO" in lab:
        o, e = a.get_actor_bounds(False)
        mats = []
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc:
            mats = [m.get_name() if m else None for m in smc.get_materials()]
            print("POSTER", lab, c, "loc", a.get_actor_location(), "rot", a.get_actor_rotation(), "scale", a.get_actor_scale3d(), "bounds o", o, "e", e, smc.static_mesh.get_name() if smc.static_mesh else None, mats)
        else:
            print("POSTER", lab, c, "loc", a.get_actor_location(), "bounds o", o, "e", e)
print("line struct fields:", [p for p in dir(unreal.BBLine) if not p.startswith("_")][:40])
# [AI] 끝
