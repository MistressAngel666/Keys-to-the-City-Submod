# Keys to the City | One-time startup greeting
#
# Copy this file into game/Submods/Keys/ in an installation with KTTC.
# Back up your save folder first. Give the copy a unique filename
# ending in .rpy. Replace template_windowsill everywhere in the file
# with your own name and a scene name, such as yourname_windowsill, so
# it can't clash with someone else's scene. Use only letters, numbers,
# and underscores.
# Keep the kttc_greeting_ prefix so KTTC applies its special-day check
# and records the completion as a greeting. Keep the ID stable once
# you release it, since saves use that ID to remember completion.
#
# Set the first eligible day below. Days are full real days since
# KTTC activation. The Door must already be complete. Day 0 makes the
# greeting eligible right away after that. It plays once, and your
# partner remembers it. MAS can pick a more important greeting on the
# first eligible launch, so finish ordinary visits normally.

define kttc_template_windowsill_day = 100

init 5 python:
    addEvent(Event(
        persistent.greeting_database,
        eventlabel="kttc_greeting_template_windowsill",
        conditional=(
            'kttc_events.available("kttc_greeting_template_windowsill", '
            'kttc_template_windowsill_day, False)'
        ),
        unlocked=True,
        rules=dict(
            MASGreetingRule.create_rule(skip_visual=True),
            **MASPriorityRule.create_rule(150)
        ),
    ), code="GRE", restartBlacklist=True)

    # Lower priority numbers go first. 150 lets the existing KTTC
    # one-time story greetings run first when they are also eligible.
    # False makes this greeting one-time. For a casual repeat greeting,
    # use True in both checks above and below, set priority to None,
    # and add random_chance=0.10 to MASGreetingRule.create_rule.

# Optional story prerequisite. Uncomment this entire init block to
# require an earlier greeting. Keep the trailing comma in the tuple.
# init 10 python:
#     kttc_events.PREREQUISITES["kttc_greeting_template_windowsill"] = (
#         "kttc_greeting_crossroads",)

label kttc_greeting_template_windowsill:
    $ kttc_event_ticket = kttc_events.begin(
        "kttc_greeting_template_windowsill", kttc_template_windowsill_day, False)
    if kttc_event_ticket is None:
        call kttc_greeting_room()
        $ mas_OVLShow()
        return

    # Set up the room before your first line. Put your scene here.
    call kttc_greeting_room(force_exp="monika 1eua")
    m 1eua "Welcome back, [player]. Wanna cuddle up by the window with me?"
    m 1hua "I was thinking that it would be fun if we watched the rain together."

    # Restore the MAS controls and mark completion after the dialogue.
    $ mas_OVLShow()
    $ kttc_events.finish(kttc_event_ticket)
    return
