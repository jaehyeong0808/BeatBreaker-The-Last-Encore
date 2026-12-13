import unreal
# Put the editor viewport camera at __LOC__ looking with (pitch, yaw) = __ROT__.
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
loc = unreal.Vector(*__LOC__)
p, y = __ROT__
rot = unreal.Rotator(pitch=p, yaw=y, roll=0.0)
ues.set_level_viewport_camera_info(loc, rot)
print("cam", loc, rot)
