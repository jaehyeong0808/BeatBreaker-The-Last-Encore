# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os
# (2026-12-13, handover 61) The teammates' two videos and the new final song.
#  - Content/Movies/BB_AccidentRecord_v8.mp4  (3 years ago, 1:29)   -> MS_AccidentRecord (played by Act_RecordReplay, see cs10_reconcile_place)
#  - Content/Movies/BB_Ending_LastEncore_v1.mp4 (ending, 1:05)    -> MS_Ending: replaces the last lines, the epilogue cards and the credits
#    It starts at 6.6 s: its first seconds replay the last blows of the 2-on-1 that the player has just played.
#  - Fight_Final: Exhilarate as before, beat bar 170 BPM (every beat) instead of 85. (The scratch-made song
#    Tools/Music_wav/BB_FinalEncore.wav / SW_BB_FinalEncore of the first round is no longer used.)
#  - Act_RehearsalStart no longer hides Kane's sticks.
# Re-runnable. Run after final_showfight / music_lastencore_apply when story3_place has been run again.
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")

MOV = "/Game/BeatBreaker/Movies"


def media(name, file):
    p = MOV + "/" + name
    a = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, MOV, unreal.FileMediaSource, unreal.FileMediaSourceFactoryNew())
    a.set_file_path(os.path.join(unreal.Paths.project_content_dir(), "Movies", file).replace("\\", "/"))
    eal.save_loaded_asset(a, False)
    print("media", name, a.get_editor_property("file_path"), a.get_url())
    return a


ms_acc = media("MS_AccidentRecord", "BB_AccidentRecord_v8.mp4")
ms_end = media("MS_Ending", "BB_Ending_LastEncore_v1.mp4")

# ---- the 2-on-1 song (second round of feedback, 2026-12-13): keep Exhilarate (the new song "Last Encore" is not used),
# only the beat bar gets faster: every beat of the 170 BPM song (it was 85 = every other beat). A tempo in between
# (e.g. 140) would put the notes off the song's beats, so 170 is the next step that stays on the music.
BPM, FIRST = 170.0, 1.101      # Exhilarate: first beat 1.101 s, bar = 1.41176 s (final_showfight)
BAR = 4 * 60.0 / 170.0


def bar(n):
    return round(FIRST + n * BAR, 3)


A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
ff = A["Fight_Final"]
secs = list(ff.get_editor_property("sections"))
s = secs[0]
s.set_editor_property("music", unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"))
s.set_editor_property("bpm", BPM)
s.set_editor_property("first_beat", FIRST)
s.set_editor_property("music_start", bar(52))  # as final_showfight: bar 52 -> the final hit on bar 96
s.set_editor_property("loop_start", bar(52))
s.set_editor_property("loop_end", bar(96))
s.set_editor_property("label", "LAST ENCORE  ·  Exhilarate")
secs[0] = s
ff.modify()
ff.set_editor_property("sections", secs)
# Kane keeps his sticks through the rehearsal and the Eve fight (he counts it in and drums it): Act_RehearsalStart
# hid them (since 2026-12-08), so the count was played with empty hands until Act_RecordReplay showed them again.
rs = A["Act_RehearsalStart"]
rs.set_editor_property("hide_actors", [x for x in rs.get_editor_property("hide_actors") if x and not x.get_actor_label().startswith("KaneStick_")])
print("Act_RehearsalStart hide", [x.get_actor_label() for x in rs.get_editor_property("hide_actors")])
# Kane's count-in started with a flash of his bind pose (arms out): Act_ReunionFreeKane put him back into single-node
# DrumSit, and the count's cue player switching the mesh over showed the reference pose for a moment. CS07 already ends
# with Kane drumming (a cue, also when skipped), so the action only moves him and shows the sticks now.
fk = A["Act_ReunionFreeKane"]
fk.set_editor_property("anim_actor", None)
fk.set_editor_property("actor_anim", None)

S = unreal.BBLineStyle


def line(speaker, text, dur=0.0, style=S.PRESENT):
    l = unreal.BBLine()
    l.set_editor_property("speaker", speaker)
    l.set_editor_property("text", text)
    l.set_editor_property("style", style)
    l.set_editor_property("duration", dur)
    return l


# ---- the ending: the video right after the 2-on-1 (its own last lines, epilogue and credits), then black and back to the start
END_START = 6.6
mv = line("", "[엔딩 영상] 이제야 끝났네 / 다시 시작할 수 있겠지 · 얼마 후 · 신문 · 정리하는 세 사람 · 새 포스터 · 크레딧", 65.0 - END_START + 1.0, S.SYSTEM)
mv.set_editor_property("no_subtitle", True)
mv.set_editor_property("movie", ms_end)
mv.set_editor_property("movie_start", END_START)
mv.set_editor_property("cinematic", True)           # cinematic lines ignore F / Enter: only Tab (the on-screen hint) skips the video
fe = A["Act_FinalEnd"]
fe.set_editor_property("delay", 1.0)
fe.set_editor_property("lines", [mv])
fe.set_editor_property("lines_delay", 0.0)
ep = A["Act_Epilogue"]
ep.set_editor_property("fade_time", 0.01)          # the video ends on its own black card: stay black, no flash of the stage
ep.set_editor_property("music", None)
ep.set_editor_property("lines_delay", 0.6)
ep.set_editor_property("lines", [line("BEATBREAKER", "F / Enter  —  처음 화면으로 돌아가기", -1.0, S.RECORD)])

# ---- the accident video ends on black too: no flash of the stage before the blackout
bo = A["Act_RecordBlackout"]
bo.set_editor_property("fade_time", 0.01)
bo.set_editor_property("lines_delay", 1.2)

les.save_current_level()
s0 = ff.get_editor_property("sections")[0]
print("Fight_Final", s0.get_editor_property("bpm"), s0.get_editor_property("music_start"), s0.get_editor_property("loop_start"), s0.get_editor_property("loop_end"), s0.get_editor_property("label"))
# [AI] 끝
