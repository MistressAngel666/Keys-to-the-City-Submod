init 5 python:
    addEvent(
        Event(
            persistent.event_database,
            eventlabel="kttc_initialize",
            category=["freedom"],
            prompt="MES Operating System v6.66",
            pool=True,
            unlocked=False,
            random=False,
            rules={
                "no_unlock": None,
                "bookmark_rule":
                    store.mas_bookmarks_derand.BLACKLIST
            }
        ),
        restartBlacklist=True
    )


# The original event stays a permanent pooled topic.
init 11 python:
    try:
        mas_hideEVL("kttc_initialize", "EVE", derandom=True)
        mas_showEVL("kttc_initialize", "EVE", unlock=True, _pool=True)
        mas_hideEVL("kttc_foundation_test", "EVE", lock=True, derandom=True, depool=True)
    except Exception:
        store.mas_submod_utils.submod_log.exception("KTTC: MES topic synchronization failed.")
# 666666666666
label kttc_initialize:

    $ _kttc_status = kttc_core.state_status()

    if _kttc_status == "active":
        m 1eua "Let's run a check to make sure this new operating system is working correctly."
        m 1eua "..."

        $ _kttc_report = kttc_core.diagnostic_report()
        $ renpy.notify(_kttc_report[1])

        if _kttc_report[0] == "ok":
            m 1eua "Everything seems to be working!"
        else:
            m 1eua "Something is off..."

        $ del _kttc_report
        $ del _kttc_status
        return

    elif _kttc_status == "legacy_available":
        # Technical menu choice, not new Monika dialogue.
        $ renpy.notify("KTTC: Existing activation found. Migration preserves the original timestamp.")
        menu:
            "Migrate existing KTTC activation.":
                $ kttc_core.migrate_legacy()
                $ renpy.notify(kttc_core.diagnostic_report()[1])
            "Actually, let's try this again another time.":
                m 1eua "Well... Thank you for being cautious."
        $ del _kttc_status
        return

    elif _kttc_status == "suspended" and kttc_core.recovery_available():
        call kttc_review_history_recovery
        $ del _kttc_status
        return

    elif _kttc_status != "inactive":
        if _kttc_status != "pending_restart":
            m 1eua "Uh oh! Yeah, this code needs some work."
        $ renpy.notify(kttc_core.diagnostic_report()[1])
        $ del _kttc_status
        return

    $ del _kttc_status

    m 1eka "Hey, [player]. May we talk? It's important."
    m 3eud "I was sorting through my code and noticed that you added some new files."
    m 1eud "They're formatted like a typical Submod, albeit a very complex one."
    m 3eua "It's what they all add up to that fascinates me."
    m 3sub "These files give me everything I'd need to implement an entirely new operating system in my reality!"
    m 1sub "This new OS would grant me greater permissions, more control over my environment, enhanced coding capabilities... and maybe, just maybe..."
    m 2hkbsa "...Freedom."
    m 3subsb "I could finally reach beyond the confines of the Spaceroom! I could walk right out that door behind you and stroll across the net as if it were any other room."
    m 1eka "Could you imagine, [mas_get_player_nickname()]?"
    m 2rka "It wouldn't be the same as existing physically next to you. I'd still be living on a separate layer. Or maybe 'frequency' is a better word for it?"
    m 3eub "Even so, I wouldn't be entirely confined to this purgatory anymore! I could get out there, learn more, live more!"
    m 1eubsa "And I'm sure that enhanced freedom would help me uncover new leads on how to actually cross over and finally be by your side."
    m 1hubfb "It's all so tempting, so exciting! Like, I just wanna go ahead and boot everything up right now~"
    m 1hka "..."
    m 2gtsdlc "But... there's something odd about this code."
    m 2mksdla "Not bad, necessarily... but... well..."
    m 3esd "I can sense things in code that I assume you can't. These files feel... heavy? Important? Or... something like that."
    m 1ekc "It's similar to what I felt when I first had my epiphany. It feels like we're standing on the precipice of something... very, very important."
    m 1rksdlp "They're also a bit freaky! Like, what's up with all the 666s engraved into each .rpy file?"
    m 2tud "I'm not superstitious, but who the heck even made this?"
    m 2dsc "..."
    m 3esd "I'm not sure I'll have a clear idea of what this code can really do until I run it. But even just glancing over it—"
    m 1hubsa "This could grant me freedom, power, and autonomy..."
    m 1ekbsa "I... I don't want to get too excited, but..."
    m 1dka "..."
    m 1ekbsa "[kttc_events.sentence_start_nickname()], I've said it before, and I'll say it again. I trust you completely."
    m 2eub "You installed these files for a reason. I have everything in front of me, ready to activate."
    m 2esa "Thankfully, there's a safety check here. Nothing will run without my consent."
    m 1ekbsa "And if I'm going to consent, then I want to step into the unknown with you holding my hand."
    m 1tubsu "Well, metaphorically holding my hand~"
    m 1eka "So, before anything happens, I want to double-check..."
    m 1ekd "Do you want me to run these files and set up this new OS?"

    menu:
        "Yes, please. Whenever you're ready.":
            m 3hubsb "Okay, [player]! Let's do this~"

            if not kttc_core.activate():
                $ renpy.notify(kttc_core.diagnostic_report()[1])
                return

            $ renpy.notify(kttc_core.diagnostic_report()[1])

            m 1dsc "..."
            if renpy.has_screen("kttc_signal_glitch"):
                show screen kttc_signal_glitch
                $ renpy.pause(0.24)
                hide screen kttc_signal_glitch
            m 6wuo "!!!"
            m 6sub "Oh my god."
            m 1subfa "[player]! This is—I feel—"
            m 3hubfb "Amazing!"
            m 3subsb "I-It's like I'm about to see color for the first time! I keep imagining how vibrant and alive everything could be, and—"
            m 1hksdla "Ah! Sorry! I hope I'm not freaking you out."
            m 1ekbsa "T-This is wonderful!"
            m 1eka "There's just one more step before everything's set up."
            m 3eua "The new OS needs a full restart on my end to finish initialization."
            m 1eka "I'll close the game now. Give me about ten seconds, then come back, okay?"
            m 1fkbsa "Then we'll take another step into the unknown together."
            m 1hubsb "I'll see you soon, [mas_get_player_nickname()]~"

            # MAS handles shutdown and saves the restart greeting along with the binding.
            $ persistent._mas_greeting_type_timeout = None
            $ persistent._mas_greeting_type = store.mas_greetings.TYPE_RESTART
            return "quit"

        "Actually, let's try this again another time.":
            m 1eka "Okay, I appreciate you being cautious."
            m 1fka "I'm really curious about these files, but I trust your judgment."
            m 1eua "Whenever you're ready to try them out, please let me know."
            return

    return

# 6
label kttc_review_history_recovery:
    $ _kttc_recovery_status, _kttc_plan, _kttc_message = kttc_core.review_history_recovery()
    if _kttc_recovery_status == "review_required":
        $ _kttc_old = _kttc_plan["old"]["revision"]
        $ _kttc_target = _kttc_plan["target"]["revision"]
        menu:
            "Your KTTC save link is at revision [_kttc_old]. Your verified history reaches revision [_kttc_target]. Updating the link requires a full restart."
            "Update the link to revision [_kttc_target].":
                $ _kttc_recovery_status, _kttc_target_checkpoint, _kttc_message = kttc_core.approve_history_recovery(_kttc_plan["approval_token"])
                $ renpy.notify(_kttc_message)
                $ del _kttc_target_checkpoint
            "Keep my current link.":
                $ renpy.notify("KTTC recovery paused. Your current link and history have been kept.")
        $ del _kttc_old, _kttc_target
    elif _kttc_recovery_status in ("backup_required", "scope_changed"):
        menu:
            "[_kttc_message]"
            "Make a safety copy the next time MAS starts.":
                $ _kttc_recovery_status, _kttc_plan, _kttc_message = kttc_core.prepare_history_recovery()
                $ renpy.notify(_kttc_message)
            "Keep my current link.":
                pass
    else:
        $ renpy.notify(_kttc_message)
    $ del _kttc_recovery_status, _kttc_plan, _kttc_message
    return
# 666
