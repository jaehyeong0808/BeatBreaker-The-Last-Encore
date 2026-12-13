# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 2026-12-11 feedback on the practice area (흐름 5) - re-runnable, L_E_Backstage, outliner folder "Tutorial_Sync".
#  - SyncScreen_Rehearsal: big ECHO MOTION SYNC wall screen behind the practice robot (C++ ABBSyncScreen), fed by Fight_Rehearsal
#  - the robot takes no damage before the last step (C++); its health is now the old "last step" half (200)
#  - echo lines: "리온…" shows on the screen with the "동작 신호 일치" banner
#  - Spot_RestoredRecord becomes a short cutscene: screen plays the accident-day record -> flashback (Kane urgent) ->
#    Eve's memo on the screen -> Rion sends both files to his phone -> his line -> the passage door unlocks (sound + shot)
import unreal, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
FOLDER = "Tutorial_Sync"
FLOOR = 117.0
S = unreal.BBLineStyle

les.load_level("/Game/BeatBreaker/Maps/L_E_Backstage")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def R(yaw=0.0, pitch=0.0):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def spawn(cls, label, loc, rot=None):
    a = eas.spawn_actor_from_class(cls, loc, rot or R())
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def cam(label, loc, look, fov):
    loc = V(*loc)
    c = spawn(unreal.CameraActor, "Cam_" + label, loc, ML.find_look_at_rotation(loc, V(*look)))
    cc = c.camera_component
    cc.set_field_of_view(fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
    return c


ML = unreal.MathLibrary


def anim(path):
    return unreal.load_asset(path)


def line(speaker, text, style, shot=None, dur=0.0, cues=(), tag="", screen=None, flash=False, nosub=False):
    l = unreal.BBLine()
    l.set_editor_property("speaker", speaker)
    l.set_editor_property("text", text)
    l.set_editor_property("style", style)
    l.set_editor_property("tag", tag)
    l.set_editor_property("duration", dur)
    if screen:
        l.set_editor_property("screen_cue", screen)
    if shot:
        l.set_editor_property("shot", shot)
        l.set_editor_property("hide_player", True)
        l.set_editor_property("cinematic", True)
    l.set_editor_property("flashback", flash)
    l.set_editor_property("no_subtitle", nosub)
    l.set_editor_property("cues", list(cues))
    return l


def cue(actor=None, delay=0.0, a=None, start=0.0, end=0.0, hold=False, loop=False, show=None, hide=None, flag=None, sound=None, vol=1.0):
    c = unreal.BBCue()
    if actor:
        c.set_editor_property("actor", actor)
    c.set_editor_property("delay", delay)
    if a:
        c.set_editor_property("anim", a)
        c.set_editor_property("anim_start", start)
        c.set_editor_property("anim_end", end)
        c.set_editor_property("hold", hold)
        c.set_editor_property("loop", loop)
    if show:
        c.set_editor_property("show", show)
    if hide:
        c.set_editor_property("hide", hide)
    if flag:
        c.set_editor_property("set_flag", flag)
    if sound:
        c.set_editor_property("sound", sound)
        c.set_editor_property("sound_volume", vol)
    return c


# ---------------- wall screen ----------------
# Far wall of the practice room (x = 12367, facing -X), behind the robot as seen from the rehearsal camera.
screen = spawn(unreal.BBSyncScreen, "SyncScreen_Rehearsal", V(12360, -2080, 300), R(180.0))
screen.set_editor_property("size_cm", unreal.Vector2D(560.0, 315.0))
# set_editor_property does not rerun OnConstruction: nudge the actor so the widget scale / light size apply
at = screen.get_actor_location()
screen.set_actor_location(at + V(0, 0, 1), False, False)
screen.set_actor_location(at, False, False)

fight = A["Fight_Rehearsal"]
fight.set_editor_property("sync_screen", screen)
fight.set_editor_property("opponent_health", 200.0)   # = the old half left for the last step (no damage before it now)
echo = fight.get_editor_property("tutorial_echo_lines")
e0 = echo[0]   # indexing an unreal.Array of structs gives a copy: edit, then put it back
e0.set_editor_property("screen_cue", "echo")
e0.set_editor_property("tag", "복원된 음성  ·  사고 당일 기록")
echo[0] = e0
fight.set_editor_property("tutorial_echo_lines", echo)

done = A["Act_RehearsalDone"]
dl = done.get_editor_property("lines")
d0 = dl[0]
d0.set_editor_property("screen_cue", "restored")
dl[0] = d0
done.set_editor_property("lines", dl)

# ---------------- record playback cutscene ----------------
PHONE_ANIM = anim("/Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening")
RAISE, HELD, LOWER = 0.9, 3.0, 22.17
IDLE = anim("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
URGENT = anim("/Game/BeatBreaker/Characters/Anims/Story/BB_Kane_UrgentShout")
ALARM = unreal.load_asset("/Game/BeatBreaker/Audio/Sfx/SW_BB_Alarm")

LEON_AT = V(12093, -2330, FLOOR)
TO_SCREEN = math.degrees(math.atan2(-2080 - LEON_AT.y, 12358 - LEON_AT.x))   # Rion looks at the wall screen while he copies the files
leon = spawn(unreal.SkeletalMeshActor, "Leon_RecCS", LEON_AT, R(TO_SCREEN - 90.0))
sk = leon.skeletal_mesh_component
sk.set_skeletal_mesh_asset(unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon"))
sk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
d = sk.get_editor_property("animation_data")
d.set_editor_property("anim_to_play", IDLE)
d.set_editor_property("saved_looping", True)
d.set_editor_property("saved_playing", True)
sk.set_editor_property("animation_data", d)
sk.set_collision_profile_name("NoCollision")
leon.set_actor_hidden_in_game(True)

PHONE_MESH = unreal.load_asset("/Game/BeatBreaker/Cutscene/Opening/SM_BB_Phone")
PHONE_REL = unreal.Transform(V(1.6034, -9.5543, -2.8135), unreal.Rotator(roll=180.0, pitch=0.0, yaw=-111.161), V(1, 1, 1))
phone = spawn(unreal.StaticMeshActor, "Phone_RecCS", LEON_AT)
phone.static_mesh_component.set_static_mesh(PHONE_MESH)
phone.static_mesh_component.set_collision_profile_name("NoCollision")
phone.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
phone.attach_to_component(sk, "LeftHand", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
phone.set_actor_relative_transform(PHONE_REL, False, False)
phone.set_actor_hidden_in_game(True)

C = {
    "SyncRecord": cam("SyncRecord", (11600, -2250, 320), (12358, -2080, 300), 62),
    "RecOverLeon": cam("RecOverLeon", (11900, -2520, 260), (12300, -2140, 280), 60),
    "RecLeonFront": cam("RecLeonFront", (12215, -2215, 268), (12093, -2330, 262), 32),
    "SpineDoor": cam("SpineDoor", (11900, -1368, 220), (12359, -1368, 190), 50),
}
FB_KANE = A["FB_Kane"]
FB_CAM = A["FBCam_Kane"]

spot = A["Spot_RestoredRecord"]
spot.set_editor_property("lines", [
    line("", "복원된 음성 파일 재생", S.SYSTEM, C["SyncRecord"], 2.4, screen="record",
         cues=[cue(leon, show=leon)]),
    line("케인", "리온, 제어 장치에서 손 떼!", S.PAST_RECORD, FB_CAM, 3.4, tag="사고 당일 음성 기록", flash=True,
         cues=[cue(FB_KANE, a=URGENT, hold=True), cue(None, sound=ALARM, vol=0.45)]),
    line("이브", "기록실에… 원본이 있어.", S.RECENT_MEMO, C["SyncRecord"], 3.6, tag="최근 음성 메모 — 이브", screen="memo"),
    line("", "복원된 음성 파일을 휴대폰에 저장했습니다", S.SYSTEM, C["RecOverLeon"], 3.2, screen="transfer",
         cues=[cue(leon, a=PHONE_ANIM, start=RAISE, end=HELD, hold=True), cue(leon, delay=0.32, show=phone)]),
    line("리온", "원본이 남아 있다면 확인해야 해.", S.PRESENT, C["RecLeonFront"], 3.4,
         cues=[cue(leon, delay=1.0, a=PHONE_ANIM, start=LOWER), cue(leon, delay=2.62, hide=phone)]),
    line("", "무대 뒤 통로 출입문 잠금 해제", S.SYSTEM, C["SpineDoor"], 2.8,
         cues=[cue(leon, hide=leon), cue(None, delay=0.5, flag="records_heard")]),
])

les.save_current_level()
print("check:", [str(x.get_editor_property("screen_cue")) for x in fight.get_editor_property("tutorial_echo_lines")], str(done.get_editor_property("lines")[0].get_editor_property("screen_cue")))
print("tutorial sync placed:", [a.get_actor_label() for a in eas.get_all_level_actors() if str(a.get_folder_path()) == FOLDER])
# [AI] 끝
