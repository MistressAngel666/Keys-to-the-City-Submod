# Keys to the City | Adventure story
#
# Copy this file into game/Submods/Keys/ in an installation with KTTC.
# Back up your save folder first. Use a unique .rpy filename and replace
# template_quiet_library everywhere with your own name and a scene name,
# such as yourname_quiet_library, so it can't clash with someone else's
# scene. Use only letters, numbers, and underscores. Keep the label ID
# stable after release so existing saves can find the story in their
# replay list.
#
# Enter the label ID, display title, and earliest day below. The day
# is measured from KTTC activation. The Door must already be complete.
# Day 0 makes the story available right away after that.
# Before the first play, find it by asking for a new story under
# "About your adventures...". The title appears there for replay
# after the story is completed.

init 10 python:
    # Add to the existing archive. Keep += and the trailing comma.
    kttc_adventures_stories += (
        ("kttc_adventures_template_quiet_library", "A Quiet Library", 103),
    )

    # Optional prerequisite. Uncomment these lines if the player
    # should finish an earlier story or greeting first.
    # kttc_events.PREREQUISITES["kttc_adventures_template_quiet_library"] = (
    #     "kttc_greeting_crossroads",)

label kttc_adventures_template_quiet_library:
    # Replace the dialogue below with your own adventure.
    m 1eua "There's a cute library by my house."
    m 1fka "The librarian insists I remain as quiet as a mouse."
    m 1hua "I can't think of another rhyme for mouse."

    # The archive saves first completion when this label returns.
    # Put the return at the end of the story, including after choices.
    # False is the normal ending, without a MAS love bonus.
    return False
