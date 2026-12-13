# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Dump the animation / skill / tutorial settings of every BBBeatFight in the open editor map.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("map", w.get_path_name())
PROPS = ["mode", "b_tutorial", "player_combo", "player_combo_hit", "player_dash", "player_hurt", "player_hurt_start",
         "player_skill_q", "player_skill_q_hit", "player_skill_e", "player_skill_e_hit", "player_stance",
         "player_finisher", "player_finisher_hit", "player_dodge_fwd", "player_counter", "player_counter_hit",
         "player_encore", "player_encore_hits", "encore_beats", "player_death",
         "opponent", "partner", "opponent_idle", "opponent_taunt", "opponent_strike", "opponent_strike_hit", "opponent_strike2",
         "opponent_strike2_hit", "opponent_slam", "opponent_slam_hit", "opponent_receive", "opponent_takedown",
         "partner_strike", "partner_strike2", "partner_slam", "opponent_speed", "extra_gap_beats"]


def nm(v):
    if isinstance(v, unreal.Object):
        return v.get_path_name().split(".")[-1]
    if isinstance(v, (list, unreal.Array)):
        return "[" + ", ".join(nm(x) for x in v) + "]"
    if isinstance(v, float):
        return "%.3f" % v
    return str(v)


for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.BBBeatFight):
    print("==", a.get_actor_label())
    for p in PROPS:
        try:
            print("  %s = %s" % (p, nm(a.get_editor_property(p))))
        except Exception as e:
            print("  %s ?" % p)
    for i, s in enumerate(a.get_editor_property("sections")):
        print("  sec%d %s bpm %.1f first %.3f start %.2f loop %.2f-%.2f goal %.0f endHP %.2f pattern %s music %s" % (
            i, s.label, s.bpm, s.first_beat, s.music_start, s.loop_start, s.loop_end, s.goal, s.end_health_fraction,
            [str(m).split(".")[-1] for m in s.pattern], nm(s.music)))
# [AI] 끝
