# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Fix player getting stuck on the merged Blender detail meshes in L_E (2026-12-04):
#  - small sign over the narrow stairs to the control room / archive blocked the capsule
#  - jumping into the drum kit trapped the player inside the concave per-triangle collision
# The detail meshes (drums, instruments, equipment, fittings and signage) stop blocking the player (Pawn = Ignore;
# they still block camera / visibility traces). Instead, every floor-standing cluster of them gets one simple
# invisible box (Col_Detail_*, blocks Pawn only), so the player bumps into a smooth box and can land on its flat top.
# Hanging parts (signs, lamps) get no box, so the player walks under them.
# Re-runnable: old Col_Detail_* boxes are deleted first. Run with L_B_Lobby open (L_E streamed in the editor).
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
DETAIL = ("BB_02_STAGE_EQUIPMENT", "BB_07_EQUIPMENT_DETAIL", "BB_11_INSTRUMENT_DETAILS",
          "BB_02___Fittings_and_signage", "BB_02___Fittings_and_signage_001")
X0, X1, Y0, Y1, STEP = 7850, 10700, -2100, 1350, 20
ZTOP = 560
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Col_Detail_"):
        eas.destroy_actor(a)
all_actors = eas.get_all_level_actors()
detail = [a for a in all_actors if a.get_actor_label() in DETAIL]
print("detail actors", [a.get_actor_label() for a in detail])
ceil = [a for a in all_actors if a.get_actor_label().startswith("SM_Ceiling")]
TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
NONE = unreal.DrawDebugTrace.NONE


def trace(a, b, ign):
    h = unreal.SystemLibrary.line_trace_single(w, a, b, TQ, True, ign, NONE, True)
    return h.to_tuple() if h else None


cells = {}
nx = int((X1 - X0) / STEP) + 1
ny = int((Y1 - Y0) / STEP) + 1
for i in range(nx):
    x = X0 + i * STEP
    for j in range(ny):
        y = Y0 + j * STEP
        t = trace(unreal.Vector(x, y, ZTOP), unreal.Vector(x, y, -200), ceil)
        if not t or t[9] not in detail:
            continue
        top = t[4].z
        f = trace(unreal.Vector(x, y, top - 1), unreal.Vector(x, y, -200), ceil + detail)
        if not f:
            continue
        floor = f[4].z
        if top - floor < 25:
            continue  # cables, low clutter: step over
        # grounded? something of the detail meshes within 120 cm above the floor at this spot
        g = trace(unreal.Vector(x, y, floor + 2), unreal.Vector(x, y, floor + 120), ceil)
        up = trace(unreal.Vector(x, y, floor + 120), unreal.Vector(x, y, floor + 2), ceil)
        grounded = (g and g[9] in detail) or (up and up[9] in detail and up[4].z > floor + 3)
        if not grounded:
            continue
        cells[(i, j)] = (floor, top)
print("cells", len(cells))
seen = set()
boxes = []
for c in cells:
    if c in seen:
        continue
    stack = [c]
    seen.add(c)
    comp = []
    while stack:
        p = stack.pop()
        comp.append(p)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                q = (p[0] + di, p[1] + dj)
                if q in cells and q not in seen:
                    seen.add(q)
                    stack.append(q)
    if len(comp) < 2:
        continue
    if max(cells[p][1] for p in comp) - min(cells[p][0] for p in comp) < 45:
        continue  # low enough to step over: no box (e.g. the threshold piece at the archive back door)
    xs = [X0 + p[0] * STEP for p in comp]
    ys = [Y0 + p[1] * STEP for p in comp]
    fl = min(cells[p][0] for p in comp)
    tp = max(cells[p][1] for p in comp)
    boxes.append((min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2, fl, tp, len(comp)))
les.set_current_level_by_name("L_E_Backstage")
cube = unreal.load_asset("/Engine/BasicShapes/Cube")
for k, (ax, bx, ay, by, fl, tp, n) in enumerate(boxes):
    c = unreal.Vector((ax + bx) / 2, (ay + by) / 2, (fl + tp) / 2)
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, c, unreal.Rotator(0, 0, 0))
    a.set_actor_label("Col_Detail_%02d" % k)
    a.set_folder_path("Collision")
    smc = a.static_mesh_component
    smc.set_static_mesh(cube)
    a.set_actor_scale3d(unreal.Vector((bx - ax) / 100.0, (by - ay) / 100.0, max(0.3, (tp - fl) / 100.0)))
    smc.set_collision_profile_name("Custom")
    smc.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    smc.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    smc.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_BLOCK)
    smc.set_editor_property("visible", False)
    smc.set_editor_property("cast_shadow", False)
    a.set_actor_hidden_in_game(True)
    print("BOX %s cells=%3d X %6.0f..%6.0f Y %6.0f..%6.0f Z %4.0f..%4.0f" % (a.get_actor_label(), n, ax, bx, ay, by, fl, tp))
for a in detail:
    a.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
    a.static_mesh_component.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
print("detail meshes now ignore Pawn; boxes", len(boxes))
les.set_current_level_by_name("L_B_Lobby")
print("saved", les.save_all_dirty_levels())
# [AI] 끝
