# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# Temporarily scale a material instance's EmissiveFactor (not saved). ARG "MatName=scale" or "MatName=restore"
import unreal, builtins
ARG = "BB___Archive_clearance=restore"
name, val = ARG.split("=")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = [a for a in ar.get_assets_by_path("/Game/BB_Layout", recursive=True) if str(a.asset_name) == name]
mi = assets[0].get_asset()
if not hasattr(builtins, "_bb_emis"):
    builtins._bb_emis = {}
if name not in builtins._bb_emis:
    builtins._bb_emis[name] = unreal.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mi, "EmissiveFactor")
o = builtins._bb_emis[name]
s = 1.0 if val == "restore" else float(val)
unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "EmissiveFactor", unreal.LinearColor(o.r * s, o.g * s, o.b * s, o.a))
unreal.MaterialEditingLibrary.update_material_instance(mi)
print(name, "emissive x", s, "path", mi.get_path_name())
# list parent's scalar params once for reference
print("scalars:", [str(p) for p in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mi)])
# [AI] 끝
