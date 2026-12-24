# Keys to the City | Random conversation with a replay
#
# Copy this file into game/Submods/Keys/ in an installation with KTTC.
# Back up your save folder first. Use a unique .rpy filename and replace
# template_window_light everywhere in the file with your own name and a
# scene name, such as yourname_window_light, so it can't clash with
# someone else's scene. Use only letters, numbers, and underscores.
# This renames the first event, the replay, and the shared dialogue
# together. Keep those IDs stable after release so existing saves can
# find the right story.
#
# The day is measured from KTTC activation and The Door must be complete.
# Day 0 makes it eligible right away after that. Reaching the day puts
# the topic into MAS's random rotation. It may take time to come up.
# After its first completed play, the same dialogue can be opened from
# the player-selected Talk category below.

define kttc_template_window_light_day = 102
define kttc_template_window_light_title = "The Lights Across the Field"

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_template_window_light",
        prompt=kttc_template_window_light_title,
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_template_window_light_replay",
        prompt=kttc_template_window_light_title,
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init 10 python:
    # The third field is the ID to unlock when the first play is saved.
    kttc_events.RANDOM_TOPICS += (
        (
            "kttc_support_template_window_light",
            kttc_template_window_light_day,
            "kttc_support_template_window_light_replay",
        ),
    )
    # Refresh the menus immediately after completion.
    kttc_events.TOPIC_UNLOCKERS.add("kttc_support_template_window_light")

    # Optional story gate for the first play. Uncomment both lines.
    # kttc_events.PREREQUISITES["kttc_support_template_window_light"] = (
    #     "kttc_greeting_crossroads",)

label kttc_support_template_window_light:
    $ kttc_event_ticket = kttc_events.begin(
        "kttc_support_template_window_light", kttc_template_window_light_day, False)
    if kttc_event_ticket is None:
        return "no_unlock"

    call kttc_support_template_window_light_scene
    $ kttc_events.finish(kttc_event_ticket)
    return "no_unlock"

label kttc_support_template_window_light_replay:
    # The first event owns completion. Replays just play the dialogue.
    if kttc_events.replay_available(
        "kttc_support_template_window_light", kttc_template_window_light_day
    ):
        call kttc_support_template_window_light_scene
    return

label kttc_support_template_window_light_scene:
    # Write the story once here for both the first play and the replay.
    m 1eua "Across the field, I saw some houses."
    m 1fka "Is someone else living out here, with me, in the dark?"
    return
