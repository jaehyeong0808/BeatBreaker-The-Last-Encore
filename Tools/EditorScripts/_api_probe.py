import unreal
for c in [unreal.IKRigController, unreal.IKRetargeterController, unreal.IKRetargetBatchOperation]:
    print("==", c.__name__)
    for n in dir(c):
        if not n.startswith("_") and n not in dir(unreal.Object):
            try:
                doc = getattr(c, n).__doc__ or ""
            except Exception:
                doc = ""
            print("  ", n, "::", doc.strip().split("\n")[0][:170])
