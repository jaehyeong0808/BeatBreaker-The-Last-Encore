# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Uniform world scale (2026-12-04, user: "로비 뿐만 아니라 전체적으로 좀 크게 해줘. 전투도 하고 해야하니까").
# Scales every loaded level about the world origin by S, keeping the characters at their real size:
#  - meshes, volumes, triggers, gates, spots, doors, text, decals: position x S, scale x S
#  - lights (light actors and light components inside other actors): position x S, attenuation / source sizes x S,
#    intensity x S^2 when inverse-squared falloff (keeps the brightness on the scaled surfaces)
#  - people and their marks (PlayerStart, TargetPoint, SkeletalMeshActor stand-ins, Characters, cameras):
#    position only, keeping their height above the floor under them (floor' = floor x S)
#  - fog, post process (unbound), sky, nav data: position only / untouched
# Guard: a Note actor "WorldScale_<S>" is added to each scaled level; a level that has one is skipped.
# Run once with L_B_Lobby open (streams L_CD_Hall + L_E_Backstage), then once with L_A_EntrancePlaza open.
# The old placement scripts (story2_place, story3_place, beat_setup, ...) still hold the unscaled coordinates:
# do not re-run them on the scaled maps without multiplying their coordinates by S.
S = 1.3
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
MARK = "WorldScale_%s" % S
actors = eas.get_all_level_actors()
levels = {}
for a in actors:
    levels.setdefault(a.get_outer().get_outer().get_name(), []).append(a)
done = {a.get_outer().get_outer().get_name() for a in actors if a.get_actor_label().startswith("WorldScale_")}
print("levels", list(levels), "already scaled", done)
PEOPLE = (unreal.PlayerStart, unreal.TargetPoint, unreal.SkeletalMeshActor, unreal.Character, unreal.CameraActor)
POS_ONLY = (unreal.ExponentialHeightFog, unreal.SkyLight, unreal.DirectionalLight, unreal.SkyAtmosphere,
            unreal.SceneCapture2D, unreal.Note, unreal.BBFlagAction)
SKIP = (unreal.WorldSettings, unreal.RecastNavMesh)
TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
people_all = [a for a in actors if isinstance(a, PEOPLE)]


def floor_under(a):
    l = a.get_actor_location()
    h = unreal.SystemLibrary.line_trace_single(w, l + unreal.Vector(0, 0, 30), l - unreal.Vector(0, 0, 3000), TQ, False,
                                               people_all, unreal.DrawDebugTrace.NONE, True)
    return h.to_tuple()[4].z if h else None


def scale_light(lc):
    if not isinstance(lc, unreal.LocalLightComponent):
        return
    if lc.get_editor_property("use_inverse_squared_falloff") if isinstance(lc, unreal.PointLightComponent) else True:
        lc.set_editor_property("intensity", lc.get_editor_property("intensity") * S * S)
    lc.set_editor_property("attenuation_radius", lc.get_editor_property("attenuation_radius") * S)
    for p in ("source_radius", "soft_source_radius", "source_length", "source_width", "source_height", "barn_door_length"):
        try:
            lc.set_editor_property(p, lc.get_editor_property(p) * S)
        except Exception:
            pass


# measure floors first (before anything moves)
plan = []
for lvl, acts in levels.items():
    if lvl in done:
        continue
    for a in acts:
        if isinstance(a, SKIP) or a.get_class().get_name() == "Brush" or a.get_attach_parent_actor() or not a.root_component:
            continue
        if isinstance(a, PEOPLE):
            f = floor_under(a)
            plan.append((a, "people", f))
        elif isinstance(a, POS_ONLY):
            plan.append((a, "pos", None))
        elif isinstance(a, unreal.Light):
            plan.append((a, "light", None))
        else:
            plan.append((a, "full", None))
n = {"people": 0, "pos": 0, "light": 0, "full": 0}
nl = 0
for a, kind, f in plan:
    l = a.get_actor_location()
    if kind == "people":
        z = (f * S + (l.z - f)) if f is not None else l.z * S
        a.set_actor_location(unreal.Vector(l.x * S, l.y * S, z), False, False)
    else:
        a.set_actor_location(l * S, False, False)
        if kind == "full":
            a.set_actor_scale3d(a.get_actor_scale3d() * S)
    if kind in ("light", "full"):
        for lc in a.get_components_by_class(unreal.LocalLightComponent):
            scale_light(lc)
            nl += 1
    n[kind] += 1
print("scaled", n, "light components", nl)
for lvl in levels:
    if lvl in done:
        continue
    les.set_current_level_by_name(lvl)
    m = eas.spawn_actor_from_class(unreal.Note, unreal.Vector(0, 0, -500), unreal.Rotator(0, 0, 0))
    m.set_actor_label(MARK)
    print("marked", lvl)
les.set_current_level_by_name(list(levels)[0] if "L_B_Lobby" not in levels else "L_B_Lobby")
print("saved", les.save_all_dirty_levels())
# [AI] 끝
