import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.BBInteractSpot):
        L = a.get_editor_property("lines")
        if not L: continue
        loc = a.get_actor_location()
        print("==", a.get_actor_label(), a.get_outer().get_outer().get_name(), "(%.0f,%.0f,%.0f)" % (loc.x, loc.y, loc.z), "prompt", a.get_editor_property("prompt_text"), "lock", a.get_editor_property("lock_player"))
        for i, l in enumerate(L):
            sh = l.get_editor_property("shot")
            print("  ", i, l.get_editor_property("speaker"), "|", str(l.get_editor_property("text"))[:60], "| shot", sh.get_actor_label() if sh else None, "pv", l.get_editor_property("player_view"))