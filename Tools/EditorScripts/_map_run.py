# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# ASCII floor plan: per 50cm cell, '#' = something solid at chest height above the floor, digit = floor height class.
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
X0, X1, Y0, Y1, S = 9950, 10450, 300, 1000, 50
ZTOP = 420
TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
print("cols = x from %d step %d (left->right), rows = y from %d (top->bottom)" % (X0, S, Y0))
hdr = "".join(("|" if (x // S) % 10 == 0 else " ") for x in range(X0, X1, S))
print("       " + hdr)
for y in range(Y0, Y1, S):
    row = ""
    for x in range(X0, X1, S):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, ZTOP), unreal.Vector(x, y, -300), TQ, True, [], unreal.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        if not t or not t[0]:
            row += " "
            continue
        fz = t[4].z
        if t[1] or fz > ZTOP - 5:
            row += "#"
            continue
        s = unreal.SystemLibrary.sphere_trace_single(w, unreal.Vector(x, y, fz + 110), unreal.Vector(x, y, fz + 111), 18, TQ, True, [], unreal.DrawDebugTrace.NONE, True)
        if s and s.to_tuple()[0]:
            row += "#"
        else:
            row += "%d" % max(0, min(9, int(round(fz / 45.0))))
    print("%6d " % y + row)
# [AI] 끝
