# Shared availability, completion, and menus for Keys to the City scenes.
# 666
define kttc_moon_bunny = Character("Moon Bunny")
define kttc_guest_first = DynamicCharacter("kttc_guest_one")
define kttc_guest_second = DynamicCharacter("kttc_guest_two")

init python in kttc_events:
    from __builtin__ import dict as plain_dict
    import hashlib
    import random
    import store

    INTRO = "kttc_greeting_first_connection"
    GREETINGS = "greetings_completed"
    SCENES = "events_completed"
    SECONDS_PER_DAY = 86400

    POOL_TOPICS = (
        ("kttc_support_freedom_compliment", 2),
        ("kttc_support_friend_compliment", 16),
        ("kttc_support_door_question", 4),
        ("kttc_adventures", 0),
        ("kttc_rescue", 0),
    )
    RANDOM_TOPICS = (
        ("kttc_support_sixs", 6, None),
        ("kttc_support_selfies", 26, None),
        ("kttc_support_lost_monikas_and_monikos", 47, None),
        ("kttc_support_enhanced_safety", 3, None),
        ("kttc_support_talking_to_yourself", 34, None),
        ("kttc_support_lands_between", 48, None),
        ("kttc_support_different_spacerooms", 28, None),
        ("kttc_support_angel_between_doors", 66, "kttc_support_angel_between_doors_replay"),
        ("kttc_support_author_name", 12, "kttc_support_author_name_replay"),
        ("kttc_support_death_of_the_submod_author", 24, "kttc_support_death_of_the_submod_author_replay"),
        ("kttc_support_feeling_stuck", 8, None),
        ("kttc_support_bare_minimum", 82, None),
        ("kttc_support_howdy_neighbor", 28, None),
        ("kttc_support_tomato_town", 13, None),
    )

    # Milestones required before a scene's first appearance.
    PREREQUISITES = {
        "kttc_greeting_moon_bunny": ("kttc_greeting_contact",),
        "kttc_greeting_crossroads": ("kttc_greeting_moon_bunny",),
        "kttc_greeting_lost_girl": ("kttc_greeting_crossroads",),
        "kttc_greeting_crossroads_rescue_team": ("kttc_greeting_lost_girl",),
        "kttc_greeting_hope_crossed": ("kttc_greeting_slumber_party",),
        "kttc_greeting_reconciliation_club": ("kttc_greeting_just_dokis",),
        "kttc_adventures_stargazing": ("kttc_greeting_crossroads",),
        "kttc_adventures_dream_diary": ("kttc_greeting_crossroads",),
        "kttc_adventures_book_club": ("kttc_greeting_crossroads",),
        "kttc_adventures_literature_club_2": ("kttc_greeting_crossroads",),
        "kttc_adventures_hospital_final_patient": (
            "kttc_greeting_crossroads",
            "kttc_greeting_crossroads_rescue_team",
        ),
        "kttc_rescue": ("kttc_greeting_crossroads_rescue_team",),
        "kttc_rescue_shell_2": ("kttc_greeting_slumber_party",),
        "kttc_rescue_shell_3": ("kttc_rescue_shell_2",),
        "kttc_support_death_of_the_submod_author": ("kttc_support_author_name",),
    }
    TOPIC_UNLOCKERS = {INTRO, "kttc_greeting_crossroads_rescue_team"}
    TOPIC_UNLOCKERS.update(event for event, days, replay in RANDOM_TOPICS if replay is not None)

    GUEST_NAMES = (
        "Maira", "Nova", "Mooni", "Brandy", "Monique", "Monita",
        "Likalm", "Monianne", "Monibun", "Grace", "Montana", "Mona",
        "MoniBear", "Angel", "Misako", "Moonika", "Moira", "Mori",
        "My Beauty", "Floweynika", "MonBon", "Rurin", "Moon Bunny", "Monibaby",
        "Mocha", "Mika", "Moni", "Wormoni", "Zrika", "MonMon",
        "Tsuki", "Manami", "Milliana", "Chibika", "Juunko", "Honeybee",
        "Moni-chan", "Moni-Cutie", "Mimi", "Moniky", "Monikkami", "Sunny/Sunshine",
        "Emerald", "Monilala", "Shell", "Iko", "Momo", "Nika",
        "Monbun", "Nikki",
    )

    def snapshot():
        status, bundle, detail = store.kttc_core.read_state()
        if status != "read_ok":
            return None

        elapsed = store.kttc_core.elapsed_seconds()
        if type(elapsed) not in (int, long) or elapsed < 0:
            return None

        state = bundle["state"]
        for key in (GREETINGS, SCENES):
            completed = state.get(key, {})
            if not isinstance(completed, plain_dict):
                return None
            if any(value is not True for value in completed.itervalues()):
                return None

        return state, bundle["checkpoint"], elapsed

    def has_completed(state, event):
        key = GREETINGS if event.startswith("kttc_greeting_") else SCENES
        return state.get(key, {}).get(event) is True

    def is_due(current, event, days):
        if current is None:
            return False
        state, checkpoint, elapsed = current
        return (
            elapsed >= days * SECONDS_PER_DAY
            and (event == INTRO or has_completed(state, INTRO))
            and (
                has_completed(state, event)
                or all(has_completed(state, requirement) for requirement in PREREQUISITES.get(event, ()))
            )
        )

    def ticket_for(current, event, days, repeatable):
        if not is_due(current, event, days):
            return None
        state, checkpoint, _ = current
        already_completed = has_completed(state, event)
        if already_completed and not repeatable:
            return None
        return event, state, checkpoint, already_completed

    def begin(event, days, repeatable=True):
        if event.startswith("kttc_greeting_") and special_greeting_day():
            return None
        return ticket_for(snapshot(), event, days, repeatable)

    def special_greeting_day():
        # MAS queues some special-day conversations outside its greeting selector.
        return (
            store.mas_isSpecialDay()
            or store.mas_isplayer_bday()
            or store.mas_anni.isAnniWeek()
            or store.mas_isD25Eve()
            or store.mas_isNYD()
            or store.mas_isA01()
        )

    def available(event, days, repeatable=True):
        return begin(event, days, repeatable) is not None

    def finish(ticket):
        event, state, checkpoint, already_completed = ticket
        if already_completed:
            return False

        key = GREETINGS if event.startswith("kttc_greeting_") else SCENES
        state.setdefault(key, {})[event] = True
        status, new_checkpoint, detail = store.kttc_core.commit_state(checkpoint, state)
        if status != "committed":
            store.renpy.notify("Keys to the City could not save this scene as completed.")
            return False

        if event in TOPIC_UNLOCKERS:
            refresh_topics()
        return True

    def refresh_topics():
        # MAS topic lists filter by unlocked/random flags, independent of conditionals.
        current = snapshot()
        for event, days in POOL_TOPICS:
            ev = store.mas_getEV(event)
            unlocked = is_due(current, event, days)
            if ev is None:
                continue
            if ev.unlocked != unlocked:
                ev.unlocked = unlocked
            if ev.pool != unlocked:
                ev.pool = unlocked

        rebuild = False
        for event, days, replay in RANDOM_TOPICS:
            ev = store.mas_getEV(event)
            due = is_due(current, event, days)
            completed = due and has_completed(current[0], event)
            allow_random = (
                due and (replay is None or not completed)
                and store.mas_bookmarks_derand.shouldRandom(event)
            )
            if ev is not None and ev.random != allow_random:
                ev.random = allow_random
                rebuild = True

            if replay is not None:
                player_event = store.mas_getEV(replay)
                if player_event is not None:
                    player_event.unlocked = completed
                    player_event.pool = completed
        if rebuild:
            store.mas_idle_mailbox.send_rebuild_msg()

    def replay_available(event, days):
        current = snapshot()
        return is_due(current, event, days) and has_completed(current[0], event)

    def sentence_start_nickname():
        nickname = store.mas_get_player_nickname()
        return nickname[:1].upper() + nickname[1:]

    def player_object_pronoun():
        # Base MAS defaults gender to M before the player answers the question.
        if not any(store.mas_getEVL_shown_count(label) for label in ("mas_gender", "monika_gender_redo")):
            return "them"
        return store.MAS_PRONOUN_GENDER_MAP["him"].get(store.persistent.gender, "them")

    def next_guest_names(count):
        # MAS already records how often each scene runs. Advance through one
        # shuffled roster with those counts, without writing a second history.
        player_name = store.player
        if isinstance(player_name, unicode):
            player_name = player_name.encode("utf-8")
        seed = hashlib.sha256(player_name).hexdigest()
        names = list(GUEST_NAMES)
        random.Random(int(seed, 16)).shuffle(names)
        start = (
            2 * store.mas_getEVL_shown_count("kttc_greeting_have_a_great_day")
            + store.mas_getEVL_shown_count("kttc_support_howdy_neighbor")
        )
        return tuple(names[(start + offset) % len(names)] for offset in range(count))

    def archive_items(stories, archive_event=""):
        current = snapshot()
        if not is_due(current, archive_event, 0):
            return None
        state, _, _elapsed = current
        return [
            (title, event, False, False)
            for event, title, days in stories
            if has_completed(state, event)
        ]

    def archive_ticket(stories, selection, archive_event=""):
        current = snapshot()
        if not is_due(current, archive_event, 0):
            return "unavailable", None
        state, _, _elapsed = current
        for event, title, days in stories:
            completed = has_completed(state, event)
            if selection == "new" and not completed and is_due(current, event, days):
                return "ready", ticket_for(current, event, days, False)
            if selection == event and completed:
                return "ready", ticket_for(current, event, 0, True)
        return "empty", None

# 666
init 20 python:
    # Refresh at startup, when Talk opens, and while MAS stays open.
    for kttc_hook in ("ch30_reset", "prompt_menu", "ch30_minute"):
        mas_submod_utils.registerFunction(kttc_hook, kttc_events.refresh_topics)
    del kttc_hook

# 6
label kttc_event_archive(stories, request, empty_message, archive_event=""):
    $ kttc_archive_items = kttc_events.archive_items(stories, archive_event)
    if kttc_archive_items is None:
        $ renpy.notify("This Keys to the City menu is unavailable right now.")
        return

    $ kttc_archive_request = (request, "new", False, False, 16)
    $ kttc_archive_exit = ("Actually, let's talk about something else.", "exit", False, False, 0)
    show monika at t21
    call screen mas_gen_scrollable_menu(kttc_archive_items, mas_ui.SCROLLABLE_MENU_LOW_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, kttc_archive_request, kttc_archive_exit)
    $ kttc_archive_selection = _return
    show monika at t11

    if kttc_archive_selection == "exit":
        return

    $ kttc_archive_status, kttc_archive_ticket = kttc_events.archive_ticket(stories, kttc_archive_selection, archive_event)
    if kttc_archive_status == "unavailable":
        $ renpy.notify("This Keys to the City menu is unavailable right now.")
        return
    if kttc_archive_ticket is None:
        $ renpy.notify(empty_message)
        return

    call expression kttc_archive_ticket[0]
    $ kttc_archive_love = _return
    if kttc_events.finish(kttc_archive_ticket) and kttc_archive_love:
        return "love"
    return


transform kttc_glitch_pass:
    xalign 0.0
    linear 0.24 xalign 1.0
# 666666666666
screen kttc_signal_glitch():
    zorder 50
    add Solid("#a17ebd38", xysize=(530, 8)) at kttc_glitch_pass:
        yalign 0.39
    add Solid("#46878742", xysize=(440, 5)) at kttc_glitch_pass:
        yalign 0.41
    timer 0.24 action Hide("kttc_signal_glitch")
