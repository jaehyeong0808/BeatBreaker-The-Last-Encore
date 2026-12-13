# Step 0: IK rigs for Manny and the Mixamo characters (auto retarget chains + auto FBIK). Run before char_retarget1/2/3.
import unreal
DEST = "/Game/BeatBreaker/Characters/Retarget"
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
old = "/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Land_Mixamo"
if eal.does_asset_exist(old):
    print("delete leftover", eal.delete_asset(old))

def get_or_create(name, cls, factory):
    p = DEST + "/" + name
    if eal.does_asset_exist(p):
        return unreal.load_asset(p)
    return at.create_asset(name, DEST, cls, factory)

def make_rig(name, mesh):
    rig = get_or_create(name, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    print(name, "auto retarget def:", c.apply_auto_generated_retarget_definition(), "auto fbik:", c.apply_auto_fbik())
    print("   root:", c.get_retarget_root(), "chains:", [str(ch.chain_name) for ch in c.get_retarget_chains()])
    eal.save_asset(rig.get_path_name())
    return rig

make_rig("IK_Manny", unreal.load_asset("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"))
make_rig("IK_Mixamo", unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon"))
