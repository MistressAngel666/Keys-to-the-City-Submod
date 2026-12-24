# KTTC 1.5E integration candidate. Do not install into personal MAS.
# Native values are small, plain data. Never clear legacy state.
default persistent._kttc_binding = None
default persistent._kttc_state = None
# 666666666666
init -10 python in kttc_core:
    import datetime
    import renpy
    import store
    import kttc_foundation_runtime as runtime
    import store.kttc_segmented as segmented
    import kttc_progression_proposal as progression

    # Persistent is loaded before init. Capture only; no storage I/O.
    runtime.capture(store.persistent)

    def _parent():
        return renpy.config.savedir

    def state_status():
        status, record, detail = runtime.read(store.persistent, _parent())
        return "active" if status == "read_ok" else status

    def is_active():
        return state_status() == "active"

    def activate():
        status, record, detail = runtime.enroll(store.persistent, _parent())
        return status == "pending_restart"

    def migrate_legacy():
        status, record, detail = runtime.enroll(store.persistent, _parent(), migrate=True)
        return status == "pending_restart"
    # 666
    def activated_at():
        status, record, detail = runtime.read(store.persistent, _parent())
        if status != "read_ok":
            return None
        return datetime.datetime.strptime(record["activated_at_utc"], "%Y-%m-%dT%H:%M:%S.%fZ")

    def elapsed_seconds():
        stamp = activated_at()
        if stamp is None:
            return None
        now = datetime.datetime.utcnow()
        if now < stamp:
            return None
        return int((now - stamp).total_seconds())

    def elapsed_days():
        seconds = elapsed_seconds()
        return None if seconds is None else seconds // 86400

    def diagnostic_report():
        return runtime.diagnostic(store.persistent, _parent())

    def read_state():
        # A detached state and its exact source checkpoint, not a saved authority.
        status, record, detail = runtime.read(store.persistent, _parent())
        if status != "read_ok":
            return status, None, detail
        return "read_ok", {
            "state": segmented.storage._snapshot(record.get("state", {})),
            "checkpoint": segmented._checkpoint(record)
        }, detail

    def preview_time_step(observed_utc, step_seconds):
        # Read the time cursor and its checkpoint from the same authorized revision.
        status, snapshot, detail = read_state()
        if status != "read_ok":
            return status, None, detail
        status, proposal = progression.propose_time_step(
            snapshot["state"].get("progression_cursor_utc"), observed_utc, step_seconds)
        if status == "proposal_ready":
            proposal["expected_checkpoint"] = snapshot["checkpoint"]
        return status, proposal, ""

    def check_time_checkpoint(expected_checkpoint):
        """Compare the proposal's source checkpoint with a fresh authorized read."""
        if not segmented.storage.valid_checkpoint(expected_checkpoint, segmented.MAX_REVISIONS):
            return "invalid_checkpoint", None, "A valid proposal checkpoint is required."
        status, snapshot, detail = read_state()
        if status != "read_ok":
            return status, None, detail
        if snapshot["checkpoint"] != expected_checkpoint:
            return "stale_proposal", None, "The KTTC checkpoint changed."
        return "proposal_current", None, ""

    def commit_state(expected_checkpoint, state):
        status, record, detail = runtime.commit(
            store.persistent, _parent(), expected_checkpoint, state)
        if status != "committed":
            return status, None, detail
        return status, segmented._checkpoint(record), detail

    def recovery_available():
        return runtime.recovery_available()

    def capture_recovery_archive():
        runtime.capture_recovery_archive(store.persistent, _parent())
    # 6
    def review_history_recovery():
        return runtime.review_history_recovery(store.persistent, _parent())

    def prepare_history_recovery():
        return runtime.prepare_history_recovery(store.persistent, _parent())

    def approve_history_recovery(approval_token):
        return runtime.approve_history_recovery(store.persistent, _parent(), approval_token)

    def revoke_after_load():
        runtime.revoke_after_load()

# Append KTTC's callbacks without replacing the engine's callbacks.
init 12 python:
    if kttc_core.capture_recovery_archive not in config.start_callbacks:
        config.start_callbacks.append(kttc_core.capture_recovery_archive)
    if kttc_core.revoke_after_load not in config.after_load_callbacks:
        config.after_load_callbacks.append(kttc_core.revoke_after_load)
