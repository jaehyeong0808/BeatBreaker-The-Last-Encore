import unreal
# Updates the song list in the in-game end credits (Act_Epilogue lines) in place, without re-running the story3 placement.
# 2026-12-04: + "Cyborg Ninja". 2026-12-05: + "Raving Energy (faster)" (tutorial) and "Shiny Tech" (Eve's rehearsal),
# split over two lines so the row stays short. 2026-12-06: + "Exhilarate" (the 2-on-1 finale) and the punch sounds
# (Kenney "Impact Sounds", CC0 - no credit required, credited anyway).
# 2026-12-06 (later): lobby / phone / credits moved to Exhilarate, the tutorial uses Raving Energy -> "MTA" and
# "EDM Detection Mode" are no longer played anywhere and leave the list (songs not used are not credited).
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
NEW = ("\"Exhilarate\"  ·  \"Bet You Can ver 2\"  ·  \"Cyborg Ninja\"\n"
       "             \"Shiny Tech\"  ·  \"Raving Energy (faster)\"\n")
OLDS = ["\"MTA\"  ·  \"Bet You Can ver 2\"  ·  \"EDM Detection Mode\"  ·  \"Exhilarate\"\n"
        "             \"Cyborg Ninja\"  ·  \"Raving Energy (faster)\"  ·  \"Shiny Tech\"\n",
        "\"MTA\"  ·  \"Bet You Can ver 2\"  ·  \"EDM Detection Mode\"\n"
        "             \"Cyborg Ninja\"  ·  \"Raving Energy (faster)\"  ·  \"Shiny Tech\"\n",
        "\"MTA\"  ·  \"Bet You Can ver 2\"  ·  \"EDM Detection Mode\"  ·  \"Cyborg Ninja\"\n",
        "\"MTA\"  ·  \"Bet You Can ver 2\"  ·  \"EDM Detection Mode\"\n"]
SFX = "효과음    Kenney — \"Impact Sounds\" (CC0)\n\n"
# 2026-12-12: area background music (music_area_apply) - 4 more Kevin MacLeod songs, edited (looped)
AREA = ("             \"Unwritten Return\"  ·  \"Spellbound\"\n"
        "             \"Lightless Dawn\"  ·  \"Dreams Become Real\"\n")
n = 0
for a in eas.get_all_level_actors():
    if a.get_actor_label() != "Act_Epilogue":
        continue
    lines = list(a.get_editor_property("lines"))
    for i in range(len(lines)):
        l = lines[i]
        t = l.get_editor_property("text")
        if "Kevin MacLeod" not in t:
            continue
        if "EDM Detection Mode" in t or "Exhilarate" not in t:
            for old in OLDS:
                if old in t:
                    t = t.replace(old, NEW)
                    n += 1
                    break
        if "Spellbound" not in t and NEW in t:
            t = t.replace(NEW, NEW + AREA)
            n += 1
        if "Impact Sounds" not in t and "극장 의자" in t:
            t = t.replace("극장 의자", SFX + "극장 의자", 1)
            n += 1
        l.set_editor_property("text", t)
        lines[i] = l
    a.modify()
    a.set_editor_property("lines", lines)
    for l in a.get_editor_property("lines"):
        if "Kevin MacLeod" in l.get_editor_property("text"):
            print("TEXT", l.get_editor_property("text"))
les.save_all_dirty_levels()
print("CREDITS patched", n)
