# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Test (PIE, title screen on): move the PIE TitleCam through framing / exposure options and take a UI shot of each.
# OPTS = [(name, (x,y,z), (lookx,looky,lookz), fov, ev_bias or None, vignette or None), ...]
# (The title director stops driving the camera for this test: its TitleCamera is cleared in the PIE world only.)
OPTS = [("D0",(2900,300,160),(4650,-350,640),60,None,None),("D1",(2900,300,160),(4650,-350,640),60,-1.0,0.6),("D2",(2900,300,160),(4650,-350,640),60,-1.8,0.75),("D2b",(2900,300,160),(4650,-350,640),60,-1.8,0.75)]


def run():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    d = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBTitleDirector)[0]
    cam = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_actor_label() == "TitleCam"][0]
    d.set_editor_property("title_camera", None)
    cc = cam.get_component_by_class(unreal.CameraComponent)
    st = {"t": 0.0, "i": 0, "phase": 0, "h": None}

    def apply(o):
        name, p, l, fov, ev, vig = o
        pos = unreal.Vector(*p)
        cam.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, unreal.Vector(*l)), False, True)
        cc.set_editor_property("field_of_view", fov)
        pp = cc.get_editor_property("post_process_settings")
        pp.set_editor_property("override_auto_exposure_bias", ev is not None)
        pp.set_editor_property("auto_exposure_bias", ev if ev is not None else 0.0)
        pp.set_editor_property("override_vignette_intensity", vig is not None)
        pp.set_editor_property("vignette_intensity", vig if vig is not None else 0.4)
        cc.set_editor_property("post_process_settings", pp)

    def tick(dt):
        st["t"] += dt
        if st["i"] >= len(OPTS):
            return
        if st["phase"] == 0:
            apply(OPTS[st["i"]])
            st["phase"] = 1
            st["t"] = 0.0
        elif st["phase"] == 1 and st["t"] > 2.0:
            unreal.SystemLibrary.execute_console_command(w, "shot showui")
            unreal.log("TITLECAM shot %s" % OPTS[st["i"]][0])
            st["phase"] = 2
            st["t"] = 0.0
        elif st["phase"] == 2 and st["t"] > 1.0:
            st["i"] += 1
            st["phase"] = 0
            if st["i"] >= len(OPTS):
                unreal.log("TITLECAM done")
                unreal.unregister_slate_post_tick_callback(st["h"])

    st["h"] = unreal.register_slate_post_tick_callback(tick)


run()
# [AI] 끝
