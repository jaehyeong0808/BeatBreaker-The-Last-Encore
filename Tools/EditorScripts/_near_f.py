import unreal
# Lists actors (with bounds) whose bounds overlap a box around (X,Y) in the editor world.
X, Y, R = 12000.0, -2400.0, 900.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if isinstance(a, (unreal.CameraActor, unreal.TargetPoint, unreal.Light)):
        continue
    o, e = a.get_actor_bounds(False)
    if e.x > 1500 or e.y > 1500:
        continue
    if abs(o.x - X) < R + e.x and abs(o.y - Y) < R + e.y and o.z < 600:
        print("%-36s o(%6.0f,%6.0f,%5.0f) e(%4.0f,%4.0f,%4.0f)" % (a.get_actor_label()[:36], o.x, o.y, o.z, e.x, e.y, e.z))
