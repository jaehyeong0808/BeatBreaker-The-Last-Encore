import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
vt=pc.get_view_target()
print('VT', vt.get_actor_label() if vt else None, vt.get_actor_location() if vt else None)
cm=unreal.GameplayStatics.get_player_camera_manager(w,0)
print('CAM', cm.get_camera_location())
