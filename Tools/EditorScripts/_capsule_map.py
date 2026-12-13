# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: where would the player capsule be blocked at body/head height (above the 45 cm step-up)?
# For each cell: find the floor below ZTOP, then overlap a capsule from floor+47 to floor+188 (radius 36).
# Letters = blocking actor (walls shown as '#', free = '.', no floor = ' ').
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
X0, X1, Y0, Y1, STEP, ZTOP = __AREA__
IGN = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("SM_Ceiling",))]
OT = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]
LEGEND = {}
WALLISH = ("BB_01", "SM_Wall", "BB_CR_00_ROOM_SHELL", "BB_00")
print("CAPSULE X %d..%d (rows, top=X1) Y %d..%d (cols) step %d" % (X0, X1, Y0, Y1, STEP))
x = X1
while x >= X0:
    row = ""
    y = Y0
    while y <= Y1:
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, ZTOP), unreal.Vector(x, y, -200),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, IGN, unreal.DrawDebugTrace.NONE, True)
        if not hit:
            row += " "
        else:
            t = hit.to_tuple()
            z = t[4].z
            if t[7].z < 0.7:
                row += " "
            else:
                acts = unreal.SystemLibrary.capsule_overlap_actors(w, unreal.Vector(x, y, z + 117.5), 36, 70.5, OT, None, IGN)
                if isinstance(acts, tuple):
                    acts = acts[-1]
                acts = [a for a in (acts or []) if isinstance(a, unreal.StaticMeshActor)
                        and a.static_mesh_component.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN) == unreal.CollisionResponseType.ECR_BLOCK]
                if not acts:
                    row += "."
                else:
                    labs = [a.get_actor_label() for a in acts]
                    other = [l for l in labs if not l.startswith(WALLISH)]
                    if not other:
                        row += "#"
                    else:
                        n = other[0]
                        if n not in LEGEND:
                            LEGEND[n] = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"[len(LEGEND) % 62]
                        row += LEGEND[n]
        y += STEP
    print("%6d %s" % (x, row))
    x -= STEP
for k, v in LEGEND.items():
    print("  %s = %s" % (v, k))
# [AI] 끝
