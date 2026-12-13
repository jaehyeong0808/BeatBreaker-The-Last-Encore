# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-08 home, user feedback) Eve's keyboard "sticks out too far forward"; and why are a cable and a mic next to it?
#  - Removes from BB_07 (current mesh, after kane_drums_fix_1208): the boom mic stand left of the keyboard (pole at
#    (11082, 462), head toward the audience) and the thick camera cable (768 tris, the mirror of the one at the drums)
#    that curled from the TV camera down to the floor. New mesh BB_07_EQUIPMENT_DETAIL_Clean.
#  - Moves the keyboard set 100 cm upstage (+X): EveKeys_Body / _Stand, its blocker Col_Detail_07, Eve's marks
#    (TP_EveWork / TP_EveKeys / TP_EveFace, Goal_MeetEve), EveWorkLight, Spot_MeetEve / Spot_TalkEve, the close-up
#    camera Reu_EveClose and Eve_StandIn's editor spot. Run once (it checks the "bbmoved1208" tag on EveKeys_Body).
D = unreal.Vector(100.0, 0.0, 0.0)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
MS = unreal.GeometryScript_MeshSelection
MT = unreal.GeometryScript_MeshTransforms
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits

body = acts["EveKeys_Body"]
if "bbmoved1208" in [str(t) for t in body.tags]:
    print("already moved; mesh step only")
else:
    for lab in ("EveKeys_Body", "EveKeys_Stand", "Col_Detail_07", "TP_EveWork", "TP_EveKeys", "TP_EveFace", "Goal_MeetEve",
                "EveWorkLight", "Spot_MeetEve", "Spot_TalkEve", "Reu_EveClose", "Eve_StandIn"):
        a = acts[lab]
        a.set_actor_location(a.get_actor_location() + D, False, False)
        print("moved", lab, a.get_actor_location())
    body.tags = list(body.tags) + [unreal.Name("bbmoved1208")]

a = acts["BB_07_EQUIPMENT_DETAIL"]
comp = a.static_mesh_component
sm = comp.get_editor_property("static_mesh")
if sm.get_name().endswith("_Clean"):
    print("BB_07 already clean")
else:
    T = comp.get_world_transform()
    inv = T.inverse()
    dm = unreal.DynamicMesh()
    dm, _ = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    n0 = dm.get_triangle_count()
    lo = inv.transform_location(unreal.Vector(10950, 150, 100))
    hi = inv.transform_location(unreal.Vector(11500, 600, 360))
    box = unreal.Box(unreal.Vector(min(lo.x, hi.x), min(lo.y, hi.y), min(lo.z, hi.z)), unreal.Vector(max(lo.x, hi.x), max(lo.y, hi.y), max(lo.z, hi.z)))
    dm, sel = MS.select_mesh_elements_in_box(dm, box, unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3)
    dm, sel = MS.expand_mesh_selection_to_connected(dm, sel)
    part = unreal.DynamicMesh()
    r = unreal.GeometryScript_MeshDecomposition.copy_mesh_selection_to_mesh(dm, part, sel)
    part = r[1] if isinstance(r, tuple) else part
    dm, ndel = ME.delete_selected_triangles_from_mesh(dm, sel)
    res = unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(part, unreal.DynamicMeshPool())
    comps = [x for x in res if isinstance(x, (list, unreal.Array))][0] if isinstance(res, tuple) else res
    back = unreal.DynamicMesh()
    nm = nc = nb = 0
    for c in comps:
        b = MQ.get_mesh_bounding_box(c)
        ws = [T.transform_location(unreal.Vector(x, y, z)) for x in (b.min.x, b.max.x) for y in (b.min.y, b.max.y) for z in (b.min.z, b.max.z)]
        x0, x1 = min(p.x for p in ws), max(p.x for p in ws)
        y0, y1 = min(p.y for p in ws), max(p.y for p in ws)
        z0, z1 = min(p.z for p in ws), max(p.z for p in ws)
        if c.get_triangle_count() == 768 and z0 < 116.0:
            nc += 1
            continue
        if x0 >= 10995 and x1 <= 11130 and y0 >= 430 and y1 <= 566 and z0 >= 118 and z1 <= 345:
            nm += 1
            continue
        ME.append_mesh(back, c, unreal.Transform())
        nb += 1
    ME.append_mesh(dm, back, unreal.Transform())
    print("BB_07", n0, "->", dm.get_triangle_count(), "mic pieces", nm, "cable", nc, "kept", nb)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in [("enable_nanite", True), ("enable_collision", False), ("enable_recompute_normals", False), ("enable_recompute_tangents", True)]:
        opts.set_editor_property(k, v)
    path = "/Game/BeatBreaker/Props/KaneDrums/BB_07_EQUIPMENT_DETAIL_Clean"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    new, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    new.set_editor_property("static_materials", sm.get_editor_property("static_materials"))
    unreal.EditorAssetLibrary.save_loaded_asset(new)
    comp.set_editor_property("static_mesh", new)
    print("BB_07 ->", path)
# [AI] 끝
