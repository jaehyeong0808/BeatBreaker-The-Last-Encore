import unreal, math
# 2026-12-06: entrance poster (Spot_PosterECHO, L_A). F -> the camera blends (zooms) from Leon's view to a close shot
# that shows the whole poster, the subtitles play over it, then the view returns to Leon. Leon is hidden while the
# shot is on (FBBLine::bHidePlayer), because the camera has to stand behind him to fit the whole poster.
# Re-runnable. Values: FOV, TOP / BOTTOM (where the poster's top and bottom edges sit on screen, 0 = top edge of the
# screen, 1 = bottom; the subtitle box covers the bottom ~18 %), BLEND seconds.
FOV, TOP, BOTTOM, BLEND = 55.0, 0.05, 0.79, 1.1
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
poster = acts["Poster_ECHO"]
spot = acts["Spot_PosterECHO"]
o, e = poster.get_actor_bounds(False)
# The poster hangs on a wall facing -X (the spot stands on that side). Fit its height into the 16:9 frame.
frame_h = 2.0 * e.z / (BOTTOM - TOP)                  # visible height at the poster's distance
half_v = math.atan(math.tan(math.radians(FOV * 0.5)) * 9.0 / 16.0)
dist = frame_h * 0.5 / math.tan(half_v)
shift = ((TOP + BOTTOM) * 0.5 - 0.5) * frame_h        # < 0: the poster sits above the screen centre, so the camera looks lower
side = -1.0 if spot.get_actor_location().x < o.x else 1.0
cam_pos = unreal.Vector(o.x + side * dist, o.y, o.z + shift)
look = unreal.Vector(o.x, o.y, o.z + shift)
cam = acts.get("Cam_PosterECHO")
if not cam:
    cam = eas.spawn_actor_from_class(unreal.CameraActor, cam_pos, unreal.Rotator(0, 0, 0))
    cam.set_actor_label("Cam_PosterECHO")
cam.set_actor_location(cam_pos, False, False)
cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(cam_pos, look), False)
cc = cam.get_component_by_class(unreal.CameraComponent)
cc.set_editor_property("field_of_view", FOV)
cc.set_editor_property("constrain_aspect_ratio", False)
spot.modify()
lines = list(spot.get_editor_property("lines"))
for i in range(len(lines)):
    l = lines[i]
    l.set_editor_property("shot", cam)
    l.set_editor_property("shot_blend", BLEND if i == 0 else 0.0)
    l.set_editor_property("hide_player", True)
    if i == 0:
        l.set_editor_property("duration", 5.0)   # the blend eats the first second
    lines[i] = l
spot.set_editor_property("lines", lines)
spot.set_editor_property("lock_player", True)
print("poster centre", o, "half extent", e, "-> camera", cam_pos, "dist %.0f" % dist)
for l in spot.get_editor_property("lines"):
    print("  line", l.get_editor_property("speaker"), l.get_editor_property("text"), "shot", l.get_editor_property("shot").get_actor_label(), "blend", l.get_editor_property("shot_blend"), "hide", l.get_editor_property("hide_player"), "dur", l.get_editor_property("duration"))
print("saved", les.save_current_level())
