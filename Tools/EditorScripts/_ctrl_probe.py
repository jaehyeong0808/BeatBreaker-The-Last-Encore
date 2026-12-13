import unreal
anim = unreal.load_asset("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo")
print([m for m in dir(anim) if "control" in m.lower() or "model" in m.lower()])
try:
    c = anim.get_editor_property("controller")
    print("controller prop", c)
except Exception as e:
    print("no controller prop", e)
print([m for m in dir(unreal.AnimDataController) if not m.startswith("_")][:200] if hasattr(unreal, "AnimDataController") else "no AnimDataController")
