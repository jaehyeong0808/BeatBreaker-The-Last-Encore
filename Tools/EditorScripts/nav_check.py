# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
nav = unreal.NavigationSystemV1.get_navigation_system(w)
print("nav building:", unreal.NavigationSystemV1.is_navigation_being_built(w) if hasattr(unreal.NavigationSystemV1, "is_navigation_being_built") else "?")
P = [("Lobby start", (3800, 0, 100)), ("Hall pit", (7500, 0, 100)), ("Stage center", (8600, 0, 190)),
     ("Backstage entry", (8949, -1052, 100)), ("Training aux power", (9302, -1893, 100)), ("Kane fight start", (10120, -1400, 100)),
     ("Archive badge door", (9901, -612, 190)), ("Archive terminal", (9434, 280, 190)), ("Shortcut after logs", (9923, 370, 190)),
     ("Shortcut stair bottom", (9710, 860, 10)), ("Stage turn", (9401, 930, 10)), ("Stage center", (8600, 0, 190))]
for (na, a), (nb, b) in zip(P, P[1:]):
    path = unreal.NavigationSystemV1.find_path_to_location_synchronously(w, unreal.Vector(*a), unreal.Vector(*b))
    if path is None:
        print("%-22s -> %-22s : NO PATH (None)" % (na, nb))
        continue
    pts = path.get_editor_property("path_points")
    partial = path.is_partial()
    length = path.get_path_length()
    end = pts[-1] if pts else None
    miss = ((end.x - b[0]) ** 2 + (end.y - b[1]) ** 2) ** 0.5 if end else -1
    print("%-22s -> %-22s : %s  len %.0f  points %d  end-miss %.0f" % (na, nb, "PARTIAL" if partial else "OK", length, len(pts), miss))
# [AI] 끝
