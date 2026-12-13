import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
p = pc.get_controlled_pawn()
p.set_actor_location_and_rotation(unreal.Vector(1500, 2000, 110), unreal.Rotator(0, 0, 180), False, True)
pc.set_control_rotation(unreal.Rotator(0, -10, 180))
print('tp', p.get_actor_location())