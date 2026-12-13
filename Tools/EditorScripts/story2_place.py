# BeatBreaker story stage 2 (flow scenes 6-8): Kane encounter -> Kane fight (placeholder) -> archive records -> Eve live link -> shortcut radio -> stage.
# Re-runnable: deletes everything in the "Story2" outliner folder (L_E_Backstage, L_CD_Hall) and builds it again.
# Kane_StandIn is re-created here, so run the story3 placement script again afterwards (it references Kane).
# (Do not write the script file extension in these comments: remote execution then treats the text as a file path.)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
FOLDER = "Story2"
V = unreal.Vector
R = lambda yaw=0.0, pitch=0.0: unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

def level_of(a):
    return a.get_level().get_outer().get_name()

# ---------- clean ----------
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

MI_KANE = ensure_mi("MI_BB_KaneStandIn", unreal.LinearColor(0.055, 0.045, 0.045, 1.0))  # dark charcoal: red would vanish under the red rig
MI_BLACK = ensure_mi("MI_BB_ScreenOff", unreal.LinearColor(0.004, 0.004, 0.006, 1.0))

MUSIC_PATH = "/Game/BeatBreaker/Audio/Music/SW_BetYouCan_v2"
if not unreal.EditorAssetLibrary.does_asset_exist(MUSIC_PATH):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", r"D:\Work\Asset_Test\Tools\Music_wav\BetYouCan_v2.wav")
    t.set_editor_property("destination_path", "/Game/BeatBreaker/Audio/Music")
    t.set_editor_property("destination_name", "SW_BetYouCan_v2")
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    at.import_asset_tasks([t])
MUSIC_KANE = unreal.load_asset(MUSIC_PATH)
print("music:", MUSIC_KANE)

# ---------- helpers ----------
def L(speaker, text, style="PRESENT", tag="", d=0.0):
    return unreal.BBLine(speaker=speaker, text=text, style=getattr(unreal.BBLineStyle, style), tag=tag, duration=d)

def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a

def setp(a, **kw):
    for k, v in kw.items():
        a.set_editor_property(k, v)  # also runs PostEditChange -> OnConstruction (box extents)
    return a

def tp(label, loc, yaw=0.0):
    return spawn(unreal.TargetPoint, label, loc, R(yaw))

def point_light(label, loc, rgb, cd, radius):
    a = spawn(unreal.PointLight, label, loc)
    lc = a.get_component_by_class(unreal.PointLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    return a

def spot_light(label, loc, rot, rgb, cd, radius, cone):
    a = spawn(unreal.SpotLight, label, loc, rot)
    lc = a.get_component_by_class(unreal.SpotLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", cd)
    lc.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    lc.set_editor_property("attenuation_radius", radius)
    lc.set_editor_property("outer_cone_angle", cone)
    lc.set_editor_property("inner_cone_angle", cone * 0.6)
    return a

def gate(label, loc, yaw, extent, close_flag, open_flag):
    a = spawn(unreal.BBStoryGate, label, loc, R(yaw))
    return setp(a, extent=extent, starts_open=True, close_flag=close_flag, open_flag=open_flag)

def action(label, loc, **kw):
    a = spawn(unreal.BBFlagAction, label, loc)
    return setp(a, **kw)

def trigger(label, loc, extent, **kw):
    a = spawn(unreal.BBStoryTrigger, label, loc)
    return setp(a, trigger_extent=extent, **kw)

def spot(label, loc, extent, **kw):
    a = spawn(unreal.BBInteractSpot, label, loc)
    return setp(a, trigger_extent=extent, **kw)

# =====================================================================
# L_E_Backstage
# =====================================================================
les.set_current_level_by_name("L_E_Backstage")

# 6. Passing through the dark rehearsal room on the way to the archive.
trigger("Trig_SomeoneWasHere", V(9680, -1052, 190), V(110, 170, 130),
        required_flags=["records_heard"],
        lines=[L("리온", "작업등이 켜져 있어… 장비도 새것이고."),
               L("리온", "누군가 계속 여기에 있었어.")])

# Badge reader at the top of the archive stairs: after reading it, Kane shows up.
setp(find("Spot_ArchiveBadge"), flags_to_set=["badge_seen"])

KANE_MESH = unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple")
KANE_ANIM = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle")
kane = spawn(unreal.SkeletalMeshActor, "Kane_StandIn", V(9945, -1150, 90), R(6))
skc = kane.get_component_by_class(unreal.SkeletalMeshComponent)
skc.set_skinned_asset_and_update(KANE_MESH)
for i in range(skc.get_num_materials()):
    skc.set_material(i, MI_KANE)
skc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
pd = unreal.SingleAnimationPlayData()
pd.set_editor_property("anim_to_play", KANE_ANIM)
pd.set_editor_property("saved_looping", True)
pd.set_editor_property("saved_playing", True)
skc.set_editor_property("animation_data", pd)
skc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)  # stand-in must never block the stairs or the archive walkway

# Positions are off the player's line of sight so the third-person camera does not hide Kane behind Rion.
# The mannequin mesh faces +Y, so actor yaw = facing yaw - 90.
tp_kane_intro = tp("TP_KaneIntro", V(9945, -1150, 90), 96 - 90)     # at the foot of the stairs, looking up at Rion
tp_kane_fight = tp("TP_KaneFight", V(10150, -1520, 90), 165 - 90)
tp_lion_fight = tp("TP_LionFight", V(9785, -1400, 190), 0)
tp_kane_archive = tp("TP_KaneArchive", V(9700, 20, 180), 165 - 90)

kane_key = point_light("KaneIntro_Key", V(9930, -1060, 330), (255, 170, 120), 9.0, 520)

action("Act_KaneAppear", V(9900, -980, 300),
       trigger_flag="badge_seen", delay=0.4,
       show_actors=[kane], move_actor=kane, move_target=tp_kane_intro,
       lights_on=[kane_key], light_fade_time=0.4,
       lines=[L("???", "거기서 뭐 하는 거야?"),
              L("", "(돌아보면 — 어두운 리허설장 안에 케인이 서 있다)", "SYSTEM"),
              L("케인", "네가 전원을 켰어?"),
              L("리온", "케인… 너도 여기 있었어?"),
              L("케인", "왜 돌아왔냐고."),
              L("리온", "이브가 연락했어. 여기로 오라고."),
              L("", "(리온이 휴대폰의 메시지를 보여 준다. 케인도 자신의 휴대폰을 꺼낸다 — 같은 메시지다)", "SYSTEM"),
              L("케인", "나도 받았어. 그런데 와 보니까 네가 또 장치를 만지고 있네."),
              L("리온", "안에서 사고 당시 녹음을 찾았어. 기록실에 원본이 있대."),
              L("", "(케인이 기록실 문 앞으로 올라와 길을 막는다)", "SYSTEM"),
              L("케인", "그날도 네가 제어 장치 앞에 있었어. 네가 손댄 다음에 무대가 무너졌고."),
              L("리온", "나도 전부 기억나는 건 아니야. 그래서 확인하려는 거야."),
              L("케인", "난 그날을 한 번도 잊은 적 없어. 그런데 넌 기억이 안 난다는 말뿐이야?"),
              L("", "……", "SYSTEM", d=1.8),
              L("리온", "내 말만 믿으라는 게 아니야. 안에 있는 기록을 같이 보자는 거야."),
              L("케인", "네가 다시 만지게 둘 순 없어. 물러서."),
              L("", "(리온이 케인의 팔을 밀어내는 순간, 케인이 반사적으로 리온을 밀친다)", "SYSTEM")],
       flags_to_set=["kane_push"])

# Kane fight room: shutters, red lights one by one, Kane's rehearsal track.
red = [find("BBL_02Kane_redrig_spill.002"), find("BBL_02Kane_redrig_spill.001"), find("BBL_02Kane_redrig_spill")]
for r in red:
    r.get_component_by_class(unreal.LightComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
gate("Gate_KaneStairs", V(9900, -905, 90), 90, V(12, 88, 150), "kane_push", "kane_defeated")
gate("Gate_KaneSpine", V(9548, -1052, 90), 180, V(12, 124, 160), "kane_push", "kane_defeated")

action("Act_KanePush", V(9900, -1300, 300),
       trigger_flag="kane_push",
       move_actor=kane, move_target=tp_kane_fight, player_target=tp_lion_fight,
       lights_on=red, lights_off=[kane_key], light_fade_time=0.25, light_stagger=0.45,
       music=MUSIC_KANE, music_volume=0.75, music_stop_flag="kane_defeated",
       lines_delay=1.6,
       lines=[L("", "(케인이 출입 제어판을 누른다 — 안전 셔터가 내려온다)", "SYSTEM"),
              L("ECHO 시스템", "움직임 감지. 전투 구역 활성화.", "MACHINE"),
              L("케인", "이번엔 도망가지 마."),
              L("리온", "도망치러 온 거 아니야.")],
       flags_to_set=["kane_fight_start"], objective="케인을 제압하세요")

spot("Spot_KaneFight", V(9950, -1400, 190), V(450, 430, 160),
     prompt_text="케인과 전투  (전투 개발 중: 승리로 처리)",
     required_flags=["kane_fight_start"], hide_until_required=True, hide_when_flags=["kane_defeated"],
     lines=[L("", "[케인전 자리] 근접 공격 · 2연속 휘두르기 · 드럼 충격파(점프로 넘기) · 체력 50%에서 음악 전환", "SYSTEM"),
            L("", "케인 제압", "SYSTEM")],
     flags_to_set=["kane_defeated"], once=True)

action("Act_KaneDefeated", V(10120, -1300, 300),
       trigger_flag="kane_defeated", delay=1.0,
       lines=[L("", "(케인이 지쳐 무릎을 짚는다)", "SYSTEM"),
              L("리온", "연습 구역에서 찾은 기록이야. 들어 봐."),
              L("케인", "리온, 제어 장치에서 손 떼!", "PAST_RECORD"),
              L("이브", "기록실에… 원본이 있어.", "RECENT_MEMO", "최근 음성 메모 — 이브"),
              L("케인", "…이브 목소리야. 그리고 앞의 건 내 목소리고."),
              L("케인", "그때 난 네가 장치를 망가뜨리는 줄 알았어. 그런데 이 소리는… 내가 기억하는 거랑 달라."),
              L("리온", "내 말을 믿지 않아도 돼. 기록은 같이 확인하자."),
              L("", "……", "SYSTEM", d=1.5),
              L("", "(케인이 기록실 출입 단말기에 자신의 출입증을 댄다 — 문이 열린다)", "SYSTEM")],
       flags_to_set=["archive_unlocked"], objective="케인과 함께 사고 기록을 확인하세요")

action("Act_KaneToArchive", V(9640, 150, 400),
       trigger_flag="archive_unlocked", delay=0.3,
       move_actor=kane, move_target=tp_kane_archive)

# 8. Archive.
trigger("Trig_ArchiveEnter", V(9900, -420, 290), V(160, 160, 130),
        required_flags=["archive_unlocked"],
        lines=[L("리온", "누군가 기록을 복구하고 있었어."),
               L("케인", "이브 자리야. 악보 정리하는 습관이 그대로네.")],
        objective="중앙 단말기에서 사고 기록을 확인하세요")

spot("Spot_ArchiveTerminal", V(9490, 280, 280), V(150, 130, 130),
     prompt_text="사고 기록 확인",
     required_flags=["archive_unlocked"], hide_until_required=True, hide_when_flags=["records_reviewed"],
     lines=[L("운영 서버 → 공연 시스템", "21:47:02   운영 서버 명령 수신\n21:47:02   안전 제한 해제 ·········· 적용됨\n21:47:05   무대 장치 출력  112% → 168% → 241%\n21:47:06   승인자 ·········· [손상됨]\n21:47:06   경고 내역 ········ [손상됨]",
              "RECORD", "사고 기록  1 / 3   ·   운영 서버 명령 기록", d=-1),
            L("케인", "잠깐… 이 명령이 먼저 들어왔다고?"),
            L("리온", "내가 제어 장치에 도착하기 전이야."),
            L("무대 제어 장치 조작 기록", "21:47:31   제어 장치 접속 — 리온\n21:47:33   비상 대피로 잠금 해제 요청\n21:47:36   무대 전원 차단 요청 ········ 실패\n21:47:40   비상 대피로 개방",
              "RECORD", "사고 기록  2 / 3   ·   무대 제어 장치", d=-1),
            L("케인", "리온, 제어 장치에서 손 떼! 거기까지 무너지고 있어!", "PAST_RECORD"),
            L("리온", "아직 안 돼! 출구부터 열어야 해!", "PAST_RECORD"),
            L("", "(경고등. 제어판. 출구로 뛰어가는 관객들 — 리온이 자신의 손을 내려다본다)", "SYSTEM"),
            L("케인", "넌… 사람들을 내보내려고 했던 거야?"),
            L("리온", "그랬던 것 같아. 끝까지 확인하고 싶어."),
            L("공연 데이터  (보존: 이브)", "음악 · 무대 장치 · 공연자 동작 연결 데이터 ······ 남아 있음\n일부 기록의 시간 정보 ······ 손상 (순서를 맞출 수 없음)\n운영 통신 · 안전 제한 승인 내역 ······ 미복원\n사고 마지막 순간 영상 ······ 미복원\n\n부분 복구 완료   /   최종 구간 대조 필요",
              "RECORD", "사고 기록  3 / 3   ·   공연 데이터", d=-1),
            L("", "(복원된 짧은 영상 — 무너지는 장비를 붙잡은 케인, 비상 방송을 이어가는 이브. 그리고 화면이 끊긴다)", "SYSTEM")],
     flags_to_set=["records_reviewed"], once=True)

# LIVE LINK monitor: cover it until the live link starts.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
hit = unreal.SystemLibrary.line_trace_single(w, V(9900, 40, 330), V(9200, 40, 364), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
ht = hit.to_tuple() if hit else None
screen = ht[4] if ht and ht[0] else V(9330, 40, 345)
print("LIVE LINK screen hit:", screen, ht[9].get_actor_label() if ht and ht[9] else None)
cover = spawn(unreal.StaticMeshActor, "LiveLink_ScreenCover", V(screen.x + 2.0, screen.y, screen.z - 13))
smc = cover.static_mesh_component
smc.set_mobility(unreal.ComponentMobility.MOVABLE)
smc.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
smc.set_material(0, MI_BLACK)
smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
smc.set_cast_shadow(False)
cover.set_actor_scale3d(V(0.01, 1.0, 0.58))
live_light = point_light("LiveLink_Glow", V(screen.x + 70, screen.y, screen.z), (150, 60, 255), 14.0, 520)

action("Act_LiveLink", V(9400, 40, 450),
       trigger_flag="records_reviewed", delay=1.2,
       hide_actors=[cover], lights_on=[live_light], light_fade_time=0.3,
       lines_delay=0.8,
       lines=[L("", "(꺼져 있던 옆 모니터가 켜진다 — 실시간 연결)", "SYSTEM"),
              L("이브", "거기까지 복구됐구나.", "LIVE_LINK"),
              L("케인", "이브? 지금 우리 보고 있는 거야?"),
              L("이브", "응. 둘 다 무사해서 다행이야.", "LIVE_LINK"),
              L("이브", "기록실 단말기가 켜져야만 연결할 수 있었어. 더 일찍 말 걸지 못해서 미안해.", "LIVE_LINK"),
              L("리온", "정말 너야? 지금 어디 있어?"),
              L("이브", "메인 무대 뒤 제어실. 마지막 기록을 확인할 준비가 됐어. 자세한 얘기는 직접 만나서 할게.", "LIVE_LINK"),
              L("이브", "기록실 옆 문을 열어 둘게. 나도 무대로 내려갈게. 거기서 만나자. 이번에는 셋이서 확인해야 해.", "LIVE_LINK"),
              L("", "(연결이 끊긴다. 기록실 옆문에 초록 불이 들어온다)", "SYSTEM"),
              L("케인", "난 드럼 장비 챙겨서 통로로 돌아갈게. 무전 켜 둬.")],
       flags_to_set=["livelink_done"], objective="메인 무대에서 이브를 만나세요")

action("Act_KaneLeaves", V(9640, 150, 450),
       trigger_flag="livelink_done", delay=0.2, hide_actors=[kane])

# Shortcut: radio talk while walking, the hall and stage light up.
trigger("Trig_Radio1", V(10250, 560, 290), V(150, 230, 160),
        required_flags=["livelink_done"],
        lines=[L("케인", "난 네가 전부 망가뜨린 줄 알았어.", "RADIO"),
               L("리온", "…나도 내가 뭘 했는지 알 수가 없었어."),
               L("케인", "……남은 것도 같이 보자.", "RADIO")])

trigger("Trig_StageLightsOn", V(9650, 860, 120), V(160, 200, 200),
        required_flags=["livelink_done"], flags_to_set=["shortcut_lights"])

stage_blue = spot_light("StageWash_Blue", V(8545, -520, 900), R(0, -90), (40, 90, 255), 160.0, 1600, 32.0)
stage_red = spot_light("StageWash_Red", V(8545, 520, 900), R(0, -90), (255, 30, 50), 160.0, 1600, 32.0)
stage_violet = spot_light("StageWash_Violet", V(8545, 0, 950), R(0, -90), (150, 50, 255), 190.0, 1700, 34.0)
action("Act_StageLights", V(8545, 0, 1000),
       trigger_flag="shortcut_lights", delay=0.5,
       lights_on=[stage_blue, stage_red, stage_violet], light_fade_time=1.0, light_stagger=1.4)

trigger("Trig_Radio2", V(9300, 930, 120), V(180, 220, 200),
        required_flags=["livelink_done"],
        lines=[L("케인", "난 드럼 쪽에 와 있어. 넌 먼저 이브한테 가.", "RADIO")])

# Stage center (stage_center_reached) is placed by the story3 placement script.

# =====================================================================
# L_CD_Hall: hall guide lights come on in order while walking the shortcut.
# =====================================================================
les.set_current_level_by_name("L_CD_Hall")
hall = []
for x in (6200, 6800, 7400):
    for y in (-1320, 1320):
        hall.append(point_light("HallGuide_%d_%s" % (x, "L" if y < 0 else "R"), V(x, y, 320), (255, 190, 120), 10.0, 650))
hall.sort(key=lambda a: a.get_actor_location().x, reverse=True)  # from the stage outwards
action("Act_HallLights", V(7000, 0, 600),
       trigger_flag="shortcut_lights", delay=0.2,
       lights_on=hall, light_fade_time=0.5, light_stagger=0.3)

les.set_current_level_by_name("L_E_Backstage")
les.save_all_dirty_levels()
print("STORY2 placed:", len([a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER]), "actors")
