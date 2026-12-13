# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, builtins
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
k = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "Kane_StandIn"][0]
m = k.get_component_by_class(unreal.SkeletalMeshComponent)
st = {"t": 0.0, "zr": [], "zl": [], "zf": [], "h": None}
def tick(dt):
    st["t"] += dt
    st["zr"].append(m.get_socket_location("RightHand").z)
    st["zl"].append(m.get_socket_location("LeftHand").z)
    st["zf"].append(m.get_socket_location("RightFoot").z)
    if st["t"] > 2.0:
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.log("KANEPLAY frames %d  Rhand z %.1f..%.1f  Lhand z %.1f..%.1f  Rfoot z %.1f..%.1f  pos %.2f" % (len(st["zr"]), min(st["zr"]), max(st["zr"]), min(st["zl"]), max(st["zl"]), min(st["zf"]), max(st["zf"]), m.get_position()))
st["h"] = unreal.register_slate_post_tick_callback(tick)
# [AI] 끝
