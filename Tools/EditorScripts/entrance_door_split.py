import unreal
# L_A entrance (2026-12-05): the barn double door (SM_Door_01 = rail + both leaves in one mesh) swung as one slab.
# Split it into two leaves (SM_Door_Single_01, same pack/material) + a rail, and make Door_ToLobby slide them apart.
# Re-run safe: reuses Entrance_Door / Entrance_Door_R / Entrance_DoorRail.
# Geometry in the wall's local space (wall/door actor: (4680,-195,0), yaw 90, scale 1.3):
#   SM_Door_01 leaves span local x 0..290 (rail -50..350, top z ~320), door face sits at local y 20..39.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/BeatBreaker/Maps/L_A_EntrancePlaza")
S = 1.3
ORIGIN = unreal.Vector(4680, -195, 0)


def W(lx, ly, lz):
    # wall local -> world (yaw 90: local +X = world +Y, local +Y = world -X)
    return unreal.Vector(ORIGIN.x - ly * S, ORIGIN.y + lx * S, ORIGIN.z + lz * S)


def find(label):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


single = unreal.load_asset("/Game/AbandonedPowerPlant/Assets/Doors/SM_Door_Single_01")
cube = unreal.load_asset("/Engine/BasicShapes/Cube")
rust = unreal.load_asset("/Game/AbandonedPowerPlant/Assets/Doors/MI_Doors_01")
LEAF_Y = 32.0        # leaf thickness centre in front of the wall face (local)
ROT = unreal.Rotator(0, 0, 90)


def leaf(label, lx):
    a = find(label)
    if a is None:
        a = eas.spawn_actor_from_object(single, W(lx, LEAF_Y, 0), ROT)
        a.set_actor_label(label)
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_mobility(unreal.ComponentMobility.MOVABLE)
    smc.set_static_mesh(single)
    a.set_actor_location_and_rotation(W(lx, LEAF_Y, 0), ROT, False, True)
    a.set_actor_scale3d(unreal.Vector(S, S, S))
    a.set_folder_path("A/Entrance")
    return a


# Single leaf: local x 0..140 (pivot at its left edge). Two leaves side by side, meeting at local x 145.
left = leaf("Entrance_Door", 5.0)
right = leaf("Entrance_Door_R", 145.0)

# Rail: longer than the old one so the leaves still hang on it when open (slide 110 local each way).
rail = find("Entrance_DoorRail")
if rail is None:
    rail = eas.spawn_actor_from_object(cube, W(145, 22, 313), ROT)
    rail.set_actor_label("Entrance_DoorRail")
rail.set_actor_location_and_rotation(W(145, 22.5, 313), ROT, False, True)
rail.set_actor_scale3d(unreal.Vector(530 * S / 100, 5 * S / 100, 12 * S / 100))
rsm = rail.get_component_by_class(unreal.StaticMeshComponent)
rsm.set_material(0, rust)
rsm.set_collision_profile_name("NoCollision")
rail.set_folder_path("A/Entrance")

door = find("Door_ToLobby")
door.set_editor_property("door_mesh", left)
door.set_editor_property("door_mesh2", right)
door.set_editor_property("slide", True)
door.set_editor_property("slide_distance", 110 * S)
door.set_editor_property("open_time", 0.75)
# Movement / camera guide (bottom-left key caps, 흐름 3). One per map.
guide = find("ControlsGuide")
if guide is None:
    guide = eas.spawn_actor_from_class(unreal.BBControlsGuide, unreal.Vector(4000, 0, 100), unreal.Rotator(0, 0, 0))
    guide.set_actor_label("ControlsGuide")
guide.set_folder_path("A/Entrance")
guide.set_editor_property("done_flag", "controls_learned")
les.save_current_level()
print("ENTRANCE DOOR split: leaves", left.get_actor_location(), right.get_actor_location(), "rail", rail.get_actor_location())
