# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: top-down height map (first hit below ZTOP, ceilings ignored) to find stairs. Cell = hit Z / 40 as 0-9,A-Z.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
X0, X1, Y0, Y1, STEP, ZTOP = __AREA__
IGN = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("SM_Ceiling", "SM_Wall"))]
DIG = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
print("HEIGHT X %d..%d (rows, top=X1) Y %d..%d (cols) step %d, digit = Z/40" % (X0, X1, Y0, Y1, STEP))
x = X1
while x >= X0:
    row = ""
    y = Y0
    while y <= Y1:
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, ZTOP), unreal.Vector(x, y, -200),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, IGN, unreal.DrawDebugTrace.NONE, True)
        if hit:
            z = hit.to_tuple()[4].z
            row += DIG[max(0, min(35, int(z // 40)))]
        else:
            row += " "
        y += STEP
    print("%6d %s" % (x, row))
    x -= STEP
# [AI] 끝
