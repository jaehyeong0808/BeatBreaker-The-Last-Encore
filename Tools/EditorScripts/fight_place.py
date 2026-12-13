# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# BeatBreaker beat fights (2026-12-04): Kane (Damage, 2 songs) and Eve (Restore, 3 sections) as ABBBeatFight actors.
# Re-runnable: deletes the "Fight4" outliner folder in L_E_Backstage and builds it again; edits the old actions in place.
#  - Act_KanePush / Act_EveS1..3 no longer start music or kick loops (the fight owns the music).
#  - Spot_KaneFight / Spot_EveFight1..3 (old stand-in beat performance) are switched off.
import unreal, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
FOLDER = "Fight4"
V = unreal.Vector
R = lambda yaw=0.0, pitch=0.0: unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
FM = unreal.BBFightMove

for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def find(label):
    a = acts.get(label)
    if not a:
        raise RuntimeError("missing actor " + label)
    return a


_anims = {}
for p in eal.list_assets("/Game/BeatBreaker/Characters", recursive=True, include_folder=False):
    _anims.setdefault(p.split(".")[-1], p)


def anim(name):
    p = _anims.get(name)
    if not p:
        raise RuntimeError("missing anim " + name)
    return unreal.load_asset(p)


def music(name):
    return unreal.load_asset("/Game/BeatBreaker/Audio/Music/" + name)


def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def look_cam(label, loc, target, fov=40.0):
    d = target - loc
    yaw = math.degrees(math.atan2(d.y, d.x))
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    c = spawn(unreal.CameraActor, label, loc, R(yaw, pitch))
    cc = c.get_component_by_class(unreal.CameraComponent)
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


def facing(actor_yaw):
    # stand-in meshes face +Y: facing = actor yaw + 90
    f = math.radians(actor_yaw + 90.0)
    return V(math.cos(f), math.sin(f), 0.0)


def section(label, mus, bpm, first, start, loop_s, loop_e, pattern, color, banner="", chain=False, end_hp=0.0, goal=100.0,
            flag_done="", lights=(), vol=0.8):
    s = unreal.BBFightSection()
    s.set_editor_property("label", label)
    s.set_editor_property("music", mus)
    s.set_editor_property("music_volume", vol)
    s.set_editor_property("bpm", bpm)
    s.set_editor_property("first_beat", first)
    s.set_editor_property("music_start", start)
    s.set_editor_property("loop_start", loop_s)
    s.set_editor_property("loop_end", loop_e)
    s.set_editor_property("pattern", pattern)
    s.set_editor_property("chain", chain)
    s.set_editor_property("end_health_fraction", end_hp)
    s.set_editor_property("goal", goal)
    s.set_editor_property("color", color)
    s.set_editor_property("banner", banner)
    if flag_done:
        s.set_editor_property("flag_on_done", flag_done)
    s.set_editor_property("lights", [find(l) for l in lights])
    return s


# Leon's moves (contact times measured on the retargeted anims).
LEON = dict(
    player_combo=[anim("MM_Attack_01_Mixamo"), anim("MM_Attack_02_Mixamo"), anim("MM_Attack_03_Mixamo")],
    player_combo_hit=[0.50, 0.467, 0.767],
    player_dash=anim("MM_Dash_Mixamo"),
    player_hurt=anim("Paired_PushShove_Vic_Mixamo"), player_hurt_start=0.28,  # MM_HitReact_* retargets have T-pose arms
    player_skill_q=anim("H2H_PunchCombo03_Mixamo"), player_skill_q_hit=0.733,
    player_skill_e=anim("H2H_Kick02_Mixamo"), player_skill_e_hit=0.9,
    player_stance=anim("H2H_Idle_Mixamo"),
    player_counter=anim("Mma_Kick"), player_counter_hit=0.967,   # echo counter (2026-12-05)
)

les.set_current_level_by_name("L_E_Backstage")

# ======================= Kane =======================
kane = find("Kane_StandIn")
tp_k = find("TP_KaneFight")
tp_l = find("TP_LionFight")
kl = tp_k.get_actor_location()
ll = tp_l.get_actor_location()
floor_k = kl.z
center = V((kl.x + ll.x) / 2, (kl.y + ll.y) / 2, floor_k)
f = facing(tp_k.get_actor_rotation().yaw)
right = V(-f.y, f.x, 0)
head_k = V(kl.x, kl.y, floor_k + 158)
cams_k = [
    look_cam("Cam_KaneIntro_Face", head_k + f * 210 + right * 70 + V(0, 0, 14), head_k, 34.0),
    look_cam("Cam_KaneIntro_OverShoulder", V(kl.x, kl.y, floor_k) - f * 110 - right * 60 + V(0, 0, 175), V(ll.x, ll.y, floor_k + 120), 42.0),
]
d = V(kl.x - ll.x, kl.y - ll.y, 0)
dn = d * (1.0 / max(1.0, math.hypot(d.x, d.y)))
perp = V(-dn.y, dn.x, 0)
side = center + perp * 470 + V(0, 0, 120)
cams_k.append(look_cam("Cam_KaneIntro_Wide", side, center + V(0, 0, 105), 55.0))

fk = spawn(unreal.BBBeatFight, "Fight_Kane", center)
fk.set_editor_property("start_flag", "kane_fight_start")
fk.set_editor_property("done_flags", ["kane_defeated"])
fk.set_editor_property("objective", "케인을 제압하세요   —   박자에 맞춰 공격, 빨간 표시는 피하기")
fk.set_editor_property("mode", unreal.BBFightMode.DAMAGE)
red = unreal.LinearColor(1.0, 0.16, 0.08, 1)
orange = unreal.LinearColor(1.0, 0.45, 0.05, 1)
spill = ["BBL_02Kane_redrig_spill", "BBL_02Kane_redrig_spill.001", "BBL_02Kane_redrig_spill.002"]
fk.set_editor_property("sections", [
    # Bet You Can (118 BPM): readable 1-2 patterns. Loop 16..72 bars.
    section("1절  ·  Bet You Can", music("SW_BetYouCan_v2"), 118.0, 0.184, 0.184, 0.184 + 16 * 4 * 60 / 118.0, 0.184 + 72 * 4 * 60 / 118.0,
            [FM.STRIKE, FM.DOUBLE, FM.STRIKE, FM.SHOCKWAVE], red, end_hp=0.5, lights=spill, vol=0.8),
    # Cyborg Ninja (160 BPM), phase 2 at half health: faster song, chained moves, half-beat rush.
    section("2절  ·  Cyborg Ninja", music("SW_CyborgNinja"), 160.0, 1.166, 1.166, 1.166 + 16 * 1.5, 1.166 + 112 * 1.5,
            [FM.RUSH, FM.STRIKE, FM.DOUBLE, FM.SHOCKWAVE, FM.STRIKE, FM.RUSH], orange, banner="PHASE 2", chain=True, end_hp=0.0,
            lights=spill, vol=0.78),
])
fk.set_editor_property("opponent", kane)
fk.set_editor_property("opponent_name", "케인")
fk.set_editor_property("opponent_title", "ECHO 드러머")
fk.set_editor_property("opponent_card_name", "KANE")
fk.set_editor_property("opponent_health", 2500.0)
fk.set_editor_property("opponent_start", tp_k)
fk.set_editor_property("player_start", tp_l)
fk.set_editor_property("arena_radius", 520.0)
fk.set_editor_property("opponent_color", red)
fk.set_editor_property("intro_shots", cams_k)
fk.set_editor_property("intro_shot_beats", 4)
fk.set_editor_property("count_label", "케인의 카운트")
fk.set_editor_property("go_text", "BREAK!")
fk.set_editor_property("beat_label", "케인의 리듬")
fk.set_editor_property("arena_lights", [find(l) for l in spill])
fk.set_editor_property("light_pulse", 0.75)
for k, v in LEON.items():
    fk.set_editor_property(k, v)
fk.set_editor_property("opponent_idle", anim("H2H_Idle_Mixamo"))
fk.set_editor_property("opponent_taunt", anim("TalkGesture_Dramatic02_Mixamo"))
fk.set_editor_property("opponent_strike", anim("Mma_Kick"))
fk.set_editor_property("opponent_strike_hit", 0.967)
fk.set_editor_property("opponent_strike2", anim("MM_Attack_01_Mixamo"))
fk.set_editor_property("opponent_strike2_hit", 0.5)
fk.set_editor_property("opponent_slam", anim("MM_ChargedAttack_Mixamo"))
fk.set_editor_property("opponent_slam_hit", 1.2)
fk.set_editor_property("opponent_defeat", anim("Paired_PushShove_Vic_Mixamo"))
fk.set_editor_property("opponent_defeat_start", 0.25)

# Old Kane fight: action keeps its lines / moves / lights, no music or kick loop; old spot off.
push = find("Act_KanePush")
push.set_editor_property("music", None)
push.set_editor_property("music_bpm", 0.0)
push.set_editor_property("actor_anim", anim("H2H_Idle_Mixamo"))
push.set_editor_property("actor_anim_beats", 0.0)
push.set_editor_property("actor_anim_loop", True)

# ======================= Eve =======================
eve = find("Eve_StandIn")
tp_e = find("TP_EveDuel")
tp_r = find("TP_RionDuel")
el = tp_e.get_actor_location()
rl = tp_r.get_actor_location()
floor_e = el.z
center_e = V((el.x + rl.x) / 2, (el.y + rl.y) / 2, floor_e)
fe_dir = facing(tp_e.get_actor_rotation().yaw)
right_e = V(-fe_dir.y, fe_dir.x, 0)
head_e = V(el.x, el.y, floor_e + 150)
cams_e = [
    look_cam("Cam_EveIntro_Face", head_e + fe_dir * 200 - right_e * 60 + V(0, 0, 10), head_e, 34.0),
    look_cam("Cam_EveIntro_Stage", V(center_e.x - 900, center_e.y - 60, floor_e + 300), center_e + V(0, 0, 110), 50.0),
]
de = V(el.x - rl.x, el.y - rl.y, 0)
den = de * (1.0 / max(1.0, math.hypot(de.x, de.y)))
cams_e.append(look_cam("Cam_EveIntro_OverLeon", V(rl.x, rl.y, floor_e) - den * 160 + V(-den.y, den.x, 0) * 55 + V(0, 0, 185),
                       V(el.x, el.y, floor_e + 120), 40.0))

blue = unreal.LinearColor(0.15, 0.55, 1.0, 1)
violet = unreal.LinearColor(0.7, 0.25, 1.0, 1)
# 2026-12-05: after this script run eve_rehearsal_fix and eve_music_shinytech (Eve's song is now Shiny Tech, 138 BPM).
# 2026-12-06: then final_showfight (the 2-on-1 finale, Fight_Final is a copy of Fight_Eve).
EDM = music("SW_EDMDetectionMode")
LOOP = 24 * 4 * 60 / 128.0   # 24 bars = 45 s
fe = spawn(unreal.BBBeatFight, "Fight_Eve", center_e)
fe.set_editor_property("start_flag", "eve_s1")
fe.set_editor_property("done_flags", ["eve_s3_done"])
fe.set_editor_property("mode", unreal.BBFightMode.RESTORE)
fe.set_editor_property("sections", [
    section("기록 복원 1 / 3  ·  파랑", EDM, 128.0, 1.446, 14.57, 14.57, 14.57 + LOOP, [FM.STRIKE, FM.STRIKE, FM.DOUBLE], blue,
            goal=100.0, flag_done="eve_s1_done", lights=["StageWash_Blue"]),
    # 2026-12-05: patterns exactly as in the flow (section 2 E1-S1-E3-S2, section 3 E2-S1-E3-E1-S2), no chaining.
    section("기록 복원 2 / 3  ·  빨강", EDM, 128.0, 1.446, 134.57, 134.57, 134.57 + LOOP, [FM.STRIKE, FM.SHOCKWAVE, FM.TELEPORT, FM.ZONE], red,
            banner="회피 구간", goal=120.0, flag_done="eve_s2_done", lights=["StageWash_Red"]),
    section("기록 복원 3 / 3  ·  보라", EDM, 128.0, 1.446, 209.57, 209.57, 209.57 + LOOP,
            [FM.DOUBLE, FM.SHOCKWAVE, FM.TELEPORT, FM.STRIKE, FM.ZONE], violet, banner="마지막 구간", chain=False, goal=150.0,
            lights=["StageWash_Violet", "StageWash_Blue"]),
])
# eve_rehearsal_fix (2026-12-05) sets the rest: drum layer, extra gap, zone radius, receive motion, go text.
fe.set_editor_property("opponent", eve)
fe.set_editor_property("opponent_name", "이브")
fe.set_editor_property("opponent_title", "ECHO 보컬  ·  그날의 상대역")
fe.set_editor_property("opponent_card_name", "EVE")
fe.set_editor_property("opponent_start", tp_e)
fe.set_editor_property("player_start", tp_r)
fe.set_editor_property("arena_radius", 560.0)
fe.set_editor_property("opponent_color", violet)
fe.set_editor_property("intro_shots", cams_e)
fe.set_editor_property("intro_shot_beats", 4)
fe.set_editor_property("count_label", "케인의 스틱")
fe.set_editor_property("go_text", "BREAK!")
fe.set_editor_property("beat_label", "케인의 드럼")
fe.set_editor_property("arena_lights", [find("StageWash_Blue")])
fe.set_editor_property("light_pulse", 0.7)
fe.set_editor_property("strike_damage", 10.0)
for k, v in LEON.items():
    fe.set_editor_property(k, v)
fe.set_editor_property("opponent_idle", anim("H2H_Idle_Mixamo"))
fe.set_editor_property("opponent_taunt", anim("TalkGesture_Dramatic01_Mixamo"))
fe.set_editor_property("opponent_strike", anim("MM_Attack_02_Mixamo"))
fe.set_editor_property("opponent_strike_hit", 0.467)
fe.set_editor_property("opponent_strike2", anim("H2H_Kick01_Mixamo"))
fe.set_editor_property("opponent_strike2_hit", 0.833)
fe.set_editor_property("opponent_slam", anim("MM_ChargedAttack_Mixamo"))
fe.set_editor_property("opponent_slam_hit", 1.2)
fe.set_editor_property("opponent_defeat", anim("MM_Idle_Mixamo"))

for lab in ("Act_EveS1", "Act_EveS2", "Act_EveS3"):
    a = find(lab)
    a.set_editor_property("music", None)
    a.set_editor_property("music_bpm", 0.0)
    a.set_editor_property("anim_actor", None)
    a.set_editor_property("actor_anim", None)

for lab in ("Spot_KaneFight", "Spot_EveFight1", "Spot_EveFight2", "Spot_EveFight3"):
    s = find(lab)
    s.set_editor_property("required_flags", ["beatfight_replaced_never"])
    s.set_editor_property("hide_until_required", True)

les.save_all_dirty_levels()
print("FIGHT4 placed", [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER])
# [AI] 끝
