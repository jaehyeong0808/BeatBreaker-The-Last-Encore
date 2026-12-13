# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# BeatBreaker practice-robot rehearsal (2026-12-05), 흐름 5 전투 튜토리얼, as a real ABBBeatFight in tutorial mode.
# Re-runnable: deletes the "Fight5" outliner folder in L_E_Backstage and builds it again; edits the story spots in place.
#  - Robot: UE5 mannequin SKM_Manny_Simple (own anims: MM_Idle, MM_ChargedAttack = 내려치기, MM_Death_Front_01).
#    The blocky robot in the practice area is part of the merged layout mesh (BB_02 Fittings) and stays as decoration.
#  - Music (v2): Raving Energy (faster) 134 BPM (first beat 0.047 s), loop bars 8..128. Was MTA 95 BPM.
#  - Spot_RehearsalRobot now only starts it (flag rehearsal_fight); the fight sets rehearsal_done when the robot is down;
#    Act_RehearsalDone plays the closing lines.
#  - Also gives Kane / Eve fights the echo counter anim (Mma_Kick).
import unreal, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
V = unreal.Vector
R = lambda yaw=0.0: unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)
FOLDER = "Fight5"
FLOOR = 117.0

les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

_anims = {}
for root in ("/Game/BeatBreaker/Characters", "/Game/Characters/Mannequins/Anims"):
    for p in eal.list_assets(root, recursive=True, include_folder=False):
        _anims.setdefault(p.split(".")[-1], p)


def anim(name):
    return unreal.load_asset(_anims[name])


def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def line(speaker, text, style):
    l = unreal.BBLine()
    l.set_editor_property("speaker", speaker)
    l.set_editor_property("text", text)
    l.set_editor_property("style", style)
    return l


S = unreal.BBLineStyle
CENTER = V(11800, -2080, FLOOR)
ROBOT = V(11930, -2050, FLOOR)
LEON = V(11650, -2120, FLOOR)
to_leon = math.degrees(math.atan2(LEON.y - ROBOT.y, LEON.x - ROBOT.x))
to_robot = math.degrees(math.atan2(ROBOT.y - LEON.y, ROBOT.x - LEON.x))

# Robot (mannequin faces +Y like the stand-ins: actor yaw = facing - 90). Stopped until the fight starts.
robot = spawn(unreal.SkeletalMeshActor, "PracticeRobot", ROBOT, R(to_leon - 90.0))
sk = robot.skeletal_mesh_component
sk.set_skeletal_mesh_asset(unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"))
sk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
data = sk.get_editor_property("animation_data")
data.set_editor_property("anim_to_play", anim("MM_Idle"))
data.set_editor_property("saved_playing", False)
data.set_editor_property("saved_position", 0.4)
sk.set_editor_property("animation_data", data)
sk.set_collision_profile_name("NoCollision")

tp_r = spawn(unreal.TargetPoint, "TP_RobotFight", ROBOT, R(to_leon - 90.0))
tp_l = spawn(unreal.TargetPoint, "TP_LeonRehearsal", LEON, R(to_robot))

# 2026-12-05 v2: MTA (95 BPM) had an off-beat almost as loud as the beat - hard to learn the beat on.
# Raving Energy (faster): 134.00 BPM, kick on every beat, first beat 0.047 s (measured with beat_scan / beat_bars).
music = unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_RavingEnergyFaster")
BAR = 4 * 60 / 134.0
FIRST = 0.047
sec = unreal.BBFightSection()
sec.set_editor_property("label", "ECHO 리허설  ·  Raving Energy")
sec.set_editor_property("music", music)
sec.set_editor_property("music_volume", 0.7)
sec.set_editor_property("bpm", 134.0)
sec.set_editor_property("first_beat", FIRST)
sec.set_editor_property("music_start", FIRST)
sec.set_editor_property("loop_start", FIRST + 8 * BAR)
sec.set_editor_property("loop_end", FIRST + 128 * BAR)
sec.set_editor_property("pattern", [unreal.BBFightMove.STRIKE])
sec.set_editor_property("end_health_fraction", 0.0)
sec.set_editor_property("color", unreal.LinearColor(0.15, 0.55, 1.0, 1))
lights = [acts[l] for l in ("BBL_01Training_bluerig_spill", "BBL_01Training_bluerig_spill.001") if l in acts]
sec.set_editor_property("lights", lights)

f = spawn(unreal.BBBeatFight, "Fight_Rehearsal", CENTER)
f.set_editor_property("start_flag", "rehearsal_fight")
f.set_editor_property("done_flags", ["rehearsal_done"])
f.set_editor_property("objective", "연습 로봇과 리허설   —   카드의 안내를 따라 해 보세요")
f.set_editor_property("mode", unreal.BBFightMode.DAMAGE)
f.set_editor_property("sections", [sec])
f.set_editor_property("opponent", robot)
f.set_editor_property("opponent_name", "연습 로봇")
f.set_editor_property("opponent_title", "ECHO 리허설 모드")
f.set_editor_property("opponent_card_name", "PRACTICE")
f.set_editor_property("opponent_health", 400.0)
f.set_editor_property("strike_damage", 8.0)
f.set_editor_property("opponent_reach", 210.0)
f.set_editor_property("opponent_speed", 300.0)
f.set_editor_property("opponent_start", tp_r)
f.set_editor_property("player_start", tp_l)
f.set_editor_property("arena_radius", 320.0)
f.set_editor_property("opponent_color", unreal.LinearColor(0.15, 0.55, 1.0, 1))
f.set_editor_property("count_label", "ECHO 리허설")
f.set_editor_property("go_text", "START")
f.set_editor_property("beat_label", "Raving Energy  134 BPM")
f.set_editor_property("arena_lights", lights)
f.set_editor_property("light_pulse", 0.6)
LEON_ANIMS = dict(
    player_combo=[anim("MM_Attack_01_Mixamo"), anim("MM_Attack_02_Mixamo"), anim("MM_Attack_03_Mixamo")],
    player_combo_hit=[0.50, 0.467, 0.767],
    player_dash=anim("MM_Dash_Mixamo"),
    player_hurt=anim("Paired_PushShove_Vic_Mixamo"), player_hurt_start=0.28,
    player_skill_q=anim("H2H_PunchCombo03_Mixamo"), player_skill_q_hit=0.733,
    player_skill_e=anim("H2H_Kick02_Mixamo"), player_skill_e_hit=0.9,
    player_stance=anim("H2H_Idle_Mixamo"),
    player_counter=anim("Mma_Kick"), player_counter_hit=0.967,
)
for k, v in LEON_ANIMS.items():
    f.set_editor_property(k, v)
f.set_editor_property("opponent_idle", anim("MM_Idle"))
f.set_editor_property("opponent_strike", anim("MM_ChargedAttack"))
f.set_editor_property("opponent_strike_hit", 1.2)
f.set_editor_property("opponent_strike2", anim("MM_ChargedAttack"))
f.set_editor_property("opponent_strike2_hit", 1.2)
f.set_editor_property("opponent_slam", anim("MM_ChargedAttack"))
f.set_editor_property("opponent_slam_hit", 1.2)
f.set_editor_property("opponent_defeat", anim("MM_Death_Front_01"))
f.set_editor_property("tutorial", True)
f.set_editor_property("tutorial_echo_hit", 3)
f.set_editor_property("tutorial_health_floor", 0.5)   # v2: the last step (everything mixed) gets half the robot to knock down
f.set_editor_property("tutorial_echo_lines", [
    line("???", "리온…", S.PAST_RECORD),
    line("", "동작 신호 일치 — 음성 기록 일부 복원", S.SYSTEM),
    line("리온", "방금 내 움직임에 반응한 거야?", S.PRESENT),
])

# Story: the robot spot only starts the rehearsal now.
spot = acts["Spot_RehearsalRobot"]
spot.set_editor_property("prompt_text", "연습 로봇 기동")
spot.set_editor_property("lines", [line("", "ECHO 리허설 모드 — 연습 로봇 기동", S.SYSTEM)])
spot.set_editor_property("flags_to_set", ["rehearsal_fight"])
spot.set_editor_property("objective", "")

done = spawn(unreal.BBFlagAction, "Act_RehearsalDone", CENTER + V(0, 0, 300))
done.set_editor_property("trigger_flag", "rehearsal_done")
done.set_editor_property("delay", 0.4)
done.set_editor_property("lock_player", False)
done.set_editor_property("lines", [
    line("", "리허설 완료  ·  보조 전원 복구 완료", S.SYSTEM),
    line("", "음성 기록 일부 복원 완료", S.SYSTEM),
    line("ECHO 시스템", "복원된 기록을 확인하세요.", S.MACHINE),
])
done.set_editor_property("objective", "제어 장치에서 복원된 기록을 확인하세요")

# Kane / Eve: echo counter anim.
for lab in ("Fight_Kane", "Fight_Eve"):
    if lab in acts:
        acts[lab].set_editor_property("player_counter", anim("Mma_Kick"))
        acts[lab].set_editor_property("player_counter_hit", 0.967)

les.save_all_dirty_levels()
print("REHEARSAL placed", [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER])
# [AI] 끝
