# Keys to the City | Rescue testimony
#
# Copy this file into game/Submods/Keys/ in an installation with KTTC.
# Back up your save folder first. Use a unique .rpy filename and replace
# template_rowan everywhere with your own name and a testimony name,
# such as yourname_rowan, so it can't clash with someone else's. Use
# only letters, numbers, and underscores. Keep the label ID stable after
# release so existing saves can find the testimony in their replay list.
#
# Enter the label ID, display title, and earliest day below. The day
# is measured from KTTC activation. "About the rescues..." opens
# after the Crossroads Rescue Team greeting. Day 0 makes the testimony
# available right away after that.
# The testimony is offered when the player asks for a new rescue
# update. It appears by title for replay after completion.

init 10 python:
    # Add to the existing rescue archive. Keep += and the trailing comma.
    kttc_rescue_stories += (
        ("kttc_rescue_template_rowan", "Rowan Testimony #1", 104),
    )

    # Optional prerequisite beyond the Rescue Team greeting.
    # kttc_events.PREREQUISITES["kttc_rescue_template_rowan"] = (
    #     "kttc_rescue_shell_3",)

label kttc_rescue_template_rowan:
    # Replace this sample with your own testimony.
    m 1eua "I have a little update from the rescue team."
    m 1fka "Rowan has settled in and asked me to tell you she's safe."
    m 1hua "She helped us put together a welcome basket for the next person we find."

    # The archive saves first completion when this label returns.
    # Put the return at the end of the testimony, including after choices.
    # False is the normal ending, without a MAS love bonus.
    return False
