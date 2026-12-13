# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Deletes editor actors whose label starts with TMP_.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("TMP_"):
        eas.destroy_actor(a)
        n += 1
print("deleted", n)
# [AI] 끝
