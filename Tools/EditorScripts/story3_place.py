# BeatBreaker story stage 3 (flow scenes 9-10): reunion with Eve -> final rehearsal (Eve fight placeholder, 3 sections)
# -> full accident record -> reconciliation -> final performance -> epilogue, credits -> back to the start.
# Re-runnable: deletes the "Story3" outliner folder (L_E_Backstage, L_CD_Hall) and builds it again.
# Needs the story2 placement first (Kane_StandIn, StageWash_*, HallGuide_*). Run this again whenever story2 is re-run.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
FOLDER = "Story3"
V = unreal.Vector
R = lambda yaw=0.0, pitch=0.0: unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
def find(label):
    a = acts.get(label)
    if not a:
        raise RuntimeError("missing actor " + label)
    return a

# ---------- assets ----------
def ensure_mi(name, color):
    path = "/Game/BeatBreaker/Story/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mi = unreal.load_asset(path)
    else:
        mi = at.create_asset(name, "/Game/BeatBreaker/Story", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        unreal.MaterialEditingLibrary.set_material_instance_parent(mi, unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", color)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi

def ensure_music(name, wav):
    path = "/Game/BeatBreaker/Audio/Music/" + name
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", wav)
        t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Music")
        t.set_editor_property("destination_name", name)
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", True)
        at.import_asset_tasks([t])
    return unreal.load_asset(path)

MI_EVE = ensure_mi("MI_BB_EveStandIn", unreal.LinearColor(0.075, 0.04, 0.11, 1.0))
MI_BLACK = ensure_mi("MI_BB_ScreenOff", unreal.LinearColor(0.004, 0.004, 0.006, 1.0))
EDM = ensure_music("SW_EDMDetectionMode", r"D:\Work\Asset_Test\Tools\Music_wav\EDMDetectionMode.wav")
print("music:", EDM)

# Song positions (EDM Detection Mode, 128 BPM, measured on the MP3; see flow file <음악 (확정)>)
SEC1, SEC2, SEC3 = 14.57, 134.57, 209.57      # Eve fight sections (24 bars = 45 s each)
FINALE = 331.44                               # final performance 5:31.44 - 6:01.44

# ---------- helpers ----------
def L(speaker, text, style="PRESENT", tag="", d=0.0):
    return unreal.BBLine(speaker=speaker, text=text, style=getattr(unreal.BBLineStyle, style), tag=tag, duration=d)
S = lambda text, d=0.0: L("", text, "SYSTEM", d=d)

def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

def setp(a, **kw):
    for k, v in kw.items():
        a.set_editor_property(k, v)
    return a

def tp(label, loc, face_yaw, mannequin=False):
    # Mannequin meshes face +Y, so their actor yaw is the facing yaw - 90.
    return spawn(unreal.TargetPoint, label, loc, R(face_yaw - 90 if mannequin else face_yaw))

def spot_light(label, loc, rgb, cd, radius, cone):
    a = spawn(unreal.SpotLight, label, loc, R(0, -90))
    lc = a.get_component_by_class(unreal.SpotLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    lc.set_editor_property("outer_cone_angle", cone)
    lc.set_editor_property("inner_cone_angle", cone * 0.6)
    return a

def action(label, loc, **kw):
    return setp(spawn(unreal.BBFlagAction, label, loc), **kw)

def trigger(label, loc, extent, **kw):
    return setp(spawn(unreal.BBStoryTrigger, label, loc), trigger_extent=extent, **kw)

def spot(label, loc, extent, **kw):
    return setp(spawn(unreal.BBInteractSpot, label, loc), trigger_extent=extent, **kw)

def standin(label, mesh_path, mi, loc, face_yaw):
    a = spawn(unreal.SkeletalMeshActor, label, loc, R(face_yaw - 90))
    c = a.get_component_by_class(unreal.SkeletalMeshComponent)
    c.set_skinned_asset_and_update(unreal.load_asset(mesh_path))
    for i in range(c.get_num_materials()):
        c.set_material(i, mi)
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    pd = unreal.SingleAnimationPlayData()
    pd.set_editor_property("anim_to_play", unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle"))
    pd.set_editor_property("saved_looping", True)
    pd.set_editor_property("saved_playing", True)
    c.set_editor_property("animation_data", pd)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return a

# =====================================================================
# L_E_Backstage — stage
# =====================================================================
les.set_current_level_by_name("L_E_Backstage")
kane = find("Kane_StandIn")
wash_b, wash_r, wash_v = find("StageWash_Blue"), find("StageWash_Red"), find("StageWash_Violet")

# Stage layout (measured): drums on -Y (y -700..-300), Eve's keyboard on +Y (x 8640-8700, y 400-500),
# start device at (8820, 0), LED screen face at x 8952 (y -650..650, z 170..770).
eve = standin("Eve_StandIn", "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple", MI_EVE, V(8560, 450, 90), 0)
tp_eve_work = tp("TP_EveWork", V(8560, 450, 90), 0, True)          # at the keyboard, back to Rion
tp_eve_face = tp("TP_EveFace", V(8560, 450, 90), 262, True)        # looks up at Rion
tp_eve_duel = tp("TP_EveDuel", V(8600, 260, 90), 251, True)        # rehearsal start position, facing Rion
tp_eve_keys = tp("TP_EveKeys", V(8560, 450, 90), 180, True)        # final performance, facing the hall
tp_kane_drums = tp("TP_KaneDrums", V(8520, -520, 90), 90, True)
tp_kane_near = tp("TP_KaneNear", V(8310, -60, 90), 311, True)     # beside Rion (camera-right), not between camera and Rion
tp_rion_reunion = tp("TP_RionReunion", V(8470, -150, 190), 95)
tp_rion_duel = tp("TP_RionDuel", V(8430, -200, 190), 90)
tp_rion_final = tp("TP_RionFinal", V(8480, 0, 190), 180)

eve_work = spot_light("EveWorkLight", V(8580, 450, 520), (150, 60, 255), 45.0, 800, 40.0)
rion_spot = spot_light("RionSpot_Blue", V(8430, -200, 800), (40, 110, 255), 220.0, 1300, 20.0)

# Screen is off until the rehearsal starts (flow 9: "LAST ENCORE — REHEARSAL" appears then).
cover = spawn(unreal.StaticMeshActor, "StageScreen_Cover", V(8946, 0, 470))
smc = cover.static_mesh_component
smc.set_mobility(unreal.ComponentMobility.MOVABLE)
smc.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
smc.set_material(0, MI_BLACK)
smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
cover.set_actor_scale3d(V(0.02, 13.4, 6.3))

# Kane and Eve are on stage by the time the hall lights come on.
action("Act_StageCast", V(8545, 0, 1100),
       trigger_flag="shortcut_lights",
       show_actors=[eve, kane], move_actor=kane, move_target=tp_kane_drums,
       lights_on=[eve_work], light_fade_time=1.0)

# ---------------- 9. Reunion ----------------
trigger("Trig_StageCenter", V(8550, 0, 190), V(230, 330, 140),
        required_flags=["livelink_done"], flags_to_set=["stage_center_reached"])

action("Act_Reunion1", V(8470, -150, 400),
       trigger_flag="stage_center_reached", player_target=tp_rion_reunion, clear_objective=True,
       lines=[S("(무대 반대편, 보라색 작업등 아래에서 이브가 장비를 정리하고 있다)"),
              S("(발소리를 들은 이브가 손을 멈추고 고개를 든다)")],
       flags_to_set=["reunion_a"])

action("Act_Reunion2", V(8560, 450, 400),
       trigger_flag="reunion_a", move_actor=eve, move_target=tp_eve_face,
       lines=[S("(두 사람은 곧바로 다가가지 않고, 잠시 서로를 바라본다)", 2.5),
              L("리온", "살아 있었으면… 왜 연락하지 않았어?"),
              S("(이브가 잠시 시선을 내린다)"),
              L("이브", "처음에는 무슨 말을 해야 할지 몰랐어. 내가 만든 시스템에서 사고가 났고, 너희까지 그렇게 됐으니까."),
              S("(리온이 한 걸음 다가간다)"),
              L("리온", "우린 네가 어떻게 됐는지도 몰랐어."),
              L("이브", "알아. 미안해. 기록을 찾아서 설명하면 될 거라고 생각했어. 그런데 시간이 지날수록 더 연락하기 어려워졌어."),
              L("이브", "증거를 거의 다 찾았을 때… 이번에는 숨지 말자고 생각했어. 그래서 너희를 불렀어."),
              L("리온", "메시지 하나로 다 괜찮아지는 건 아니야."),
              S("(이브가 고개를 끄덕인다)"),
              L("이브", "그렇게 생각하지 않아. 그래도 이번에는 직접 말하고 싶었어.")],
       flags_to_set=["reunion_b"])

action("Act_Reunion3", V(8420, -330, 400),
       trigger_flag="reunion_b", move_actor=kane, move_target=tp_kane_near,
       lines=[S("(케인이 드럼 장비 쪽에서 다가온다. 이브가 살아 있다는 것을 확인하듯 잠시 바라본다)"),
              L("케인", "왜 연락하지 않았는지는 나중에 더 얘기하자. 먼저 남은 기록부터 확인하자."),
              L("LAST ENCORE — 사고 기록 복원 현황",
                "21:42 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 21:49\n■■■■■■□□□■■■■□□□□□■■□□□□□□\n\n■  복구된 구간 (파랑)          □  복원되지 않은 구간 (회색)",
                "RECORD", "중앙 모니터  ·  사고 당시 공연 타임라인", d=-1),
              L("이브", "운영 서버에서 안전 제한을 해제한 것도, 리온이 대피로를 연 것도 확인됐어. 하지만 누가 왜 승인했는지, 마지막에 무슨 일이 있었는지는 아직 확인하지 못했어."),
              L("리온", "남은 건 어떻게 확인하는데?"),
              S("(이브가 모니터에 분리된 소리와 동작, 무대 장치의 신호를 띄운다)"),
              L("이브", "마지막 공연을 다시 해서 기준을 만드는 거야. 그걸 사고 당시 남은 기록과 비교하면 순서를 맞출 수 있어."),
              L("케인", "내가 박자를 잡고, 리온이 동작을 재현하면?"),
              L("이브", "응. 그날처럼 내가 상대역을 맡을게. 무대 장치도 내가 움직이고."),
              L("리온", "그날처럼 또 고장 나면?"),
              L("리허설 모드",
                "운영 서버 연결 ················ 차단\n안전 제한 ························· 유지\n무대 장치 ························· 연습용 신호만 재현\n비상 정지 ························· 대기",
                "RECORD", "중앙 모니터  ·  공연 시스템 안전 상태", d=-1),
              L("이브", "위험한 장치는 잠갔어. 필요한 신호만 연습용으로 재현할 거야. 이상이 생기면 바로 멈출 수 있어."),
              S("(케인이 비상 정지 장치를 확인한다)"),
              L("케인", "이번엔 서로 무슨 일이 있는지 말하면서 하자."),
              L("리온", "좋아. 끝까지 확인하자.")],
       flags_to_set=["reunion_done"], objective="준비가 되면 무대 중앙 장치에서 마지막 리허설을 시작하세요")

# Free time: Eve back at her gear, Kane at the drums. Optional short talks.
action("Act_ReunionFree", V(8545, 0, 1150),
       trigger_flag="reunion_done", delay=0.3, move_actor=eve, move_target=tp_eve_work)
action("Act_ReunionFreeKane", V(8520, -520, 400),
       trigger_flag="reunion_done", delay=0.3, move_actor=kane, move_target=tp_kane_drums)

spot("Spot_TalkEve", V(8480, 430, 190), V(140, 150, 130),
     prompt_text="이브와 이야기하기",
     required_flags=["reunion_done"], hide_until_required=True, hide_when_flags=["rehearsal_start"],
     lines=[L("리온", "그날 이후로… 계속 혼자 여기 있었던 거야?"),
            L("이브", "응. 기록을 다 맞추기 전에는 밖에 나갈 수가 없을 것 같았어."),
            L("리온", "이제 혼자 할 필요 없잖아."),
            L("이브", "…응. 고마워.")],
     once=False)
spot("Spot_TalkKane", V(8460, -500, 190), V(140, 150, 130),
     prompt_text="케인과 이야기하기",
     required_flags=["reunion_done"], hide_until_required=True, hide_when_flags=["rehearsal_start"],
     lines=[L("케인", "스틱 잡는 거 3년 만이야. 손이 기억할지 모르겠네."),
            L("리온", "박자는 네가 잡는다며."),
            L("케인", "그래. 넌 그날처럼만 움직여. 나머지는 내가 맞출게.")],
     once=False)

spot("Spot_RehearsalStart", V(8740, 0, 190), V(140, 160, 130),
     prompt_text="마지막 리허설 시작 장치",
     required_flags=["reunion_done"], hide_until_required=True, hide_when_flags=["rehearsal_start"],
     choice_question="마지막 리허설을 시작할까요?", choice_yes="시작", choice_no="아직 준비 중",
     lines=[], flags_to_set=["rehearsal_start"], once=True)

# ---------------- 9 -> 10. Final rehearsal (Eve fight placeholder) ----------------
action("Act_RehearsalStart", V(8430, -200, 1000),
       trigger_flag="rehearsal_start", clear_objective=True,
       player_target=tp_rion_duel, move_actor=eve, move_target=tp_eve_duel,
       hide_actors=[cover],
       lights_off=[wash_r, wash_v, wash_b, eve_work], lights_on=[rion_spot], light_fade_time=1.2,
       lines_delay=1.5,
       lines=[S("(작업등과 객석 조명이 어두워지고, 리온을 비추는 파란 조명이 켜진다)"),
              S("(케인이 드럼 스틱을 든다. 이브가 제어 장치를 켜고 시작 위치에 선다. 리온이 자세를 잡는다)"),
              L("이브", "기록 대조 시작할게. 준비됐어?"),
              L("케인", "박자는 내가 잡을게."),
              L("리온", "시작하자."),
              S("무대 스크린 — LAST ENCORE  /  REHEARSAL      손상된 기록의 마지막 빈 구간"),
              S("공격과 회피로 공연을 이어가세요. 박자에 맞추면 더 정확한 기록을 확보할 수 있습니다."),
              S("(케인이 드럼 스틱을 네 번 맞대며 박자를 센다 — 하나, 둘, 셋, 넷)", 2.0)],
       flags_to_set=["eve_s1"])

def eve_section(n, flag, done, start, color_on, color_off, obj, intro, spot_lines):
    action("Act_EveS%d" % n, V(8600, 260, 1000 + 50 * n),
           trigger_flag=flag, delay=0.3 if n == 1 else 1.0,
           music=EDM, music_start_time=start, music_volume=0.8, music_stop_flag=done,
           lights_on=color_on, lights_off=color_off, light_fade_time=0.6,
           lines=intro, lock_player=False, objective=obj)
    spot("Spot_EveFight%d" % n, V(8520, 30, 190), V(420, 520, 160),
         prompt_text="이브전 %d구간  (전투 개발 중: 구간 완료로 처리)" % n,
         required_flags=[flag], hide_until_required=True, hide_when_flags=[done],
         lines=spot_lines, flags_to_set=[done], once=True)

eve_section(1, "eve_s1", "eve_s1_done", SEC1, [wash_b], [], "기록 복원  1 / 3   —   파랑 · 공격 중심",
            [L("이브", "좋아. 첫 번째 기록이 맞아 들어가고 있어.")],
            [S("[이브전 1구간 자리]  찌르기 · 빠른 2연타   ·   기록 복원 목표 100"),
             L("이브", "좋아. 그 동작이야. 기록이 연결되고 있어.")])
eve_section(2, "eve_s1_done", "eve_s2_done", SEC2, [wash_r], [wash_b], "기록 복원  2 / 3   —   빨강 · 회피 중심",
            [S("(조명이 빨간색으로 바뀌고 케인의 드럼 소리가 강해진다. 바닥에 무대 장치의 공격 범위가 표시된다)"),
             L("케인", "다음 박자에 온다!")],
            [S("[이브전 2구간 자리]  무대 충격파(점프) · 순간 이동 타격 · 구역 표시   ·   목표 120"),
             S("(무대 스크린에 사고 당시, 무너지는 장비를 붙잡고 있는 케인의 모습이 떠오른다)"),
             L("케인", "그때… 넌 저쪽에 있었구나.")])
eve_section(3, "eve_s2_done", "eve_s3_done", SEC3, [wash_v, wash_b], [], "기록 복원  3 / 3   —   보라 · 종합",
            [S("(보라색 조명이 들어오고, 파란색과 빨간색이 함께 켜진다)"),
             L("이브", "거의 다 됐어. 마지막 구간만 이어가면 돼!")],
            [S("[이브전 3구간 자리]  앞의 공격 조합 · 스킬 · 궁극기   ·   목표 150")])

# ---------------- 10. Full accident record ----------------
action("Act_RecordReplay", V(8946, 0, 1000),
       trigger_flag="eve_s3_done", delay=1.5, clear_objective=True,
       lights_off=[wash_r, wash_v, wash_b], light_fade_time=2.0,
       lines=[S("기록 대조 완료", 3.0),
              S("(이브와 무대 장치가 공격을 멈춘다. 무대 스크린에 복원된 사고 기록이 재생된다)"),
              L("21:42   마지막 곡",
                "공연 정상 진행\n\n드럼 ··············· 케인\n격투 안무 ·········· 리온  ·  이브 (상대역)\n객석 ··············· 만석",
                "RECORD", "사고 전체 기록  1 / 4   ·   공연 기록", d=-1),
              L("운영 책임자", "마지막 곡이야. 무대 효과 출력 더 올려.", "PAST_RECORD", "복원된 운영 통신 — 운영 책임자"),
              L("ECHO 시스템", "경고. 허용 출력 초과.", "MACHINE", "사고 당일 시스템 기록"),
              L("운영 책임자", "경고는 무시해. 안전 제한 해제 — 승인.", "PAST_RECORD", "복원된 운영 통신 — 운영 책임자"),
              L("안전 제한 해제 승인",
                "승인자 ··············· 공연장 운영 책임자\n명령 시각 ············ 21:47:02\n승인 직전 경고 ······· 허용 출력 초과 (3회)\n무대 장치 출력 ······· 112% → 168% → 241%",
                "RECORD", "사고 전체 기록  2 / 4   ·   운영 서버", d=-1),
              L("21:47 — 21:48",
                "경고등 점등 · 관객 혼란\n리온 ··· 공연 중단 → 제어 장치로 → 비상 출입문 잠김 확인 → 출입문 개방 → 무대 전원 차단\n이브 ··· 제어실로 달려가 관객 대피 방송\n케인 ··· 쓰러지는 장비가 대피로를 막지 않도록 버팀",
                "RECORD", "사고 전체 기록  3 / 4   ·   공연자 동작 기록", d=-1),
              S("(정지 그림 — 무너지는 장비 곁에서 외치는 케인, 제어판 앞의 리온)", 3.5),
              S("(세 사람은 각자의 자리에서 사람들을 구하려 했지만, 서로의 행동 전체를 보지 못했다)"),
              L("공개 자료와 원본 비교",
                "사고 이후 운영 측이 공개한 자료\n    안전 제한 해제 승인 ········ 삭제됨\n    허용 출력 초과 경고 ········ 삭제됨\n    리온 제어 장치 접속 ········ 남겨 둠\n\n→ 운영 측의 무리한 출력 지시가 사고를 일으켰다\n→ 책임을 숨기는 과정에서 리온에게 의혹이 쏠렸다",
                "RECORD", "사고 전체 기록  4 / 4   ·   은폐", d=-1)],
       flags_to_set=["record_played"])

action("Act_RecordBlackout", V(8946, 0, 1050),
       trigger_flag="record_played", screen_fade=unreal.BBScreenFade.TO_BLACK, fade_time=1.5,
       lines_delay=2.5, flags_to_set=["record_back"])

action("Act_Reconcile", V(8420, -330, 1000),
       trigger_flag="record_back", screen_fade=unreal.BBScreenFade.FROM_BLACK, fade_time=2.0,
       move_actor=kane, move_target=tp_kane_near,
       lines_delay=1.0,
       lines=[S("(음악이 멈추고, 세 사람이 숨을 고르는 소리만 들린다)"),
              S("(케인이 드럼 자리에서 내려와 리온 앞에 선다)"),
              L("케인", "넌 도망친 게 아니었네."),
              L("리온", "너희를 두고 갈 생각은 없었어."),
              S("(케인이 고개를 숙인다)"),
              L("케인", "확인하지도 않고 널 탓했어. 미안하다."),
              S("……", 2.0),
              L("리온", "이제 알았으니까 됐어. 나도… 그날 내가 뭘 했는지 알게 됐고."),
              L("ECHO 시스템", "복구 기록 저장 완료.", "MACHINE"),
              L("이브", "연락하지 않은 것도, 혼자 해결하려고 한 것도 미안해. 앞으로는 숨기지 않을게."),
              L("케인", "이번엔 그렇게 하자.")],
       flags_to_set=["melody"])

action("Act_Melody", V(8560, 450, 1000),
       trigger_flag="melody", music=EDM, music_start_time=FINALE, music_volume=0.35, music_stop_flag="final_ready",
       lines=[S("(장비에서 미완성 곡의 마지막 멜로디가 짧게 흘러나온다)", 4.0),
              L("이브", "사고 기록은 여기까지야. 그런데 우리 곡은 아직 안 끝났어."),
              S("(이브가 무대 중앙을 바라본다)"),
              L("이브", "나머지는 우리가 끝내자.")],
       flags_to_set=["final_ready"], objective="무대 중앙에서 마지막 곡을 완성하세요")

# ---------------- 10. Final performance (no fail state) ----------------
# 2026-12-06: the finale is now a 2-on-1 bout (Fight_Final). After this script, run final_showfight: it strips
# Act_Final down, switches Act_FinalKane off and makes Act_FinalEnd wait for final_fight_done.
spot("Spot_FinalStart", V(8480, 0, 190), V(130, 160, 130),
     prompt_text="마지막 연주 시작",
     required_flags=["final_ready"], hide_until_required=True, hide_when_flags=["final_play"],
     lines=[], flags_to_set=["final_play"], once=True)

action("Act_Final", V(8480, 0, 1000),
       trigger_flag="final_play", clear_objective=True,
       player_target=tp_rion_final, move_actor=eve, move_target=tp_eve_keys,
       music=EDM, music_start_time=FINALE, music_volume=0.9,
       lines=[S("(케인이 다시 드럼 앞에 앉고, 이브가 음악 장비를 켠다)", 3.0),
              S("[마지막 연주 자리]  화면 아래 박자 안내에 맞춰 입력 — 놓쳐도 음악은 끝까지 흐른다 (전투 시스템 개발 후)", 6.0)],
       lock_player=False)
action("Act_FinalKane", V(8520, -520, 1000),
       trigger_flag="final_play", move_actor=kane, move_target=tp_kane_drums)
action("Act_FinalLights", V(8545, 0, 1200),
       trigger_flag="final_play", delay=2.0,
       lights_on=[wash_b, wash_r, wash_v], light_fade_time=2.0, light_stagger=9.0)
action("Act_FinalEnd", V(8480, 0, 1050),
       trigger_flag="final_play", delay=30.0,
       lines=[S("(마지막 박자 — 파랑 · 빨강 · 보라 조명이 함께 켜지고, 세 사람의 연주와 동작이 동시에 끝난다)", 4.0),
              S("……", 2.5),
              L("케인", "이제야 끝났네."),
              S("(리온이 무대를 둘러본다)"),
              L("리온", "아니. 다시 시작할 수 있겠지.")],
       flags_to_set=["finale_done"])

# ---------------- Epilogue, credits ----------------
CREDITS = ("음악      Kevin MacLeod (incompetech.com)\n"
           "             \"Exhilarate\"  ·  \"Bet You Can ver 2\"  ·  \"Cyborg Ninja\"\n"
           "             \"Shiny Tech\"  ·  \"Raving Energy (faster)\"\n"
           "             \"Unwritten Return\"  ·  \"Spellbound\"\n"
           "             \"Lightless Dawn\"  ·  \"Dreams Become Real\"\n"
           "             Licensed under Creative Commons: By Attribution 4.0  (편집하여 사용함)\n\n"
           "효과음    Kenney — \"Impact Sounds\" (CC0)\n\n"
           "극장 의자    Theater Chair - Red Plaid — Glowbox3D (CC-BY)\n\n"
           "제작      BeatBreaker 팀")
action("Act_Epilogue", V(8480, 0, 1100),
       trigger_flag="finale_done", screen_fade=unreal.BBScreenFade.TO_BLACK, fade_time=3.0,
       # 2026-12-06: the finished song from the top (Exhilarate), was EDM Detection Mode (music_lastencore_apply)
       music=unreal.load_asset("/Game/BeatBreaker/Audio/Music/SW_Exhilarate"), music_start_time=0.0, music_volume=0.55,
       lines_delay=3.5,
       lines=[L("루미나 일보",
                "ECHO 공연장 사고, 3년 만에 원본 기록 공개\n\"사고 원인은 운영 측의 안전 제한 해제 지시\"\n공연자 리온, 사고 당시 관객 대피를 도운 것으로 확인 — 의혹 해소\n\n공연장 운영 측 안전 관리 위반 · 사고 기록 은폐 조사 착수",
                "RECORD", "얼마 후", d=8.0),
              L("다시, 공연장",
                "리온은 무대의 장비를 옮기고\n케인은 드럼을 손질하고\n이브는 새 공연의 음악을 준비한다",
                "RECORD", "얼마 후", d=6.5),
              L("ECHO — 새 공연 포스터",
                "리온   ·   케인   ·   이브\n\n찢기고 지워졌던 처음의 포스터와 달리, 세 사람의 이름이 모두 선명하게 적혀 있다.\n공연장 안에서 세 사람이 연습하는 소리가 들린다.",
                "RECORD", "공연장 입구", d=8.0),
              L("BeatBreaker", CREDITS, "RECORD", "CREDITS", d=10.0),
              L("플레이해 주셔서 감사합니다", "F / Enter  —  처음 화면으로 돌아가기", "RECORD", "", d=-1)],
       flags_to_set=["ending_done"])

# There is no title map in this project yet: go back to the entrance plaza (new game).
action("Act_BackToStart", V(8480, 0, 1150),
       trigger_flag="ending_done", open_level="L_A_EntrancePlaza", open_level_delay=1.0)

# =====================================================================
# L_CD_Hall — hall guide lights dim for the rehearsal
# =====================================================================
les.set_current_level_by_name("L_CD_Hall")
hall = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("HallGuide_")]
action("Act_HallDim", V(7000, 0, 650),
       trigger_flag="rehearsal_start", lights_off=hall, light_fade_time=1.2)

les.set_current_level_by_name("L_E_Backstage")
les.save_all_dirty_levels()
print("STORY3 placed:", len([a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]), "actors; hall lights:", len(hall))
