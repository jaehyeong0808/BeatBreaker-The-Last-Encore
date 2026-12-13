# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Where is music played: AmbientSound actors + BBFlagAction/BBSceneDirector music in the lobby / plaza / backstage maps.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
s = unreal.load_asset("/Game/BeatBreaker/Prologue/Audio/S_LastEncore_Test")
print("phone sound", s, s.get_class().get_name() if s else None, s.get_editor_property("duration") if s else None)
for m in ("L_A_EntrancePlaza", "L_B_Lobby", "L_E_Backstage"):
    les.load_level("/Game/BeatBreaker/Maps/" + m)
    for a in eas.get_all_level_actors():
        c = a.get_class().get_name()
        snd = None
        if c == "AmbientSound":
            snd = a.get_component_by_class(unreal.AudioComponent).get_editor_property("sound")
            print(m, "AMBIENT", a.get_actor_label(), snd.get_name() if snd else None, a.get_actor_location())
            continue
        for p in ("music", "bgm", "start_music"):
            try:
                v = a.get_editor_property(p)
            except Exception:
                continue
            if v:
                extra = ""
                for q in ("music_start_time", "music_volume", "trigger_flag", "music_stop_flag"):
                    try:
                        extra += " %s=%s" % (q, a.get_editor_property(q))
                    except Exception:
                        pass
                print(m, c, a.get_actor_label(), p, v.get_name(), extra)
# [AI] 끝
