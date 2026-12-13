# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def tr(s, e):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*s), unreal.Vector(*e), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if h is None: return None
    t = h.to_tuple()
    blocking, loc, act = t[0], t[4], t[9]
    return ("%.0f,%.0f,%.0f" % (loc.x, loc.y, loc.z), act.get_actor_label() if act else None) if blocking else None
for z in (180, 230, 270, 310):
    print("aux -Y z", z, tr((12093, -2300, z), (12093, -3000, z)))
for x in (12000, 12150):
    print("aux x", x, tr((x, -2300, 250), (x, -3000, 250)))
print("aux floor", tr((12093, -2461, 400), (12093, -2461, 0)))
print("aux ceiling", tr((12093, -2461, 250), (12093, -2461, 1200)))
for z in (300, 420):
    print("door +X", z, tr((13050, 481, z), (14000, 481, z)))
print("door ceil", tr((13100, 481, 300), (13100, 481, 1200)))
print("gate -X", tr((12340, -1368, 330), (11000, -1368, 330)))
print("badge +X", tr((12871, -910, 330), (13300, -910, 330)), "-X", tr((12871, -910, 330), (12400, -910, 330)))
print("term +X", tr((12145, 364, 425), (12900, 364, 425)), "monitor", tr((12400, 364, 425), (12000, 364, 425)))
print("memorial +Y", tr((6790, 500, 175), (6790, 900, 175)), "-Y", tr((6790, 700, 175), (6790, 0, 175)))
# [AI] 끝
