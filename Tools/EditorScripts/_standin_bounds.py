# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor):
    c = a.get_component_by_class(unreal.SkeletalMeshComponent)
    print(a.get_actor_label(), "hidden", a.get_editor_property("hidden"), "loc", a.get_actor_location(), "yaw", a.get_actor_rotation().yaw,
          "scale", c.get_editor_property("relative_scale3d").x, "mesh", c.get_skinned_asset().get_name())
    names = [str(n) for n in c.get_all_socket_names()]
    print("   nbones", len(names), names[:6])
    for key in ["Hips", "Head", "LeftFoot", "LeftHand", "RightHand"]:
        m = [n for n in names if n.endswith(key)]
        if m:
            p = c.get_socket_location(m[0])
            print("   ", m[0], round(p.x), round(p.y), round(p.z))
    pd = c.get_editor_property("animation_data")
    ai = c.get_anim_instance()
    print("   anim_to_play", pd.get_editor_property("anim_to_play"), "mode", c.get_editor_property("animation_mode"))
    if ai:
        try:
            print("   playing", ai.is_playing(), "pos", ai.get_current_time() if hasattr(ai, "get_current_time") else "?")
        except Exception as e:
            print("   ai err", e)
# [AI] 끝
