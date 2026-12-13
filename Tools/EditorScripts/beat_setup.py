# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# Beat sync + beat performance (C++ 2026-12-04, 20장). Run with L_B loaded (pie loadB), after char_story_anims.
#  - Music actions start the beat clock (BPM / first downbeat from BeatBreaker_흐름.txt, EDM first bar 1.446 s).
#  - Kane / Eve kick loops: one kick per bar, the foot peak (0.967 s into Mma_Kick) on the downbeat.
#  - Leon's finishing kick waits so its strike lands on a beat; the final hip hop dance is stretched to 128 BPM.
#  - Fight stand-in spots become beat performances: left mouse / F on the beat (Kane: health, Eve: 기록 복원 points).
# Re-runnable.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = "/Game/BeatBreaker/Characters/Anims/"
KICK = unreal.load_asset(A + "Mma_Kick")
IDLE = unreal.load_asset(A + "Retargeted/MM_Idle_Mixamo")
KICK_HIT = 0.967            # foot highest (measured with _anim_beat_probe)
DANCE_BEATS = 23            # Hip_Hop_Dancing 13.77 s = 23 beats of its own ~100 BPM
DANCE_HIT = 0.18            # a foot landing / accent in the dance
EDM_BPM, EDM_BAR = 128.0, 1.446
KANE_BPM, KANE_FIRST = 118.0, 0.184

acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
def find(label):
    a = acts.get(label)
    if not a:
        raise RuntimeError("missing actor " + label)
    return a

def setp(a, **kw):
    for k, v in kw.items():
        a.set_editor_property(k, v)
    return a

def drop_placeholder_lines(a, extra=()):
    lines = [l for l in a.get_editor_property("lines") if not l.text.startswith("[") and l.text not in extra]
    a.set_editor_property("lines", lines)
    return len(lines)

kane = find("Kane_StandIn")
eve = find("Eve_StandIn")

# ---- Kane fight (Bet You Can ver 2, 118 BPM) ----
setp(find("Act_KanePush"), music_bpm=KANE_BPM, music_first_beat=KANE_FIRST, beat_label="케인의 드럼",
     actor_anim_beats=4.0, actor_anim_hit_time=KICK_HIT)
spot = setp(find("Spot_KaneFight"), prompt_text="케인과 전투",
            beat_mode=unreal.BBBeatMode.DAMAGE, beat_goal=400.0, beat_title="케인", beat_subtitle="ECHO 드러머",
            beat_opponent=kane, attack_anim=KICK, attack_anim_start=0.85, attack_anim_rate=1.5, halfway_toast="")
print("Spot_KaneFight lines", drop_placeholder_lines(spot, ("케인 제압",)))
setp(find("Act_KaneFinisher"), player_anim_on_beat=True, player_anim_hit_time=KICK_HIT, player_anim_beats=0.0,
     player_view_yaw_offset=-28.0)   # camera to the side: Kane is not hidden behind Leon

# ---- Eve fight / last rehearsal (EDM Detection Mode, 128 BPM) ----
colors = {1: "파랑 · 공격 중심", 2: "빨강 · 회피 중심", 3: "보라 · 종합"}
goals = {1: 100.0, 2: 120.0, 3: 150.0}
for n in (1, 2, 3):
    setp(find("Act_EveS%d" % n), music_bpm=EDM_BPM, music_first_beat=EDM_BAR, beat_label="케인의 드럼",
         anim_actor=eve, actor_anim=KICK, actor_anim_loop=True, actor_anim_beats=4.0, actor_anim_hit_time=KICK_HIT)
    spot = setp(find("Spot_EveFight%d" % n), prompt_text="마지막 리허설  %d구간 시작" % n,
                beat_mode=unreal.BBBeatMode.RESTORE, beat_goal=goals[n], beat_title="기록 복원  %d / 3" % n,
                beat_subtitle="상대역 이브  ·  " + colors[n], beat_opponent=eve,
                attack_anim=KICK, attack_anim_start=0.85, attack_anim_rate=1.5,
                halfway_toast="동작 신호 일치  —  음성 기록 일부 복원")
    print("Spot_EveFight%d lines" % n, drop_placeholder_lines(spot))
setp(find("Act_RecordReplay"), anim_actor=eve, actor_anim=IDLE, actor_anim_loop=True)   # Eve stops attacking

# ---- Final performance (no fail state): beat guide only, dance on the beat ----
fin = setp(find("Act_Final"), music_bpm=EDM_BPM, music_first_beat=EDM_BAR, beat_label="ECHO  ·  마지막 연주",
           show_beat_guide=True, player_anim_beats=float(DANCE_BEATS), player_anim_hit_time=DANCE_HIT)
lines = list(fin.get_editor_property("lines"))
for l in lines:
    if l.text.startswith("[마지막 연주 자리]"):
        l.text = "화면 아래 박자에 맞춰 공격 키를 눌러 보세요.  놓쳐도 음악은 끝까지 흐릅니다."
fin.set_editor_property("lines", lines)

les.save_all_dirty_levels()
print("beat setup done")
# [AI] 끝
