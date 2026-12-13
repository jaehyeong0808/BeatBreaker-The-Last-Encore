# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-06: the title menu plays the lobby's LAST ENCORE loop (SW_Lobby_LastEncoreLoop = Exhilarate bars 88-95,
# muffled, 170 BPM, 8 bars = 11.294 s, loops by itself). Sets the TitleDirector in L_A (C++ defaults are the same;
# this only makes sure no old per-instance value - the EDM intro - is left). Re-runnable.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
d = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "TitleDirector"][0]
d.modify()
d.set_editor_property("title_music", unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Lobby_LastEncoreLoop"))
d.set_editor_property("loop_start", 0.0)
d.set_editor_property("loop_end", 8 * 240.0 / 170.0)
d.set_editor_property("music_bpm", 170.0)
d.set_editor_property("first_beat", 0.0)
d.set_editor_property("music_volume", 0.55)
for p in ("camera_sway", "beat_push", "beat_fov_kick", "beat_roll", "beat_exposure_kick", "title_music", "loop_end"):
    print(p, d.get_editor_property(p))
print("saved", les.save_current_level())
# [AI] 끝
