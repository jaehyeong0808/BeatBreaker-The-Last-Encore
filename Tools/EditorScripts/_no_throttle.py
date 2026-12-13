import unreal
# Keep the editor running at full speed while minimised (tests through remote Python).
cls = unreal.load_class(None, "/Script/UnrealEd.EditorPerformanceSettings")
s = unreal.get_default_object(cls)
for n in ("throttle_cpu_when_not_foreground", "b_throttle_cpu_when_not_foreground", "ThrottleCPUWhenNotForeground", "bThrottleCPUWhenNotForeground"):
    try:
        s.set_editor_property(n, False)
        print("THROTTLE off via", n)
        break
    except Exception as e:
        pass
else:
    print("THROTTLE names:", [d for d in dir(s) if "hrottl" in d.lower()])
