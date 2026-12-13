import unreal
# (2026-12-13, handover 63) Switch the accident record and the ending between
#   MODE = "engine": our own stage (scripts acc_record_place + end_place_1213 — the current state)
#   MODE = "video" : the teammates' two videos, exactly as chapters 61/62 had them
#                    (MS_AccidentRecord after "기록 대조 완료"; MS_Ending from 6.6 s after the 2-on-1)
# Nothing is deleted either way: the videos (Content/Movies, MS_*) and the engine pieces (ACC_*, END_*) both stay in the map/project;
# only the lines of Act_RecordReplay / Act_FinalEnd change. Change MODE below and run:
#   Tools\ZoneA\ue.ps1 with this file (full path). No ".p" + "y" file names in this text: the remote runner reads such text as a file path.
MODE = "video"   # 2026-12-13: the user preferred the teammates' videos

import os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if "L_E_Backstage" not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
    les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
HERE = os.path.join(unreal.Paths.project_dir(), "Tools", "ZoneA")

if MODE == "engine":
    for f in ("acc_record_place", "end_place_1213"):
        exec(open(os.path.join(HERE, f + os.extsep + "py"), encoding="utf-8").read(), {"__name__": "__bb__"})
    print("record mode: ENGINE (our stage)")
elif MODE == "video":
    S = unreal.BBLineStyle
    A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

    def movie_line(text, dur, movie, start=0.0, cues=()):
        l = unreal.BBLine()
        l.set_editor_property("text", text)
        l.set_editor_property("style", S.SYSTEM)
        l.set_editor_property("duration", dur)
        l.set_editor_property("no_subtitle", True)
        l.set_editor_property("cinematic", True)      # F does not skip a video, Tab does
        l.set_editor_property("movie", unreal.load_asset(movie))
        l.set_editor_property("movie_start", start)
        l.set_editor_property("cues", list(cues))
        return l

    rr = A["Act_RecordReplay"]
    rec0 = rr.get_editor_property("lines")[0]
    if "기록 대조" not in rec0.get_editor_property("text"):
        raise RuntimeError("Act_RecordReplay line 0 is not '기록 대조 완료'")
    fill = unreal.BBCue()
    fill.set_editor_property("actor", A["CS07_Fill"])
    fill.set_editor_property("show", A["CS07_Fill"])
    rr.set_editor_property("lines", [rec0, movie_line("[사고 영상] 3년 전 마지막 공연 · 안전 제한 해제 · 출력 241% · 비상구 개방 · 원본과 공개본 대조", 90.5,
                                                      "/Game/BeatBreaker/Movies/MS_AccidentRecord", 0.0, [fill])])
    fe = A["Act_FinalEnd"]
    fe.set_editor_property("lines", [movie_line("[엔딩 영상] 이제야 끝났네 / 다시 시작할 수 있겠지 · 얼마 후 · 신문 · 정리하는 세 사람 · 새 포스터 · 크레딧",
                                                65.0 - 6.6 + 1.0, "/Game/BeatBreaker/Movies/MS_Ending", 6.6)])
    fe.set_editor_property("lights_on", [])
    fe.set_editor_property("lights_off", [])
    fe.set_editor_property("light_fade_time", 0.6)
    les.save_current_level()
    print("record mode: VIDEO (teammates' MS_AccidentRecord / MS_Ending)")
else:
    raise RuntimeError("MODE must be 'engine' or 'video'")
