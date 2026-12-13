# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for n in ("SW_BetYouCan_v2", "SW_EDMDetectionMode", "SW_CyborgNinja", "SW_VolatileReaction"):
    a = unreal.load_asset("/Game/BeatBreaker/Audio/Music/" + n)
    print("MUS", n, a.get_editor_property("duration") if a else None, a.get_editor_property("looping") if a else None)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("Act_KanePush", "Act_EveS1", "Act_EveS2", "Act_EveS3", "Act_Final"):
        print("ACT", a.get_actor_label(), a.get_editor_property("music_start_time"), a.get_editor_property("music_first_beat"), a.get_editor_property("music_volume"),
              a.get_editor_property("music_stop_flag"), a.get_editor_property("actor_anim_beats"), a.get_editor_property("beat_label"),
              [x.get_actor_label() for x in a.get_editor_property("lights_on") if x], [x.get_actor_label() for x in a.get_editor_property("lights_off") if x])
# [AI] 끝
