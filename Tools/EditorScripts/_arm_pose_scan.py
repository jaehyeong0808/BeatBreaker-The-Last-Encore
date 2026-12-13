# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE: step through anims on Leon's mesh (paused at 40% of each) and report the upper-arm elevation.
# One anim per call: reads the pose set by the previous call, then sets the next one. State kept in a file.
import os, json
STATE = os.path.join(unreal.Paths.project_saved_dir(), "arm_scan.json")
LIST = ["/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo", "/Game/BeatBreaker/Characters/Anims/Fight/Standing_Idle_Mixamo",
        "/Game/BeatBreaker/Characters/Anims/Fight/H2H_Idle_Mixamo", "/Game/BeatBreaker/Characters/Anims/Fight/MM_HitReact_Front_Lgt_01_Mixamo",
        "/Game/BeatBreaker/Characters/Anims/Fight/MM_Attack_01_Mixamo", "/Game/BeatBreaker/Characters/Anims/Fight/MM_Dash_Mixamo",
        "/Game/BeatBreaker/Characters/Anims/Fight/H2H_PunchCombo03_Mixamo", "/Game/BeatBreaker/Characters/Anims/Mma_Kick",
        "/Game/BeatBreaker/Characters/Anims/Fight/TalkGesture_Dramatic01_Mixamo", "/Game/BeatBreaker/Characters/Anims/Fight/Paired_PushShove_Att_Mixamo"]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
m = pawn.mesh
st = json.load(open(STATE)) if os.path.exists(STATE) else {"i": -1}
i = st["i"]


def elev(a, b):
    d = m.get_socket_location(b) - m.get_socket_location(a)
    return math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


if 0 <= i < len(LIST):
    print("ARM %-34s L %4.0f  R %4.0f   foreL %4.0f foreR %4.0f" % (LIST[i].split("/")[-1], elev("LeftArm", "LeftForeArm"), elev("RightArm", "RightForeArm"),
                                                                elev("LeftForeArm", "LeftHand"), elev("RightForeArm", "RightHand")))
i += 1
if i < len(LIST):
    an = unreal.load_asset(LIST[i])
    m.play_animation(an, False)
    m.set_position(an.get_play_length() * 0.4, False)
    m.set_play_rate(0.0)
    st["i"] = i
else:
    st["i"] = -1
    m.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    print("ARM done")
json.dump(st, open(STATE, "w"))
# [AI] 끝
