# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# 2026-12-06: the finale ("마지막 연주") becomes a staged 2-on-1 bout: Eve and Kane take turns against Leon on
# Exhilarate (Kevin MacLeod, 170 BPM), no defeat (흐름: 패배 조건 없음), it ends on the song's last hit.
# Run with L_E_Backstage loaded, after fight_place / eve_rehearsal_fix / eve_music_shinytech. Re-runnable.
#  - Fight_Final: copy of Fight_Eve (anims, lights, HUD look), Opponent = Eve_StandIn, Partner = Kane_StandIn
#    (Kane keeps his own moves from Fight_Kane), StartFlag final_play -> DoneFlags final_fight_done.
#  - Beat grid in half time (85 BPM = every other beat of the 170 BPM song): kick / snare, readable attacks.
#    Song: first beat 1.101 s (fold 0.025 + method offset 0.017, downbeat 3 beats later), bar = 1.41176 s.
#    Starts at bar 52 (74.513 s, intro shots + count-in), ends on the final hit, bar 96 (136.630 s) -> about 62 s.
#  - Old stand-in actions: Act_Final keeps only "clear objective", Act_FinalKane (Kane to the drums) is switched off,
#    Act_FinalEnd waits for final_fight_done instead of 30 s.
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def find(label):
    a = acts.get(label)
    if not a:
        raise RuntimeError("missing actor " + label)
    return a


A = "/Game/BeatBreaker/Characters/Anims/"
fe, fk = find("Fight_Eve"), find("Fight_Kane")
eve, kane = find("Eve_StandIn"), find("Kane_StandIn")
BPM, FIRST = 85.0, 1.101
BAR = 4 * 60.0 / 170.0


def bar(n):
    return round(FIRST + n * BAR, 3)


# Kane's start mark: right of Eve as seen from Leon's duel mark, facing Leon.
tp = acts.get("TP_KaneDuel")
if not tp:
    tp = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(11290, -170, 117), unreal.Rotator(0, 0, 0))
    tp.set_actor_label("TP_KaneDuel")
rion = fe.get_editor_property("player_start").get_actor_location()
d = rion - unreal.Vector(11290, -170, 117)
import math
tp.set_actor_location_and_rotation(unreal.Vector(11290, -170, 117), unreal.Rotator(0, 0, math.degrees(math.atan2(d.y, d.x)) - 90.0), False, True)

ff = acts.get("Fight_Final")
if not ff:
    ff = eas.duplicate_actor(fe)
    ff.set_actor_label("Fight_Final")
ff.set_actor_location(fe.get_actor_location(), False, True)

ff.set_editor_property("start_flag", "final_play")
ff.set_editor_property("done_flags", ["final_fight_done"])
ff.set_editor_property("objective", "")
ff.set_editor_property("mode", unreal.BBFightMode.RESTORE)
ff.set_editor_property("no_defeat", True)
ff.set_editor_property("opponent", eve)
ff.set_editor_property("opponent_name", "이브 & 케인")
ff.set_editor_property("opponent_title", "LAST ENCORE  ·  2 대 1 격투 안무")
ff.set_editor_property("opponent_card_name", "EVE & KANE")
ff.set_editor_property("arena_radius", 600.0)
ff.set_editor_property("extra_gap_beats", 0.0)
ff.set_editor_property("zone_radius", 300.0)
ff.set_editor_property("count_label", "ECHO")
ff.set_editor_property("go_text", "LAST ENCORE!")
ff.set_editor_property("beat_label", "ECHO  ·  LAST ENCORE")
ff.set_editor_property("opponent_defeat", unreal.load_asset(A + "Retargeted/MM_Idle_Mixamo"))
ff.set_editor_property("opponent_defeat_start", 0.0)
shots = [a for a in fe.get_editor_property("intro_shots") if a and a.get_actor_label() in ("Cam_EveIntro_Stage", "Cam_EveIntro_OverLeon")]
ff.set_editor_property("intro_shots", shots)
ff.set_editor_property("intro_shot_beats", 4)

# Partner = Kane, with his own moves from the Kane fight.
ff.set_editor_property("partner", kane)
ff.set_editor_property("partner_start", tp)
ff.set_editor_property("partner_color", fk.get_editor_property("opponent_color"))
ff.set_editor_property("partner_flank_distance", 420.0)
for src, dst in (("opponent_strike", "partner_strike"), ("opponent_strike_hit", "partner_strike_hit"),
                 ("opponent_strike2", "partner_strike2"), ("opponent_strike2_hit", "partner_strike2_hit"),
                 ("opponent_slam", "partner_slam"), ("opponent_slam_hit", "partner_slam_hit")):
    ff.set_editor_property(dst, fk.get_editor_property(src))
ff.set_editor_property("partner_receive", fe.get_editor_property("opponent_receive"))

# One section: the whole climax of Exhilarate. Pattern alternates Eve (even) / Kane (odd): keep it even.
M = unreal.BBFightMove
s = unreal.BBFightSection()
s.set_editor_property("label", "LAST ENCORE  ·  Exhilarate")
s.set_editor_property("music", unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"))
s.set_editor_property("music_volume", 0.85)
s.set_editor_property("bpm", BPM)
s.set_editor_property("first_beat", FIRST)
s.set_editor_property("music_start", bar(52))
s.set_editor_property("loop_start", bar(52))
s.set_editor_property("loop_end", bar(96))
s.set_editor_property("pattern", [M.STRIKE, M.STRIKE,        # Eve, Kane
                                  M.DOUBLE, M.SHOCKWAVE,     # Eve, Kane (jump)
                                  M.TELEPORT, M.DOUBLE,      # Eve (blink), Kane
                                  M.DOUBLE, M.RUSH])         # Eve, Kane (flurry)
s.set_editor_property("chain", False)
s.set_editor_property("goal", 0.0)
s.set_editor_property("color", unreal.LinearColor(0.8, 0.35, 1.0, 1.0))
s.set_editor_property("banner", "LAST ENCORE")
secs_eve = fe.get_editor_property("sections")
s.set_editor_property("lights", list(secs_eve[len(secs_eve) - 1].get_editor_property("lights")))
s.set_editor_property("drum_layer", 0)     # the song's own beat is very clear (FULL 17.3)
ff.modify()
ff.set_editor_property("sections", [s])

# Old stand-in actions of the finale.
act = find("Act_Final")
act.modify()
for p, v in (("music", None), ("player_anim", None), ("show_beat_guide", False), ("move_actor", None),
             ("player_target", None), ("lines", [])):
    try:
        act.set_editor_property(p, v)
    except Exception as e:
        print("Act_Final", p, "skip:", e)
k = find("Act_FinalKane")
k.modify()
k.set_editor_property("trigger_flag", "final_kane_drums_unused")
end = find("Act_FinalEnd")
end.modify()
end.set_editor_property("trigger_flag", "final_fight_done")
end.set_editor_property("delay", 0.5)
lines = list(end.get_editor_property("lines"))
if lines and lines[0].text.startswith("(마지막 박자"):
    l = lines[0]
    l.text = "(마지막 박자 — 파랑 · 빨강 · 보라 조명이 함께 켜지고, 세 사람의 동작이 동시에 멈춘다)"
    lines[0] = l
end.set_editor_property("lines", lines)
# "장비에서 미완성 곡의 마지막 멜로디가 짧게 흘러나온다": the melody heard before the finale is now the finale song's
# last phrase (bar 88 -> the final hit), quiet, so the finale completes the tune the player just heard.
mel = find("Act_Melody")
mel.modify()
mel.set_editor_property("music", unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"))
mel.set_editor_property("music_start_time", round(FIRST + 88 * 4 * 60.0 / 170.0, 3))
for p, v in (("music_bpm", 170.0), ("music_first_beat", FIRST)):
    try:
        mel.set_editor_property(p, v)
    except Exception as e:
        print("Act_Melody", p, "skip:", e)
sp = find("Spot_FinalStart")
sp.set_editor_property("prompt_text", "마지막 공연 시작  —  이브 · 케인과 2 대 1 격투 안무")

les.save_all_dirty_levels()
sec = ff.get_editor_property("sections")[0]
print("Fight_Final", ff.get_actor_location(), "partner", ff.get_editor_property("partner").get_actor_label(),
      "music %.3f-%.3f" % (sec.get_editor_property("music_start"), sec.get_editor_property("loop_end")),
      "pattern", [str(x).split(".")[-1] for x in sec.get_editor_property("pattern")],
      "lights", len(sec.get_editor_property("lights")), "shots", [a.get_actor_label() for a in ff.get_editor_property("intro_shots")])
print("Act_FinalEnd", end.get_editor_property("trigger_flag"), end.get_editor_property("delay"))
# [AI] 끝
