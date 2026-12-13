# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
import unreal, os
# Fight / live-monitor materials + new music import (2026-12-04).
#  M_BB_Ring      translucent unlit ring on the 100x100 plane: Color, Alpha, Thickness (fraction of radius), Fill
#  M_BB_HitFlash  translucent unlit overlay (fresnel rim + body): Color, Alpha
#  M_BB_LiveScreen unlit screen: Feed (texture object), Static, Brightness, Glitch, Time
#  SW_CyborgNinja / SW_VolatileReaction  (Kevin MacLeod, CC BY 4.0) -> /Game/BeatBreaker/Audio/Music
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
DIR = "/Game/BeatBreaker/Materials"


def new_material(name):
    path = DIR + "/" + name
    if eal.does_asset_exist(path):
        mat = eal.load_asset(path)
        mel.delete_all_material_expressions(mat)
    else:
        mat = at.create_asset(name, DIR, unreal.Material, unreal.MaterialFactoryNew())
    return mat


def scalar(mat, name, value, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", value)
    return e


def vector(mat, name, value, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", value)
    return e


def custom(mat, code, names, out_type, x, y, desc):
    c = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    c.set_editor_property("description", desc)
    ins = []
    for n in names:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", n)
        ins.append(ci)
    c.set_editor_property("inputs", ins)
    return c


F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3

# ---------------- Ring ----------------
RING_MASK = """
float r = length(UV - 0.5) * 2.0;
float edge = 1.0 - smoothstep(0.965, 1.0, r);
float th = max(Thickness, 0.005);
float ring = smoothstep(1.0 - th - 0.03, 1.0 - th, r) * edge;
float fill = Fill * edge * (0.45 + 0.55 * r * r);
return saturate(max(ring, fill));
"""
RING_EMIT = """
float r = length(UV - 0.5) * 2.0;
float edge = 1.0 - smoothstep(0.965, 1.0, r);
float th = max(Thickness, 0.005);
float ring = smoothstep(1.0 - th - 0.03, 1.0 - th, r) * edge;
float hot = smoothstep(1.0 - th * 0.5 - 0.02, 1.0 - th * 0.5, r) * edge;
float fill = Fill * edge * (0.45 + 0.55 * r * r);
return Color.rgb * (ring * 6.0 + hot * 6.0 + fill * 2.5) * Alpha;
"""
m = new_material("M_BB_Ring")
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property("two_sided", True)
uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -700, 0)
col = vector(m, "Color", unreal.LinearColor(1, 0.15, 0.1, 1), -700, 120)
alp = scalar(m, "Alpha", 1.0, -700, 300)
thk = scalar(m, "Thickness", 0.06, -700, 380)
fil = scalar(m, "Fill", 0.0, -700, 460)
emit = custom(m, RING_EMIT, ["UV", "Color", "Alpha", "Thickness", "Fill"], F3, -300, 0, "RingEmissive")
mask = custom(m, RING_MASK, ["UV", "Thickness", "Fill"], F1, -300, 300, "RingMask")
opa = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -80, 300)
for c_, ins in ((emit, [(uv, "UV"), (col, "Color"), (alp, "Alpha"), (thk, "Thickness"), (fil, "Fill")]),
                (mask, [(uv, "UV"), (thk, "Thickness"), (fil, "Fill")])):
    for src, pin in ins:
        mel.connect_material_expressions(src, "", c_, pin)
mel.connect_material_expressions(mask, "", opa, "A")
mel.connect_material_expressions(alp, "", opa, "B")
mel.connect_material_property(emit, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.connect_material_property(opa, "", unreal.MaterialProperty.MP_OPACITY)
mel.recompile_material(m)
eal.save_loaded_asset(m)

# ---------------- Hit flash overlay ----------------
FLASH_EMIT = """
float f = pow(1.0 - saturate(abs(dot(normalize(Parameters.WorldNormal), Parameters.CameraVector))), 2.2);
return Color.rgb * (1.2 + f * 8.0) * Alpha;
"""
FLASH_OPA = """
float f = pow(1.0 - saturate(abs(dot(normalize(Parameters.WorldNormal), Parameters.CameraVector))), 2.2);
return saturate((0.35 + 0.65 * f) * Alpha);
"""
m = new_material("M_BB_HitFlash")
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
col = vector(m, "Color", unreal.LinearColor(1, 1, 1, 1), -700, 0)
alp = scalar(m, "Alpha", 0.0, -700, 200)
emit = custom(m, FLASH_EMIT, ["Color", "Alpha"], F3, -300, 0, "FlashEmissive")
opa = custom(m, FLASH_OPA, ["Alpha"], F1, -300, 200, "FlashOpacity")
mel.connect_material_expressions(col, "", emit, "Color")
mel.connect_material_expressions(alp, "", emit, "Alpha")
mel.connect_material_expressions(alp, "", opa, "Alpha")
mel.connect_material_property(emit, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.connect_material_property(opa, "", unreal.MaterialProperty.MP_OPACITY)
mel.recompile_material(m)
eal.save_loaded_asset(m)

# ---------------- Live screen ----------------
SCREEN = """
float2 q = UV;
if (SwapUV > 0.5) q = q.yx;
if (FlipU > 0.5) q.x = 1.0 - q.x;
if (FlipV > 0.5) q.y = 1.0 - q.y;
float2 p = q;
float t = Time;
float band = floor(p.y * 90.0);
float h = frac(sin(band * 12.9898 + floor(t * 24.0) * 78.233) * 43758.5453);
p.x += (h - 0.5) * 0.14 * Glitch * step(0.8, h);
float roll = frac(sin(floor(t * 7.0) * 3.7) * 9.1);
p.y = frac(p.y + Glitch * 0.06 * step(0.9, roll) * (roll - 0.9) * 10.0);
float3 c = Texture2DSample(Tex, TexSampler, saturate(p)).rgb;
float sh = 0.007 * Glitch + 0.0015;
c.r = Texture2DSample(Tex, TexSampler, saturate(p + float2(sh, 0))).r;
c.b = Texture2DSample(Tex, TexSampler, saturate(p - float2(sh, 0))).b;
float n = frac(sin(dot(floor(q * float2(320.0, 180.0)) + floor(t * 30.0) * float2(17.13, 9.37), float2(12.9898, 78.233))) * 43758.5453);
float bars = 0.75 + 0.25 * sin((q.y + t * 0.6) * 18.0);
float3 st = float3(n, n, n) * bars;
c = lerp(c, st, saturate(Static));
float scan = 0.9 + 0.1 * sin(q.y * 220.0);
float2 d = q - 0.5;
float vig = saturate(1.25 - dot(d, d) * 2.2);
return c * scan * vig * Brightness * 2.2 + float3(0.004, 0.006, 0.012) * (1.0 - Brightness);
"""
m = new_material("M_BB_LiveScreen")
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -800, -100)
tex = mel.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, -800, 0)
tex.set_editor_property("parameter_name", "Feed")
tex.set_editor_property("texture", unreal.load_asset("/Engine/EngineResources/Black"))
pins = [(uv, "UV"), (tex, "Tex")]
y = 200
for n, v in (("Static", 0.0), ("Brightness", 0.05), ("Glitch", 0.0), ("Time", 0.0), ("SwapUV", 0.0), ("FlipU", 0.0), ("FlipV", 0.0)):
    pins.append((scalar(m, n, v, -800, y), n))
    y += 80
scr = custom(m, SCREEN, [p[1] for p in pins], F3, -300, 0, "LiveScreen")
for src, pin in pins:
    mel.connect_material_expressions(src, "", scr, pin)
mel.connect_material_property(scr, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(m)
eal.save_loaded_asset(m)

# ---------------- Music ----------------
MUS = "/Game/BeatBreaker/Audio/Music"
src_dir = os.path.join(unreal.Paths.project_dir(), "Tools", "Music_wav")
tasks = []
for f, n in (("CyborgNinja.wav", "SW_CyborgNinja"), ("VolatileReaction.wav", "SW_VolatileReaction")):
    if eal.does_asset_exist(MUS + "/" + n):
        continue
    t = unreal.AssetImportTask()
    t.filename = os.path.join(src_dir, f)
    t.destination_path = MUS
    t.destination_name = n
    t.automated = True
    t.save = True
    t.replace_existing = True
    tasks.append(t)
if tasks:
    at.import_asset_tasks(tasks)
for n in ("SW_CyborgNinja", "SW_VolatileReaction"):
    a = eal.load_asset(MUS + "/" + n)
    unreal.log("BBFA music %s -> %s %s" % (n, a, a.get_editor_property("duration") if a else "-"))
for n in ("M_BB_Ring", "M_BB_HitFlash", "M_BB_LiveScreen"):
    unreal.log("BBFA mat %s %s" % (n, eal.does_asset_exist(DIR + "/" + n)))
# [AI] 끝
