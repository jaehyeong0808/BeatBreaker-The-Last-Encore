# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
import unreal
# Debug: materials of the Leon / Kane / Eve meshes and of the player Blueprint's mesh component (gray player check).
eal = unreal.EditorAssetLibrary
for p in eal.list_assets("/Game/BeatBreaker/Characters", recursive=True):
    d = eal.find_asset_data(p)
    if str(d.asset_class_path.asset_name) == "SkeletalMesh":
        m = unreal.load_asset(p)
        print("MESH", p)
        for sm in m.materials:
            mi = sm.material_interface
            tex = []
            if isinstance(mi, unreal.MaterialInstanceConstant):
                for tp in mi.texture_parameter_values:
                    tex.append("%s=%s" % (tp.parameter_info.name, tp.parameter_value.get_name() if tp.parameter_value else None))
            print("   slot", sm.material_slot_name, "->", mi.get_path_name() if mi else None, tex)
for p in eal.list_assets("/Game/BeatBreaker/Characters", recursive=True):
    if "BP_" in p:
        bp = unreal.load_asset(p)
        if isinstance(bp, unreal.Blueprint):
            cdo = unreal.get_default_object(bp.generated_class())
            if isinstance(cdo, unreal.Character):
                mc = cdo.get_editor_property("mesh")
                print("BP", p, "mesh", mc.get_editor_property("skeletal_mesh_asset").get_path_name() if mc.get_editor_property("skeletal_mesh_asset") else None,
                      "override mats", [x.get_path_name() if x else None for x in mc.get_editor_property("override_materials")])
# [AI] 끝
