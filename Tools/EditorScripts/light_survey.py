# Lighting survey: markers, layout meshes + materials (base color factor), BBL_ lights
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = eas.get_all_level_actors()
print("== markers")
for a in sorted(acts, key=lambda a: a.get_actor_label()):
    lab = a.get_actor_label()
    if lab.startswith("MK_BB_"):
        l = a.get_actor_location(); print("  %-40s (%.0f, %.0f, %.0f)" % (lab, l.x, l.y, l.z))
print("== layout meshes")
mats = {}
for a in acts:
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        sm = smc.static_mesh
        if sm and "/BB_Layout/" in sm.get_path_name():
            names = []
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                if m:
                    names.append(m.get_name()); mats[m.get_path_name()] = m
            print("  %-32s %s" % (a.get_actor_label(), ", ".join(names)))
print("== materials")
for p, m in sorted(mats.items()):
    info = ""
    if isinstance(m, unreal.MaterialInstanceConstant):
        for v in m.get_editor_property("vector_parameter_values"):
            n = str(v.parameter_info.name)
            if "Color" in n or "Emissive" in n:
                c = v.parameter_value; info += " %s=(%.2f,%.2f,%.2f)" % (n, c.r, c.g, c.b)
        par = m.get_editor_property("parent")
        info = "[%s]%s" % (par.get_name() if par else None, info)
    print("  %-45s %s" % (m.get_name(), info))
print("== lights")
for a in sorted(acts, key=lambda a: a.get_actor_label()):
    lc = a.get_component_by_class(unreal.LightComponent)
    if lc and not isinstance(a, (unreal.DirectionalLight, unreal.SkyLight)):
        l = a.get_actor_location()
        if l.x > 7600:
            c = lc.get_editor_property("light_color")
            print("  %-34s (%5.0f,%5.0f,%4.0f) I=%7.1f col=(%d,%d,%d) %s" % (a.get_actor_label(), l.x, l.y, l.z, lc.get_editor_property("intensity"), c.r, c.g, c.b, lc.get_editor_property("mobility")))
