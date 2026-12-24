# Keys to the City | Player-selected conversation
#
# Copy this file into game/Submods/Keys/ in an installation with KTTC.
# Back up your save folder first. Use a unique .rpy filename and replace
# template_garden_chat everywhere in the file with your own name and a
# scene name, such as yourname_garden_chat, so it can't clash with
# someone else's scene. Use only letters, numbers, and underscores.
# Keep the event ID stable once released so existing saves remember
# that the conversation was seen.
#
# This topic appears under Talk > Hey, [your partner's name]...
# in the category you choose below. The prompt is what the player
# selects.
# The first eligible day is measured from KTTC activation. The Door
# must already be complete. Day 0 opens the topic right after that.

define kttc_template_garden_chat_day = 101

init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_support_template_garden_chat",
        prompt="How is the garden coming along?",
        category=["friends"],
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)

init 10 python:
    # Keep this entry so KTTC can enable the topic in the Talk menu.
    kttc_events.POOL_TOPICS += (
        ("kttc_support_template_garden_chat", kttc_template_garden_chat_day),
    )

    # Optional story gate. Uncomment and change the earlier event ID.
    # kttc_events.PREREQUISITES["kttc_support_template_garden_chat"] = (
    #     "kttc_greeting_crossroads",)

label kttc_support_template_garden_chat:
    # True lets the player pick the topic again after the first visit.
    $ kttc_event_ticket = kttc_events.begin(
        "kttc_support_template_garden_chat", kttc_template_garden_chat_day, True)
    if kttc_event_ticket is None:
        $ renpy.notify("This Keys to the City topic is unavailable right now.")
        return

    # Replace this dialogue and choice with your own conversation.
    m 1eua "I grew a tomato the other day~"
    menu:
        "Hell yeah.":
            m 1hua "Hell yeah~"
        "That's pretty metal.":
            m 1eub "I know right~"

    # Keep this after the last line so the first completed visit is saved.
    $ kttc_events.finish(kttc_event_ticket)
    return
