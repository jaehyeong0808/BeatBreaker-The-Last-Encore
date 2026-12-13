import unreal, builtins
st = builtins._bb_poster
try:
    unreal.unregister_slate_post_tick_callback(st["h"])
except Exception as e:
    print(e)
