# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
# 2026-12-07 (37장): stage arrival — meet Eve by interaction, Kane seated at the drum kit.
#  - Trig_StageCenter is switched off (needs a flag nobody sets); Spot_MeetEve (F near Eve) sets stage_center_reached.
#  - TP_KaneDrums moves onto the drum throne; drum actions play BB_Kane_DrumSit without floor snap
#    (the snap trace would land on the throne top). Actions that move Kane away play the standing idle.
#  - Spot_TalkKane follows Kane to the kit.
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)}
SIT = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/BB_Kane_DrumSit")
IDLE = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
kane = acts["Kane_StandIn"]

# Kane back to his editor spot (control room) with the standing idle
kane.set_actor_location_and_rotation(unreal.Vector(12928.5, -1495, 117), unreal.Rotator(pitch=0, yaw=6, roll=0), False, False)
kane.get_component_by_class(unreal.SkeletalMeshComponent).override_animation_data(IDLE, True, True, 0.0, 1.0)

# drum throne (seat top z 222 on the riser z 146), facing the audience (-X): mesh faces +Y -> yaw 90
acts["TP_KaneDrums"].set_actor_location_and_rotation(unreal.Vector(11418, -490, 146), unreal.Rotator(pitch=0, yaw=90, roll=0), False, False)
for n in ("Act_StageCast", "Act_ReunionFreeKane", "Act_FinalKane"):
    a = acts[n]
    a.set_editor_property("snap_to_floor", False)
    a.set_editor_property("anim_actor", kane)
    a.set_editor_property("actor_anim", SIT)
    a.set_editor_property("actor_anim_loop", True)
for n in ("Act_Reunion3", "Act_Reconcile"):
    a = acts[n]
    a.set_editor_property("anim_actor", kane)
    a.set_editor_property("actor_anim", IDLE)
    a.set_editor_property("actor_anim_loop", True)

acts["Spot_TalkKane"].set_actor_location(unreal.Vector(11300, -320, 247), False, False)
acts["Spot_TalkKane"].set_editor_property("trigger_extent", unreal.Vector(170, 170, 130))

# Eve: walk up and talk instead of the stage-centre volume
acts["Trig_StageCenter"].set_editor_property("required_flags", ["stage_center_trigger_off"])
SpotCls = unreal.load_class(None, "/Script/Asset_Test.BBInteractSpot")
spot = acts.get("Spot_MeetEve")
if not spot:
    spot = unreal.EditorLevelLibrary.spawn_actor_from_class(SpotCls, unreal.Vector(11060, 450, 247))
    spot.set_actor_label("Spot_MeetEve")
spot.set_actor_location(unreal.Vector(11060, 450, 247), False, False)
spot.set_editor_property("prompt_text", "이브에게 말 걸기")
spot.set_editor_property("trigger_extent", unreal.Vector(200, 230, 130))
spot.set_editor_property("required_flags", ["livelink_done"])
spot.set_editor_property("hide_until_required", True)
spot.set_editor_property("hide_when_flags", ["stage_center_reached"])
spot.set_editor_property("flags_to_set", ["stage_center_reached"])
spot.set_editor_property("once", True)
spot.set_editor_property("lock_player", True)
try:
    spot.set_folder_path("Story/Stage")
except Exception:
    pass

r1 = acts["Act_Reunion1"]
lines = list(r1.get_editor_property("lines"))
lines[0].set_editor_property("text", "(보라색 작업등 아래, 이브가 건반 앞에서 장비를 정리하고 있다)")
lines[1].set_editor_property("text", "(리온이 다가가자 이브가 손을 멈추고 고개를 든다)")
r1.set_editor_property("lines", lines)

acts["Act_LiveLink"].set_editor_property("objective", "메인 무대에서 이브를 찾아 말을 거세요")

for n in ("Spot_MeetEve", "Trig_StageCenter", "TP_KaneDrums", "Spot_TalkKane"):
    a = spot if n == "Spot_MeetEve" else acts[n]
    print(n, a.get_actor_location())
print("lines:", [l.get_editor_property("text") for l in r1.get_editor_property("lines")[:2]])
# [AI] 끝
