# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# PIE: put Leon where a player would press F at the entrance door (edge of the trigger, off-centre) and start the transition.
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn.set_actor_location_and_rotation(unreal.Vector(4330, 170, 100), unreal.Rotator(0, 0, 20), False, True)
pc.set_control_rotation(unreal.Rotator(0, -8, 10))
LevelDoor = unreal.load_class(None, "/Script/Asset_Test.BBLevelDoor")
for d in unreal.GameplayStatics.get_all_actors_of_class(w, LevelDoor):
    d.start_transition()
    print("door go", d.get_name())

import unreal
# PIE: optionally teleport the pawn (TP = "x,y,z,yaw" or ""), then take player-view shots at the given times
# -> Saved\Shots\cam_<PREFIX><i>.png  (so grid.ps1 can combine them)
TP, PREFIX, TIMES = "", "doorB", [0.2,0.6,1.0,1.4,1.8,2.2,2.6,3.0]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
if TP:
    x, y, z, yaw = [float(v) for v in TP.split(",")]
    pawn.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw), False, True)
    pc.set_control_rotation(unreal.Rotator(0, -8, yaw))
st = {"t": 0.0, "i": 0, "h": None}


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(TIMES):
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.log("SEQSHOTS done")
        return
    if st["t"] >= TIMES[st["i"]]:
        try:
            l = pawn.get_actor_location()
        except Exception:
            unreal.unregister_slate_post_tick_callback(st["h"])
            unreal.log("SEQSHOTS pawn gone (level changed)")
            return
        unreal.log("SEQSHOTS %d t=%.2f pawn (%.0f,%.0f,%.0f) yaw %.0f" % (st["i"], st["t"], l.x, l.y, l.z, pawn.get_actor_rotation().yaw))
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/cam_%s%d.png" % (PREFIX, st["i"]))
        st["i"] += 1


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("SEQSHOTS armed")

# [AI] 끝
