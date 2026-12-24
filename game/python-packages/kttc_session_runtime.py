"""Process-local prototype authorization. Not a native MAS adapter.
Main-thread only. Never save this module's private state or call in prediction.
"""
import os
import store.kttc_storage as storage
import store.kttc_segmented as seg

_started = False
_head = None
_parent = None
_busy = False

def _result(status, value=None, detail=""):
    return (status, value, detail)

def _valid(value):
    return storage.valid_checkpoint(value, seg.MAX_REVISIONS)

def revoke():
    global _started, _head, _parent
    _started = True
    _head = None
    _parent = None

def authorize_startup(parent, startup_checkpoint, current_checkpoint):
    """One attempt per imported module lifetime. Adapter must supply actual
    startup-loaded marker at the appropriate lifecycle point, not a guess.
    """
    global _started, _head, _parent, _busy
    if _started or _busy:
        return _result("restart_required", detail="Startup authorization already attempted.")
    _started = True
    _busy = True
    try:
        if not _valid(startup_checkpoint) or not _valid(current_checkpoint) or startup_checkpoint != current_checkpoint:
            return _result("timeline_unconfirmed", detail="Loaded and current markers must match.")
        root = storage._root(parent)
        status, record, detail = seg.audit(os.path.dirname(root), startup_checkpoint)
        if status != "active" or seg._checkpoint(record) != startup_checkpoint:
            return _result(status if status != "active" else "invalid_data", detail=detail)
        _head = dict(startup_checkpoint)
        _parent = os.path.dirname(root)
        return _result("authorized", record, detail)
    except Exception:
        revoke()
        return _result("authorization_failed", detail="Startup verification raised an exception.")
    finally:
        _busy = False

def _check(parent, current_checkpoint):
    if _head is None:
        return _result("not_authorized", detail="Full startup authorization required.")
    if (not _valid(current_checkpoint) or current_checkpoint != _head or
            os.path.normcase(os.path.dirname(storage._root(parent))) != os.path.normcase(_parent)):
        revoke()
        return _result("restart_required", detail="Session scope or current marker changed.")
    return None

def read(parent, current_checkpoint):
    global _busy
    if _busy:
        return _result("busy")
    _busy = True
    try:
        failure = _check(parent, current_checkpoint)
        if failure:
            return failure
        status, record, detail = seg.inspect_quick(_parent, _head)
        if status != "quick_ok" or seg._checkpoint(record) != _head:
            revoke()
            return _result(status if status != "quick_ok" else "invalid_data", detail=detail)
        return _result("read_ok", record, detail)
    except Exception:
        revoke()
        return _result("session_failed", detail="Session read raised an exception.")
    finally:
        _busy = False

def commit(parent, current_checkpoint, expected_checkpoint, state):
    """Caller must retain the checkpoint of the read that produced state.
    On success return the new record; adapter must assign its checkpoint to
    its own native marker in memory before another operation. No forced save.
    """
    global _head, _busy
    if _busy:
        return _result("busy")
    _busy = True
    try:
        failure = _check(parent, current_checkpoint)
        if failure:
            return failure
        if not _valid(expected_checkpoint) or expected_checkpoint != _head:
            return _result("stale_proposal", detail="Proposal is not based on the current head.")
        status, record, detail = seg.commit(_parent, _head, state)
        if status != "committed":
            revoke()
            return _result(status, detail=detail)
        new_head = seg._checkpoint(record)
        if (new_head["profile_id"] != _head["profile_id"] or
                new_head["revision"] != _head["revision"] + 1 or
                record.get("previous_sha256") != _head["sha256"]):
            revoke()
            return _result("invalid_data", detail="Unexpected commit result.")
        _head = dict(new_head)
        return _result("committed", record, detail)
    except Exception:
        revoke()
        return _result("session_failed", detail="Commit raised an exception; inspect offline.")
    finally:
        _busy = False

def checkpoint():
    """Detached copy for adapter, not proof of current disk integrity."""
    return None if _head is None else dict(_head)
