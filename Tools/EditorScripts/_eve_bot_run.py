import unreal, builtins
B = getattr(builtins, "_bb_bot", None)
F = getattr(builtins, "_bb_fbot", None)
for st in (B, F):
    if st and st.get("h"):
        unreal.unregister_slate_post_tick_callback(st["h"])
        st["h"] = None
errs = [l for l in B["log"] if l.startswith("ERR")]
print("eve log entries", len(B["log"]), "errors", len(errs), "first non-err", [l for l in B["log"] if not l.startswith("ERR")][:5])
print("eve fight state", B["f"].get_actor_label(), B["f"].get_state_name(), B["f"].get_section_index())
