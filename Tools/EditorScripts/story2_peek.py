import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("Spot_RehearsalRobot", "Spot_ArchiveBadge", "Spot_ShortcutLocked"):
        print("==", a.get_actor_label(), "prompt:", a.get_editor_property("prompt_text"), "once:", a.get_editor_property("once"), "folder:", a.get_folder_path())
        for l in a.get_editor_property("lines"):
            print("   [%s|%s|%s] %s" % (l.speaker, l.style, l.tag, l.text))
        for l in a.get_editor_property("locked_lines"):
            print("   L[%s|%s] %s" % (l.speaker, l.style, l.text))
    if a.get_actor_label() == "MK_BB_LionFightStart":
        print("level of markers:", a.get_level().get_outer().get_name())

