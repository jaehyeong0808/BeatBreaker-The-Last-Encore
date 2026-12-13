# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# PIE: pause an anim on Leon at a fraction, put a camera in front of him, screenshot.
ANIM, FRAC, NAME = "/Game/BeatBreaker/Characters/Anims/Fight/MM_Attack_03_Mixamo", 0.45, "att3"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
m = pawn.mesh
an = unreal.load_asset(ANIM)
m.play_animation(an, False)
m.set_position(an.get_play_length() * FRAC, False)
m.set_play_rate(0.0)
loc = pawn.get_actor_location()
yaw = pawn.get_actor_rotation().yaw
f = unreal.Vector(math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)
r = unreal.Vector(-f.y, f.x, 0)
# borrow a placed camera (PIE copy only)
cam = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if a.get_actor_label() == "Cam_EveIntro_Stage"][0]
p = loc + f * 260 + r * 160 + unreal.Vector(0, 0, 20)
d = loc - p
cam.set_actor_location_and_rotation(p, unreal.Rotator(roll=0.0, pitch=math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), yaw=math.degrees(math.atan2(d.y, d.x))), False, True)
pc.set_view_target_with_blend(cam, 0.0)
unreal.SystemLibrary.execute_console_command(w, "HighResShot 960x720 filename=C:/UE/BeatBreaker/Asset_Test/Saved/Shots/pose_%s.png" % NAME)
print("POSE", NAME)
# [AI] 끝
