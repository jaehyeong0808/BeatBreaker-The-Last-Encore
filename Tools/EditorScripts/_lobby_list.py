# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Lists L_B_Lobby persistent-level actors in the lobby box with bounds (to plan the lobby dressing).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows = []
for a in eas.get_all_level_actors():
    if a.get_level().get_outer().get_name() != "L_B_Lobby":
        continue
    o, e = a.get_actor_bounds(False)
    if 4600 < o.x < 7600 and abs(o.y) < 1200:
        rows.append((o.x, a.get_actor_label(), a.get_class().get_name(), o, e, str(a.get_folder_path())))
rows.sort()
for x, l, c, o, e, f in rows:
    print("%-30s %-22s %-14s o(%5.0f,%5.0f,%4.0f) e(%4.0f,%4.0f,%4.0f)" % (l[:30], c[:22], f[:14], o.x, o.y, o.z, e.x, e.y, e.z))
print("count", len(rows))
# [AI] 끝
