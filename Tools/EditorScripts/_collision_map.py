# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: top-down ASCII map of which mesh the player would land on (first hit of a downward trace),
# to locate the drum kit / signs inside the merged Blender detail meshes. Also lists the stair lights.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("BBL_Stair") or lab.startswith("BBL_Shortcut") or lab.startswith("BBL_Upper") or lab.startswith("BBL_Lower"):
        l = a.get_actor_location()
        print("LIGHT %-30s (%6.0f,%6.0f,%5.0f)" % (lab, l.x, l.y, l.z))
CODE = {"BB_02_STAGE_EQUIPMENT": "S", "BB_11_INSTRUMENT_DETAILS": "I", "BB_07_EQUIPMENT_DETAIL": "E",
        "BB_02___Fittings_and_signage": "f", "BB_02___Fittings_and_signage_001": "F"}
LEGEND = {}
X0, X1, Y0, Y1, STEP, ZTOP = __AREA__
IGN = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("SM_Ceiling", "SM_Wall"))]
print("MAP X %d..%d (rows, top=X1) Y %d..%d (cols) step %d" % (X0, X1, Y0, Y1, STEP))
x = X1
while x >= X0:
    row = ""
    zs = []
    y = Y0
    while y <= Y1:
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, ZTOP), unreal.Vector(x, y, -200),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, IGN, unreal.DrawDebugTrace.NONE, True)
        if hit:
            t = hit.to_tuple()
            act = t[9]
            name = act.get_actor_label() if act else "?"
            if name.startswith("BB_01") or name.startswith("BB_00") or "Floor" in name or "floor" in name:
                c = "."
            elif name in CODE:
                c = CODE[name]
            else:
                if name not in LEGEND:
                    LEGEND[name] = "abcdeghijklmnopqrtuvwxyz0123456789ABCDGHJKLMNOPQRTUVWXYZ"[len(LEGEND) % 56]
                c = LEGEND[name]
            row += c
            if c != ".":
                zs.append(int(t[4].z))
        else:
            row += " "
        y += STEP
    print("%6d %s %s" % (x, row, (min(zs), max(zs)) if zs else ""))
    x -= STEP
for k, v in LEGEND.items():
    print("  %s = %s" % (v, k))
# [AI] 끝
