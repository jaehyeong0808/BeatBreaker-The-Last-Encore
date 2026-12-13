# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal
# Leon / Kane / Eve share leon_Skeleton. Make bone lengths come from each mesh (not from Leon-based animations),
# so Kane's and Eve's arms keep their own proportions. Uses the C++ helper UBBEditorFunctions.UseMeshProportions.
SK = "/Game/BeatBreaker/Characters/Leon/leon_Skeleton"
skel = unreal.load_asset(SK)
mesh = unreal.load_asset("/Game/BeatBreaker/Characters/Leon/leon") or None
names = []
for p in unreal.EditorAssetLibrary.list_assets("/Game/BeatBreaker/Characters", recursive=True, include_folder=False):
    a = p.split(".")[-1]
    if a in ("leon", "kane", "eve"):
        m = unreal.load_asset(p)
        if isinstance(m, unreal.SkeletalMesh):
            mesh = mesh or m
ref = mesh.get_editor_property("skeleton") if mesh else skel
bones = []
# bone names via a temporary component
comp = unreal.SkeletalMeshComponent()
comp.set_skeletal_mesh_asset(mesh) if hasattr(comp, "set_skeletal_mesh_asset") else comp.set_editor_property("skeletal_mesh_asset", mesh)
for i in range(comp.get_num_bones()):
    bones.append(str(comp.get_bone_name(i)))
root = bones[0]
hips = next((b for b in bones if b.lower().endswith("hips") or b.lower() == "pelvis"), bones[1])
n = unreal.BBEditorFunctions.use_mesh_proportions(skel, root, hips)
unreal.EditorAssetLibrary.save_loaded_asset(skel, False)
print("SKEL proportions: root %s hips %s changed %d bones (of %d)" % (root, hips, n, len(bones)))
# [AI] 끝
