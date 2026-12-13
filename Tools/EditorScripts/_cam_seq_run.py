# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE: stage the reunion (Leon at TP_RionReunion, Eve at TP_EveFace, Kane at TP_KaneNear, all facing Leon/each other)
# or the flashback set (SHOW_FB), then shoot each camera in CAMS in turn -> Saved\Shots\cam_<label>.png
CAMS, SHOW_FB, STAGE = "Rev_Memorial,Rev_Merch".split(","), False, False
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "BBFlashback"):
    a.set_actor_hidden_in_game(not SHOW_FB)
for a in unreal.GameplayStatics.get_all_actors_with_tag(w, "BBHideInFlashback"):
    a.set_actor_hidden_in_game(SHOW_FB)
if pawn:
    pawn.set_actor_hidden_in_game(SHOW_FB)
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)}


def face(actor, at, standin=True):
    p, q = actor.get_actor_location(), at
    yaw = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
    actor.set_actor_rotation(unreal.Rotator(0, 0, yaw - (90.0 if standin else 0.0)), False)


if STAGE:
    L = unreal.Vector(11125, 160, 217)
    eve, kane = acts["Eve_StandIn"], acts["Kane_StandIn"]
    eve.set_actor_location(unreal.Vector(11128, 585, 117), False, True)
    kane.set_actor_location(unreal.Vector(10803, -78, 117), False, True)
    face(eve, L)
    face(kane, L)
    if pawn:
        pawn.set_actor_location(L, False, True)
        pc.set_control_rotation(unreal.Rotator(0, 0, 88))
        face(pawn, eve.get_actor_location(), False)
cams = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)}
st = {"i": 0, "f": 0, "h": None}


def tick(dt):
    st["f"] += 1
    if st["i"] >= len(CAMS):
        unreal.log("CAMSEQ done")
        unreal.unregister_slate_post_tick_callback(st["h"])
        return
    n = CAMS[st["i"]]
    if st["f"] == 1:
        pc.set_view_target_with_blend(cams[n], 0.0)
    elif st["f"] == 6:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1280x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/cam_%s.png" % n)
    elif st["f"] >= 14:
        st["i"] += 1
        st["f"] = 0


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("CAMSEQ armed", len(CAMS))
# [AI] 끝
