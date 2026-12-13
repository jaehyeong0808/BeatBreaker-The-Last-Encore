import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
moved = 0
conts = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and "ShippingContainer" in a.static_mesh_component.static_mesh.get_name()]
for i, a in enumerate(sorted(conts, key=lambda c: c.get_actor_location().x)):
    a.set_actor_location_and_rotation(unreal.Vector(300 + i * 700, 1800, 0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0 + (4.0 if i == 1 else 0.0)), False, False)
    moved += 1
mesh = conts[0].static_mesh_component.static_mesh
top = eas.spawn_actor_from_object(mesh, unreal.Vector(1000, 1800, 290), unreal.Rotator(roll=0.0, pitch=0.0, yaw=86.0))
top.set_folder_path("A/Props/Boundary")
les.save_current_level()
print("moved", moved)
