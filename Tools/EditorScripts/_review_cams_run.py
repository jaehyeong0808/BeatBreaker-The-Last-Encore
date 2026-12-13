# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal, math
# Editor: (re)create temporary review cameras in folder "Review" of the current level. CAMS = [(label, from, to, fov)]
CAMS = [("Rev_Memorial",(6560,300,200),(6790,779,110),60),("Rev_Merch",(6180,-180,220),(6420,-779,150),62)]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == "Review":
        eas.destroy_actor(a)
for label, f, t, fov in CAMS:
    f, t = unreal.Vector(*f), unreal.Vector(*t)
    d = t - f
    rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), yaw=math.degrees(math.atan2(d.y, d.x)))
    c = eas.spawn_actor_from_class(unreal.CameraActor, f, rot)
    c.set_actor_label(label)
    c.set_folder_path("Review")
    cc = c.get_component_by_class(unreal.CameraComponent)
    cc.set_editor_property("field_of_view", fov)
    cc.set_editor_property("constrain_aspect_ratio", False)
print("review cams", len(CAMS))
# [AI] 끝
