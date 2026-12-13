# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# 2026-12-06 (30장): the zoom-in of the poster spots (29장) on the other inspect spots of L_B / L_E.
# Each spot gets a close-up camera (in the spot's own level, the target kept above the subtitle box) and its
# lines get Shot + bHidePlayer (first one blends 1.1 s). Story scenes that already cut to flashback cameras keep them.
# Targets measured with line traces (_traces*.py). Re-runnable. Map backup: Saved\Backup_20261206_inspect_closeups.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
TOP, BOTTOM, BLEND = 0.05, 0.79, 1.1


def level_name(a):
    return a.get_outer().get_outer().get_name()


acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def close_cam(label, level, centre, half_h, look_dir, fov=55.0, elev=0.0):
    half_v = math.atan(math.tan(math.radians(fov * 0.5)) * 9.0 / 16.0)
    frame_h = 2.0 * half_h / (BOTTOM - TOP)
    dist = frame_h * 0.5 / math.tan(half_v)
    shift = ((TOP + BOTTOM) * 0.5 - 0.5) * frame_h
    look = unreal.Vector(centre[0], centre[1], centre[2] + shift)
    pos = unreal.Vector(centre[0] - look_dir[0] * dist, centre[1] - look_dir[1] * dist, centre[2] + shift + elev)   # elev: look down over things in front
    rot = unreal.MathLibrary.find_look_at_rotation(pos, look)
    cam = acts.get(label)
    if cam and level_name(cam) != level:
        eas.destroy_actor(cam)
        cam = None
    if not cam:
        les.set_current_level_by_name(level)
        cam = eas.spawn_actor_from_class(unreal.CameraActor, pos, rot)
        cam.set_actor_label(label)
        acts[label] = cam
    cam.modify()                   # (31장) moving existing actors does not dirty the level by itself
    cam.set_actor_location(pos, False, False)
    cam.set_actor_rotation(rot, False)
    cam.set_folder_path("Inspect/Closeups")
    cc = cam.get_component_by_class(unreal.CameraComponent)
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return cam


def apply(spot_label, cam, which=None):
    s = acts[spot_label]
    s.modify()
    lines = list(s.get_editor_property("lines"))
    idx = range(len(lines)) if which is None else which
    prev_cam = None
    for i in idx:
        l = lines[i]
        l.set_editor_property("shot", cam)
        l.set_editor_property("hide_player", True)
        l.set_editor_property("player_view", False)
        first = (i == 0) or (i - 1 not in idx)
        l.set_editor_property("shot_blend", BLEND if first else 0.0)
        if first and l.get_editor_property("duration") < 4.0:
            l.set_editor_property("duration", 4.0)
        lines[i] = l
    s.set_editor_property("lines", lines)
    s.set_editor_property("lock_player", True)
    return s


# (spot, camera label, target centre, half height, camera->target direction, fov, line indices or None = all)
JOBS = [
    ("Spot_Memorial", "Cam_Inspect_Memorial", (6790, 778, 170), 82, (0, 1), 55.0, None),            # notes wall + flowers
    ("Spot_SpineGate", "Cam_Inspect_SpineGate", (12343, -1368, 330), 140, (1, 0), 55.0, None),      # locked gate, BACKSTAGE
    ("Spot_AuxPower", "Cam_Inspect_AuxPower", (12100, -2520, 268), 72, (0, -1), 55.0, None),        # AUX / READY cabinet
    ("Spot_ArchiveBadge", "Cam_Inspect_ArchiveBadge", (13014, -910, 330), 55, (1, 0), 55.0, None),  # badge reader
    ("Spot_ShortcutLocked", "Cam_Inspect_Shortcut", (13029, 481, 400), 110, (-1, 0), 65.0, None),   # door (room wall at x 13503)
    ("Spot_ArchiveTerminal", "Cam_Inspect_ArchiveTerminal", (12128, 364, 445), 74, (-1, 0), 55.0, [0, 1, 2, 3, 9], 90.0),   # raised over the chair
]
for job in JOBS:
    spot_label, cam_label, c, hh, d, fov, which = job[:7]
    elev = job[7] if len(job) > 7 else 0.0
    s = acts[spot_label]
    lvl = level_name(s)
    cam = close_cam(cam_label, lvl, c, hh, d, fov, elev)
    apply(spot_label, cam, which)
    p = cam.get_actor_location()
    print("%-22s %-14s cam (%.0f,%.0f,%.0f) fov %.0f lines %s" % (spot_label, lvl, p.x, p.y, p.z, fov, which if which else "all"))

# NOTE (31장) save each touched level explicitly: L_B (persistent) and the L_E sublevel
for lv in ("L_B_Lobby", "L_E_Backstage"):
    les.set_current_level_by_name(lv)
    print("saved", lv, les.save_current_level())
# [AI] 끝
