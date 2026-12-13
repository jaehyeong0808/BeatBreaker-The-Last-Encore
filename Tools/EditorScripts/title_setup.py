# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Opening flow (BeatBreaker_흐름.txt 1 -> 4), 2026-12-04:
#  L_A: BBTitleDirector + TitleCam (title screen over the dark venue, phone message, then play),
#       Director_Entrance waits for "title_done", Door_ToLobby gets the door push (Entrance_Door, SW_BB_DoorPush).
#  L_B: the scene director fades in from black and walks the player in a few steps (came through the door).
# Re-runnable (finds or creates the actors).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def find(label):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
cam_pos = unreal.Vector(__CAM_POS__)
cam_look = unreal.Vector(__CAM_LOOK__)
cam = find("TitleCam")
if not cam:
    cam = eas.spawn_actor_from_class(unreal.CameraActor, cam_pos, unreal.Rotator(0, 0, 0))
    cam.set_actor_label("TitleCam")
cam.set_actor_location(cam_pos, False, False)
cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(cam_pos, cam_look), False)
cc = cam.get_component_by_class(unreal.CameraComponent)
cc.set_editor_property("field_of_view", __FOV__)
cc.set_editor_property("constrain_aspect_ratio", False)
d = find("TitleDirector")
if not d:
    d = eas.spawn_actor_from_class(unreal.BBTitleDirector, unreal.Vector(390, -300, 130), unreal.Rotator(0, 0, 0))
    d.set_actor_label("TitleDirector")
d.set_editor_property("title_camera", cam)
d.set_editor_property("show_title", True)
ent = find("Director_Entrance")
ent.set_editor_property("wait_for_flag", "title_done")
door = find("Door_ToLobby")
door.set_editor_property("door_mesh", find("Entrance_Door"))
door.set_editor_property("use_sound", unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_DoorPush"))
door.set_editor_property("fade_time", 0.45)
door.set_editor_property("push_time", 0.8)
door.set_editor_property("push_distance", 60.0)
door.set_editor_property("hud_prompt", "공연장 안으로 들어가기")
ps = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)][0]
print("L_A start", ps.get_actor_location(), ps.get_actor_rotation().yaw, "cam", cam.get_actor_location(), cam.get_actor_rotation())
print("saved A", les.save_current_level())
les.load_level("/Game/BeatBreaker/Maps/L_B_Lobby")
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.BBSceneDirector) and a.get_outer().get_outer().get_name() == "L_B_Lobby":
        a.set_editor_property("fade_in_time", 1.2)
        a.set_editor_property("auto_walk_time", 0.9)
        print("L_B director", a.get_actor_label(), "obj", a.get_editor_property("start_objective"))
    if isinstance(a, unreal.PlayerStart):
        print("L_B start", a.get_actor_location(), a.get_actor_rotation().yaw)
print("saved B", les.save_all_dirty_levels())
# [AI] 끝
