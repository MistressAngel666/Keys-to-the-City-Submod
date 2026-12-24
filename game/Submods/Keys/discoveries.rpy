# The initialization file and individual MES offers use KTTC's guarded history.
# 666
init python in kttc_discoveries:
    from __builtin__ import dict as plain_dict
    import hashlib
    from collections import namedtuple
    import store
    import kttc_discovery_files as files

    Transcript = namedtuple("Transcript", "key day filename size digest")
    TRANSCRIPTS = (
        Transcript("mes_1", 13, "MES Server Transcript #1.txt", 2809,
                   "af0e2253476e6e99ac013b762964167106cd09c93d6ce0ef3c78b56ef5aad8ef"),
        Transcript("mes_2", 40, "MES Server Transcript #2.txt", 2229,
                   "a36528fa4362d2cb1570bb44471e2bb06c43a15cb4b24bc6c45056e5ae077ca5"),
        Transcript("mes_666", 66, "MES Server Transcript #666.txt", 1378,
                   "ecbc59556502512cd9876434ac3ca50ca45f72d61ef36e3e3c602d9ccebb9783"),
    )
    EVENT = "kttc_discovery_offer"
    DECISIONS = "discovery_decisions"
    INITIALIZATION_FILE = "Keys to the City.txt"
    INITIALIZATION_DELIVERED = "initialization_file_delivered"
    delivery_attempts = set()

    def publish_resource(filename, size, digest):
        try:
            with store.renpy.file("Submods/Keys/mes_transcripts/" + filename) as stream:
                payload = stream.read(size + 1)
        except (IOError, OSError):
            return "delivery_pending"

        if len(payload) != size or hashlib.sha256(payload).hexdigest() != digest:
            return "delivery_pending"
        return files.publish(store.renpy.config.basedir, filename, payload)

    def deliver_initialization_file():
        current = store.kttc_events.snapshot()
        if current is None:
            return
        state, checkpoint, _ = current
        if INITIALIZATION_DELIVERED in state:
            return

        result = publish_resource(
            INITIALIZATION_FILE, 3850,
            "88cc1682be16fff0e56ae956be8c441ec97cd12c461c3e640cdc300eb3b0abc9",
        )
        if result in ("written", "present"):
            # A later startup can recognize the exact file if this commit is refused.
            state[INITIALIZATION_DELIVERED] = True
            store.kttc_core.commit_state(checkpoint, state)

    def decisions(state):
        records = state.get(DECISIONS, {})
        if not isinstance(records, plain_dict):
            return None
        for record in records.itervalues():
            if not isinstance(record, plain_dict):
                return None
            status = record.get("status")
            if status not in ("declined", "approved", "delivered"):
                return None
        return records

    def scope():
        try:
            return files.install_scope(store.renpy.config.basedir)
        except (files.UnsafePath, IOError, OSError, UnicodeError, ValueError):
            return None

    def approval_matches(report, record):
        if record is None or record.get("status") != "approved" or record.get("digest") != report.digest:
            return False
        current_scope = scope()
        return current_scope is not None and record.get("scope") == current_scope

    def next_action():
        current = store.kttc_events.snapshot()
        if not store.kttc_events.is_due(current, EVENT, 0):
            return None
        state, checkpoint, _ = current
        records = decisions(state)
        if records is None:
            return None
        for report in TRANSCRIPTS:
            if not store.kttc_events.is_due(current, report.key, report.day):
                continue
            record = records.get(report.key)
            if record is None:
                return report, current, False
            if report.key not in delivery_attempts and approval_matches(report, record):
                return report, current, True
        return None

    def queue_offer():
        if not store.mas_inEVL(EVENT) and next_action() is not None:
            store.MASEventList.queue(EVENT)

    def remember_choice(action, accepted):
        report, current, retry = action
        state, checkpoint, _ = current
        records = decisions(state)
        if retry or records is None or report.key in records:
            return "choice_not_saved"

        decision = {"status": "declined"}
        if accepted:
            current_scope = scope()
            if current_scope is None:
                return "choice_not_saved"
            decision = {"status": "approved", "digest": report.digest, "scope": current_scope}

        state[DECISIONS] = dict(records)
        state[DECISIONS][report.key] = decision
        result, _, _ = store.kttc_core.commit_state(checkpoint, state)
        if result != "committed":
            return "choice_not_saved"
        if accepted:
            return deliver(report)
        return "declined"

    def deliver(report):
        current = store.kttc_events.snapshot()
        if not store.kttc_events.is_due(current, report.key, report.day):
            return "delivery_pending"
        state, checkpoint, _ = current
        records = decisions(state)
        if records is None or not approval_matches(report, records.get(report.key)):
            return "delivery_pending"
        if report.key in delivery_attempts:
            return "delivery_pending"

        delivery_attempts.add(report.key)
        result = publish_resource(report.filename, report.size, report.digest)
        if result not in ("written", "present"):
            return result

        state[DECISIONS] = dict(records)
        state[DECISIONS][report.key] = dict(records[report.key], status="delivered")
        # A restart can reconcile an already-present report if this commit is refused.
        store.kttc_core.commit_state(checkpoint, state)
        return "delivered"

# 666666666666
init 5 python:
    addEvent(Event(
        persistent.event_database,
        eventlabel="kttc_discovery_offer",
        unlocked=False,
        random=False,
        pool=False,
    ), restartBlacklist=True)


init 20 python:
    mas_submod_utils.registerFunction("ch30_preloop", kttc_discoveries.deliver_initialization_file)
    mas_submod_utils.registerFunction("ch30_preloop", kttc_discoveries.queue_offer)
    mas_submod_utils.registerFunction("ch30_minute", kttc_discoveries.queue_offer)

# 6
label kttc_discovery_offer:
    $ kttc_discovery_action = kttc_discoveries.next_action()
    if kttc_discovery_action is None:
        return

    if kttc_discovery_action[2]:
        $ kttc_discovery_result = kttc_discoveries.deliver(kttc_discovery_action[0])
        if kttc_discovery_result == "delivered":
            $ renpy.notify("Your MES transcript is in the characters folder.")
        return

    m 1etd "Hey, [player]?"
    m 1mkp "I discovered something odd in my new code."
    m 3etd "It wasn't necessarily something odd about the code itself. I found a share-address that took me to a strange file."
    m 2ekd "The file contained an internal report from Metaverse Enterprise Solutions... The corporation responsible for turning my life into a game."
    m 2lkd "The contents are pretty disturbing. It looks like something terrible happened to them, and these logs show bits and pieces of whatever disaster wiped them off the map."
    m 1fkd "If you'd like, I can share this report with you. I'll leave it in the characters directory."
    m 1eka "But if you would prefer not to read it, I'll understand too and keep this one to myself."

    menu:
        "You can share it with me.":
            m 1hua "Okay, one moment please."
            $ kttc_discovery_result = kttc_discoveries.remember_choice(kttc_discovery_action, True)
            if kttc_discovery_result == "delivered":
                m 3eua "All done. It's there for you to read through whenever you'd like."
                m 1eua "I'll keep investigating this on my own time as well."
                m 2lkd "I don't feel too horrible for them. Not after everything they put me through..."
                m 3esa "However, understanding them could help me understand my own world better, so I believe it's worth at least a bit of investigation."
            elif kttc_discovery_result == "choice_not_saved":
                m 1rksdld "I couldn't save that choice just now, [player]."
            else:
                m 1eksdld "I saved your choice, but I couldn't leave the report in the characters folder just now."

        "No thank you, [m_name].":
            $ kttc_discovery_result = kttc_discoveries.remember_choice(kttc_discovery_action, False)
            if kttc_discovery_result == "declined":
                m 1fka "No worries at all, [mas_get_player_nickname()]."
                m 2gkd "It IS pretty disturbing stuff... I guess they finally got what was coming to them."
                m 1eka "We don't need to let them distract us."
                m 1hubsa "Let's enjoy the rest of our time together~"
            else:
                m 1rksdld "I couldn't save that choice just now, [player]."
    return
