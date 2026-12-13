# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE: pose a stand-in (SkeletalMeshActor) through several anims (paused at a fraction) and shoot it from the front
# with a borrowed camera -> Saved\Shots\cam_<PREFIX><i>.png. ANIMS = [(asset name, fraction)]
ACTOR, PREFIX, ANIMS = "Kane_StandIn", "kaneB", [("H2H_Idle_Mixamo",0.3),("TalkGesture_Dramatic02_Mixamo",0.4),("MM_Idle_Mixamo",0.3),("Standing_Idle_Mixamo",0.3)]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
acts = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SkeletalMeshActor)}
who = acts[ACTOR]
sk = who.skeletal_mesh_component
who.set_actor_hidden_in_game(False)
def find_anim(name):  # list_assets returns nothing during PIE, so try the known folders
    for d in ("Fight", "Retargeted", ""):
        a = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/%s%s" % (d + "/" if d else "", name))
        if a:
            return a


paths = {n: None for n, _ in ANIMS}
cam = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_actor_label() == "Cam_EveIntro_Stage"][0]
loc = who.get_actor_location()
face = who.get_actor_rotation().yaw + 90.0  # stand-in mesh faces +Y
f = unreal.Vector(math.cos(math.radians(face)), math.sin(math.radians(face)), 0)
r = unreal.Vector(-f.y, f.x, 0)
p = loc + f * 400 + r * 120 + unreal.Vector(0, 0, 120)
tgt = loc + unreal.Vector(0, 0, 95)
d = tgt - p
cam.set_actor_location_and_rotation(p, unreal.Rotator(roll=0.0, pitch=math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), yaw=math.degrees(math.atan2(d.y, d.x))), False, True)
cam.camera_component.set_editor_property("field_of_view", 40.0)
st = {"i": 0, "f": 0, "h": None}


def tick(dt):
    st["f"] += 1
    if st["i"] >= len(ANIMS):
        unreal.unregister_slate_post_tick_callback(st["h"])
        unreal.log("POSES done")
        return
    name, frac = ANIMS[st["i"]]
    if st["f"] == 1:
        an = find_anim(name)
        sk.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        sk.play_animation(an, False)
        sk.set_position(an.get_play_length() * frac, False)
        sk.set_play_rate(0.0)
        pc.set_view_target_with_blend(cam, 0.0)
    elif st["f"] == 8:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 960x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/cam_%s%d.png" % (PREFIX, st["i"]))
        unreal.log("POSES %d %s" % (st["i"], name))
    elif st["f"] >= 22:
        st["i"] += 1
        st["f"] = 0


st["h"] = unreal.register_slate_post_tick_callback(tick)
print("POSES armed", len(ANIMS))
# [AI] 끝
