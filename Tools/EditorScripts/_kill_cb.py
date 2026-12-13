import unreal
try:
    unreal.unregister_slate_post_tick_callback(st['h']); print('killed')
except Exception as e:
    print('kill failed', e)
