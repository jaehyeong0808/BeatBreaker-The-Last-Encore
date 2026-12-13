# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# Editor viewport shots: list of (name, from, to) -> Saved\Shots\vp_<name>.png (taken one per tick).
SHOTS = [
    ("F_a", (11500, -1900, 300), (12000, -2450, 150)),
    ("F_b", (12450, -2850, 300), (11950, -2350, 150)),
    ("F_c", (11950, -2400, 1400), (11951, -2401, 0)),
]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
st = {"i": 0, "wait": 0, "h": None}


def rot(a, b):
    d = unreal.Vector(b[0] - a[0], b[1] - a[1], b[2] - a[2])
    return unreal.Rotator(0, math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), math.degrees(math.atan2(d.y, d.x)))


def tick(dt):
    if st["i"] >= len(SHOTS):
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.log("VPSHOTS done")
        return
    n, a, b = SHOTS[st["i"]]
    if st["wait"] == 0:
        ues.set_level_viewport_camera_info(unreal.Vector(*a), rot(a, b))
    st["wait"] += 1
    if st["wait"] == 4:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/vp_%s.png" % n)
    if st["wait"] >= 8:
        st["wait"] = 0
        st["i"] += 1


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("VPSHOTS armed")
# [AI] 끝
