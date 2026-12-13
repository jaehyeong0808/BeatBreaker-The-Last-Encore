# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Opening flow test (PIE on L_A). Steps separated by ';':
#   state | start (title 게임 시작) | settings | play (phone: play file) | confirm (opening cutscene or phone: 확인) | skip (title+phone -> play)
#   door (Door_ToLobby StartTransition) | shot:name | tp:x,y,z,yaw
STEPS = "__STEP__"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
gi = unreal.GameplayStatics.get_game_instance(w)
story = [s for s in unreal.ObjectIterator(unreal.BBStorySubsystem) if s.get_outer() == gi][0]
pc = unreal.GameplayStatics.get_player_controller(w, 0)
ds = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBTitleDirector)
d = ds[0] if ds else None
for step in [s.strip() for s in STEPS.split(";") if s.strip()]:
    if step == "state":
        pawn = pc.get_controlled_pawn()
        l = pawn.get_actor_location() if pawn else None
        oc = d.get_opening_cutscene() if d else None
        print("level", w.get_name(), "| title", d.get_state_name() if d else "-", "| phone", d.get_phone().get_sequence_state() if d and d.get_phone() else "-",
              "| cutscene", ("%s t=%.1f" % (oc.get_state_name(), oc.get_time())) if oc else "-")
        print("pos", "(%.0f, %.0f, %.0f)" % (l.x, l.y, l.z) if l else None, "| view", pc.get_view_target().get_actor_label() if pc.get_view_target() else None)
        print("flags", sorted(str(f) for f in story.get_flags()), "| objective", story.get_objective(), "| prompt", story.get_current_prompt(), "| hud hidden", story.is_hud_hidden())
    elif step == "start":
        d.get_title_widget().activate(0); print("title: 게임 시작")
    elif step == "settings":
        d.get_title_widget().activate(1); print("title: 설정")
    elif step == "back":
        d.get_title_widget().activate(2); print("title: 뒤로")
    elif step == "play":
        d.get_phone().play_attachment(); print("phone: play")
    elif step == "confirm":
        oc = d.get_opening_cutscene()
        if oc and oc.is_running():
            oc.confirm(); print("cutscene: confirm")
        else:
            d.get_phone().confirm_message(); print("phone: confirm")
    elif step == "skip":
        d.skip_to_play(); print("title skipped")
    elif step == "door":
        door = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBLevelDoor)][0]
        door.start_transition(); print("door: start transition")
    elif step.startswith("shot:"):
        unreal.SystemLibrary.execute_console_command(w, "shot showui"); print("shot", step[5:])
    elif step.startswith("tp:"):
        x, y, z, yaw = [float(v) for v in step[3:].split(",")]
        pawn = pc.get_controlled_pawn()
        pawn.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw), False, True)
        pc.set_control_rotation(unreal.Rotator(0, -8, yaw)); print("tp", step[3:])
    else:
        print("unknown", step)
# [AI] 끝
