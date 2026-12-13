import unreal
for how in ("ctor", "kw", "import"):
    try:
        if how == "ctor": t = unreal.TriangleID(5)
        elif how == "kw": t = unreal.TriangleID(id_value=5)
        else:
            t = unreal.TriangleID(); t.import_text("(IDValue=5)")
        print(how, t.id_value)
    except Exception as e:
        print(how, "ERR", e)