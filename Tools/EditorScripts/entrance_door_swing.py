import unreal
# L_A entrance (2026-12-05 v2): the two leaves of Door_ToLobby swing open on hinges at their outer edges
# (pushed by Leon, away from him) instead of sliding apart on a rail. Removes Entrance_DoorRail.
# Run after the entrance_door_split script (it made the two leaves). Re-run safe.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

door = acts["Door_ToLobby"]
door.set_editor_property("slide", False)
door.set_editor_property("swing_angle", 95.0)
door.set_editor_property("open_time", 0.9)
rail = acts.get("Entrance_DoorRail")
if rail is not None:
    eas.destroy_actor(rail)
les.save_current_level()
print("ENTRANCE DOOR swing:", door.get_editor_property("door_mesh"), door.get_editor_property("door_mesh2"),
      "rail removed" if rail is not None else "no rail")
