# [AI: Claude, ChatGPT] 시작 - PIE 시험·장면 확인용 스크립트 초안 생성 후 팀원이 실행·검증
# During PIE: set light multipliers relative to original intensity (remembered across calls)
# STEPS "reset" | "set:PREFIX=0.5,PREFIX2=0" | "list:PREFIX" | "ev:<bias>" (post process exposure bias on all PP volumes)
import unreal, builtins
STEPS = "evrange:0.7,0.7"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
lights = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    c = a.get_component_by_class(unreal.LightComponent)
    if c:
        lights.append((a.get_actor_label(), c))
key = w.get_path_name()
if STEPS.startswith("init") or getattr(builtins, "_bb_light_key", None) != key:  # "init" = remember current intensities as originals
    builtins._bb_light_key = key
    builtins._bb_light_orig = {l: c.get_editor_property("intensity") for l, c in lights}
orig = builtins._bb_light_orig
for step in [s for s in STEPS.split(";") if s]:
    if step == "reset":
        for l, c in lights:
            if l in orig: c.set_intensity(orig[l])
        print("reset")
    elif step.startswith("set:"):
        for kv in step[4:].split(","):
            pre, m = kv.split("="); n = 0
            for l, c in lights:
                if l.startswith(pre) and l in orig:
                    c.set_intensity(orig[l] * float(m)); n += 1
            print("set", pre, m, "->", n, "lights")
    elif step.startswith("color:"):
        pre, rgb = step[6:].split("=")
        r, g, b = [int(v) for v in rgb.split("/")]
        for l, c in lights:
            if l.startswith(pre):
                c.set_light_color(unreal.LinearColor(r / 255.0, g / 255.0, b / 255.0, 1.0)); print("color", l, rgb)
    elif step.startswith("list:"):
        for l, c in lights:
            if l.startswith(step[5:]):
                print("  %-36s I=%.2f (orig %.2f)" % (l, c.get_editor_property("intensity"), orig.get(l, -1)))
    elif step.startswith("evrange:"):  # evrange:min,max  (min=max -> fixed exposure)
        lo, hi = [float(t) for t in step[8:].split(",")]
        for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PostProcessVolume):
            s = v.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_min_brightness", True); s.set_editor_property("auto_exposure_min_brightness", lo)
            s.set_editor_property("override_auto_exposure_max_brightness", True); s.set_editor_property("auto_exposure_max_brightness", hi)
            v.set_editor_property("settings", s)
            print("ev range", v.get_actor_label(), lo, hi)
    elif step.startswith("ev:"):
        for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PostProcessVolume):
            s = v.get_editor_property("settings")
            s.set_editor_property("override_auto_exposure_bias", True)
            s.set_editor_property("auto_exposure_bias", float(step[3:]))
            v.set_editor_property("settings", s)
            print("ev bias", v.get_actor_label(), step[3:])
# [AI] 끝
