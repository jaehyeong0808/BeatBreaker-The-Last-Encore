# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, math
# (2026-12-08) Stage side of the smaller kit (after kane_drums_fix_1208 and kane_drum_play_1208):
#  - TP_KaneDrums onto the scaled throne (seat top 48.8 cm above the riser), Kane still faces the audience.
#  - Drum sticks: SM_DrumStick (42 cm, maple colour) attached to Kane's RightHand / LeftHand sockets, along the
#    forearm -> hand direction (the stick leaves the fist forward). Hidden in game; shown when Kane sits down
#    (Act_StageCast, Act_ReunionFreeKane), hidden when he stands up (Act_Reunion3) and at the rehearsal start.
S = 0.65
P = unreal.Vector(11286.5, -513.5, 147.0)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
M = unreal.MathLibrary

tp = acts["TP_KaneDrums"]
tp.set_actor_location_and_rotation(unreal.Vector(P.x + (11418.0 - P.x) * S, P.y + (-490.0 - P.y) * S, P.z),
                                   unreal.Rotator(pitch=0, yaw=90, roll=0), False, False)
print("TP_KaneDrums", tp.get_actor_location())

# ---- stick mesh
PATH = "/Game/BeatBreaker/Props/KaneDrums/SM_DrumStick"
if not unreal.EditorAssetLibrary.does_asset_exist(PATH):
    dm = unreal.DynamicMesh()
    po = unreal.GeometryScriptPrimitiveOptions()
    # shaft along +Z from 0 to 40, tapered by a cone at the tip, then turned so the stick lies along +X
    dm = unreal.GeometryScript_Primitives.append_cylinder(dm, po, unreal.Transform(), 0.75, 34.0, 10, 1, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
    dm = unreal.GeometryScript_Primitives.append_cone(dm, po, unreal.Transform(location=unreal.Vector(0, 0, 34.0)), 0.75, 0.45, 6.0, 10, 1, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
    dm = unreal.GeometryScript_Primitives.append_sphere_lat_long(dm, po, unreal.Transform(location=unreal.Vector(0, 0, 40.3)), 0.7, 6, 8, unreal.GeometryScriptPrimitiveOriginMode.CENTER)
    unreal.GeometryScript_MeshTransforms.rotate_mesh(dm, unreal.Rotator(pitch=-90.0, yaw=0.0, roll=0.0), unreal.Vector(0, 0, 0))
    unreal.GeometryScript_MeshTransforms.translate_mesh(dm, unreal.Vector(-10.0, 0, 0))   # grip 10 cm from the butt
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_nanite", False)
    opts.set_editor_property("enable_collision", False)
    sm, _ = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, PATH, opts)
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
sm = unreal.load_asset(PATH)
b = sm.get_bounding_box()
print("stick bounds", b.min, b.max)

MAT = "/Game/BeatBreaker/Props/KaneDrums/MI_DrumStick"
if not unreal.EditorAssetLibrary.does_asset_exist(MAT):
    mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_DrumStick", "/Game/BeatBreaker/Props/KaneDrums", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(0.72, 0.52, 0.30, 1.0))
    unreal.MaterialEditingLibrary.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
mi = unreal.load_asset(MAT)

kane = acts["Kane_StandIn"]
sk = kane.get_component_by_class(unreal.SkeletalMeshComponent)
sticks = []
for side in ("Right", "Left"):
    lab = "KaneStick_" + side[0]
    st = acts.get(lab)
    if st:
        eas.destroy_actor(st)
    hand = sk.get_socket_transform(side + "Hand", unreal.RelativeTransformSpace.RTS_WORLD)
    fore = sk.get_socket_transform(side + "ForeArm", unreal.RelativeTransformSpace.RTS_WORLD)
    d = hand.translation - fore.translation
    loc_dir = hand.rotation.unrotate_vector(d)
    loc_dir = loc_dir * (1.0 / max(loc_dir.length(), 0.001))
    rel_rot = M.make_rot_from_x(loc_dir)
    rel_loc = loc_dir * 7.0
    st = eas.spawn_actor_from_object(sm, hand.translation, unreal.Rotator(0, 0, 0))
    st.set_actor_label(lab)
    st.set_folder_path("BB/Added")
    st.static_mesh_component.set_material(0, mi)
    st.static_mesh_component.set_collision_profile_name("NoCollision")
    st.static_mesh_component.set_editor_property("cast_shadow", False)
    st.set_mobility(unreal.ComponentMobility.MOVABLE) if hasattr(st, "set_mobility") else st.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    st.attach_to_component(sk, side + "Hand", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    st.root_component.set_editor_property("relative_location", rel_loc)
    st.root_component.set_editor_property("relative_rotation", rel_rot)
    st.set_actor_hidden_in_game(True)
    sticks.append(st)
    print(lab, "dir(local)", loc_dir, "rot", rel_rot)


def add_list(act_label, prop, items):
    a = acts[act_label]
    cur = [x for x in list(a.get_editor_property(prop)) if x and not x.get_actor_label().startswith("KaneStick_")]
    a.set_editor_property(prop, cur + items)
    print(act_label, prop, [x.get_actor_label() for x in a.get_editor_property(prop)])


add_list("Act_StageCast", "show_actors", sticks)
add_list("Act_ReunionFreeKane", "show_actors", sticks)
add_list("Act_Reunion3", "hide_actors", sticks)
add_list("Act_RehearsalStart", "hide_actors", sticks)
# [AI] 끝
