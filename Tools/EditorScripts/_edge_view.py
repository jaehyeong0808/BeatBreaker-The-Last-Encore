# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def sw(s, e, r=40, hh=90):
    h = unreal.SystemLibrary.capsule_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), r, hh, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return ("%.0f,%.0f" % (t[4].x, t[4].y), t[9].get_actor_label() if t[9] else None) if t and t[0] else "OPEN"
print("west corner N: street->west", sw((1500, 2000, 100), (-500, 2000, 100)), "plaza->north x0", sw((0, 1000, 100), (0, 2600, 100)))
print("west corner S: street->west", sw((1500, -2000, 100), (-500, -2000, 100)), "plaza->south x0", sw((0, -1000, 100), (0, -2600, 100)))
print("plaza west end", sw((0, 0, 100), (-2000, 0, 100)))
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
st = {"t": 0.0, "n": 0}
builtins._bb_top = st
VIEWS = [((2200, 0, 5200), (2200.1, 0, 0)), ((2900, 400, 900), (4300, 2100, 0))]
def tick(dt):
    st["t"] += dt
    i = st["n"]
    if i >= len(VIEWS) * 2:
        unreal.unregister_slate_post_tick_callback(st["h"]); return
    if i % 2 == 0 and st["t"] > 0.2:
        f, l = VIEWS[i // 2]; f = unreal.Vector(*f)
        ues.set_level_viewport_camera_info(f, unreal.MathLibrary.find_look_at_rotation(f, unreal.Vector(*l)))
        st["n"] += 1; st["t"] = 0.0
    elif i % 2 == 1 and st["t"] > 1.2:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720")
        st["n"] += 1; st["t"] = 0.0
st["h"] = unreal.register_slate_post_tick_callback(tick)
# [AI] 끝
