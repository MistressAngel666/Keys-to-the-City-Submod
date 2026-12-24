"""KTTC integration candidate. Main-thread operations only.
Recovery may read native files for verification. The engine alone saves them.
"""
import datetime
import os
import sys
import store.kttc_storage as storage
import store.kttc_profile as profile
import store.kttc_recovery as recovery
import store.kttc_segmented as seg
import store.kttc_segmented_recovery as segmented_recovery
import kttc_recovery_archive as archive
import kttc_session_runtime as session

FIELD = "_kttc_binding"
GUARD = "_kttc_foundation_15e_initialized"
_NEWER_HISTORY = "Startup audit refused: timeline_newer"
_RECOVERY_REFUSAL = "KTTC could not verify this recovery. Keep your save and history files for review."
_BACKUP_REQUIRED = "KTTC needs a fresh safety copy before it can update the link."
_BACKUP_FAILED = "KTTC could not make the safety copy. Your save and history were not changed."
_SCOPE_CHANGED = "KTTC's save locations changed. Prepare a fresh safety copy for the current locations."
_CAPTURED = False
_START = None
_LEGACY = None
_SCOPE = None
_PARENT = None
_MODE = "not_started"
_REASON = "Startup capture not performed."
_PENDING = None
_WRITING = False
_ARCHIVE_CHECK = None

def _result(status, value=None, detail=""):
    return status, value, detail

def _legacy(persistent):
    value = getattr(persistent, "_kttc_state", None)
    if value is None:
        return None
    status, result, detail = recovery.preview_legacy(value)
    if status != "migration_preview":
        raise ValueError("Invalid legacy activation.")
    return result["activated_at_utc"]

def _binding(persistent):
    if (getattr(persistent, "_kttc_profile_id", None) is not None or
            getattr(persistent, "_kttc_timeline_checkpoint", None) is not None):
        raise ValueError("Earlier prototype markers require offline review.")
    value = getattr(persistent, FIELD, None)
    if value is None:
        return None
    if (not isinstance(value, storage._builtins.dict) or
            set(value) != set(("binding_version", "checkpoint", "legacy_utc")) or
            type(value["binding_version"]) is not storage._builtins.int or
            value["binding_version"] != 1 or
            not storage.valid_checkpoint(value["checkpoint"], seg.MAX_REVISIONS)):
        raise ValueError("Invalid binding.")
    stamp = value["legacy_utc"]
    if stamp is not None:
        storage._validate({"schema_version": storage.SCHEMA_VERSION,
            "revision": 1, "profile_id": value["checkpoint"]["profile_id"],
            "activated_at_utc": stamp}, seg.MAX_REVISIONS)
    return {"binding_version": 1, "checkpoint": dict(value["checkpoint"]),
            "legacy_utc": stamp}

def _make(cp, legacy):
    return {"binding_version": 1, "checkpoint": dict(cp), "legacy_utc": legacy}

def _suspend(reason):
    global _MODE, _REASON
    session.revoke()
    _MODE, _REASON = "suspended", reason
    return _result(_MODE, detail=reason)

def capture(persistent, guard=None):
    """Init-time memory only. Guard survives a Python module re-import.
    A second init in the same interpreter invalidates authorization.
    """
    global _CAPTURED, _START, _LEGACY, _MODE, _REASON
    if guard is None:
        guard = sys
    if _CAPTURED or getattr(guard, GUARD, False):
        return _suspend("Repeated initialization; full process restart required.")
    setattr(guard, GUARD, True)
    _CAPTURED = True
    try:
        _START = _binding(persistent)
        _LEGACY = _legacy(persistent)
        if _START is not None and _START["legacy_utc"] != _LEGACY:
            return _suspend("Legacy evidence and binding disagree.")
        _MODE, _REASON = "captured", "Awaiting explicit runtime verification."
        return _result(_MODE)
    except Exception:
        return _suspend("Unsupported or invalid startup binding/legacy evidence.")

def _parent(parent):
    return os.path.dirname(storage._root(parent))

def _check(persistent, parent):
    """No disk mutation. Validate native evidence on each explicit operation."""
    if _MODE == "suspended":
        return _result(_MODE, detail=_REASON)
    try:
        actual = _binding(persistent)
        legacy = _legacy(persistent)
        current_parent = _parent(parent)
        if legacy != _LEGACY:
            return _suspend("Legacy activation evidence changed.")
        if _PARENT is not None and os.path.normcase(current_parent) != os.path.normcase(_PARENT):
            return _suspend("Storage location changed.")
        expected = _START
        if _MODE == "pending_restart":
            expected = _PENDING
        elif _MODE == "active":
            cp = session.checkpoint()
            if cp is None:
                return _suspend("Session authorization unavailable.")
            expected = _make(cp, _LEGACY)
        if actual != expected:
            return _suspend("Native binding changed; restart/review required.")
        return _result("checked", actual)
    except Exception:
        return _suspend("Binding or storage scope could not be verified.")

def start(persistent, parent):
    """Explicit runtime operation, never init or screen prediction."""
    global _MODE, _REASON, _PARENT
    if not _CAPTURED or _MODE == "not_started":
        return _suspend("Startup capture unavailable.")
    check = _check(persistent, parent)
    if check[0] != "checked":
        return check
    if _MODE != "captured":
        return _result(_MODE, detail=_REASON)
    try:
        _PARENT = _parent(parent)
        if _START is None:
            status, record, detail = seg.audit(_PARENT, None)
            if status != "inactive":
                return _suspend("Existing or uncertain external history: " + status)
            _MODE = "legacy_available" if _LEGACY is not None else "inactive"
            _REASON = "Explicit enrollment required."
            return _result(_MODE, detail=_REASON)
        status, record, detail = session.authorize_startup(
            _PARENT, _START["checkpoint"], check[1]["checkpoint"])
        if status != "authorized":
            return _suspend(_NEWER_HISTORY if status == "timeline_newer" else "Startup audit refused: " + status)
        if _LEGACY is not None and record["activated_at_utc"] != _LEGACY:
            return _suspend("Migrated activation timestamp disagrees.")
        _MODE, _REASON = "active", "Full startup audit passed."
        return _result(_MODE, record, _REASON)
    except Exception:
        return _suspend("Startup verification failed.")

def enroll(persistent, parent, migrate=False):
    global _MODE, _REASON, _PENDING, _WRITING
    if _WRITING:
        return _result("busy")
    _WRITING = True
    try:
        status = start(persistent, parent)[0]
        if status != ("legacy_available" if migrate is True else "inactive"):
            return _result("enrollment_refused", detail="Enrollment not authorized.")
        # Recheck absence before creating, and seg.create itself refuses
        # either pre-existing directory. Do not adopt orphan history.
        if seg.audit(_PARENT, None)[0] != "inactive":
            return _suspend("External evidence appeared before enrollment.")
        stamp = _LEGACY if migrate is True else None
        if stamp is not None and datetime.datetime.strptime(
                stamp, "%Y-%m-%dT%H:%M:%S.%fZ") > datetime.datetime.utcnow():
            _REASON = "Legacy activation is in the future; correct the system clock before migration."
            return _result("clock_warning", detail=_REASON)
        status, record, detail = seg.create(_PARENT, profile._generate_profile_id(), stamp)
        if status != "created":
            return _suspend("Enrollment failed: " + status)
        if _check(persistent, parent)[0] != "checked":
            return _suspend("Native evidence changed during enrollment; external data preserved.")
        new = _make(seg._checkpoint(record), stamp)
        setattr(persistent, FIELD, new)
        if _binding(persistent) != new:
            return _suspend("Binding assignment could not be verified.")
        _PENDING = _make(new["checkpoint"], stamp)
        _MODE, _REASON = "pending_restart", "Close normally and relaunch; no forced save."
        return _result(_MODE, record, _REASON)
    except Exception:
        return _suspend("Enrollment failed; inspect external evidence offline.")
    finally:
        _WRITING = False

def read(persistent, parent):
    status, _, detail = start(persistent, parent)
    if status != "active":
        return _result(status, detail=detail)
    status, record, detail = session.read(_PARENT, session.checkpoint())
    if status != "read_ok":
        return _suspend("Operational check refused: " + status)
    return _result("read_ok", record, detail)

def commit(persistent, parent, expected, state):
    global _WRITING
    if _WRITING:
        return _result("busy")
    _WRITING = True
    try:
        # Do not replace the caller's expected token with a fresh token.
        checked, current_record, detail = read(persistent, parent)
        if checked != "read_ok":
            return _result("not_authorized", detail=detail)
        if datetime.datetime.strptime(current_record["activated_at_utc"],
                "%Y-%m-%dT%H:%M:%S.%fZ") > datetime.datetime.utcnow():
            return _result("clock_warning", detail="System clock precedes activation.")
        old = _make(session.checkpoint(), _LEGACY)
        status, record, detail = session.commit(_PARENT, old["checkpoint"], expected, state)
        if status == "stale_proposal":
            return _result(status, detail=detail)
        if status != "committed":
            return _suspend("Commit refused: " + status)
        # Check original native marker before writing the new binding.
        if _binding(persistent) != old or _legacy(persistent) != _LEGACY:
            return _suspend("Native evidence changed during commit; new revision preserved.")
        new = _make(session.checkpoint(), _LEGACY)
        setattr(persistent, FIELD, new)
        if _binding(persistent) != new:
            return _suspend("New binding not verified; new revision preserved.")
        return _result("committed", record, detail)
    except Exception:
        return _suspend("Commit or marker assignment failed; review required.")
    finally:
        _WRITING = False

def revoke_after_load():
    global _ARCHIVE_CHECK
    _ARCHIVE_CHECK = ("backup_required", None)
    return _suspend("Native save loaded; full process restart required.")

def cached_status():
    """No I/O; not a fresh verification or permission to commit."""
    return _MODE

def diagnostic(persistent, parent):
    # Diagnostics can revoke in-memory authority, but never write persistent or disk.
    status, record, detail = read(persistent, parent)
    if status != "read_ok":
        return status, "KTTC: " + (detail or status)
    stamp = datetime.datetime.strptime(record["activated_at_utc"], "%Y-%m-%dT%H:%M:%S.%fZ")
    now = datetime.datetime.utcnow()
    if now < stamp:
        return "clock_warning", "KTTC: System clock precedes activation."
    return "ok", "KTTC: Revision {}; elapsed days: {}; startup audit passed; quick check passed.".format(
        record["revision"], (now - stamp).days)


def recovery_available():
    return _MODE == "suspended" and _REASON == _NEWER_HISTORY


def capture_recovery_archive(persistent, parent):
    """Record a one-process proof before any normal in-game saving."""
    global _ARCHIVE_CHECK
    if _ARCHIVE_CHECK is not None:
        return
    _ARCHIVE_CHECK = ("backup_required", None)
    if _MODE != "captured" or _START is None:
        return
    requested = False
    try:
        if _binding(persistent) == _START and _legacy(persistent) == _LEGACY:
            requested = True
            requested = archive.fulfill_request(parent, _START)
            _ARCHIVE_CHECK = ("verified", archive.capture(parent, _START))
    except archive.ScopeChanged:
        _ARCHIVE_CHECK = ("scope_changed", None)
    except Exception:
        # Recovery remains unavailable. Normal startup can still audit its binding.
        if requested:
            _ARCHIVE_CHECK = ("backup_required", _BACKUP_FAILED)


def _recovery_parent(persistent, parent):
    if not recovery_available() or _START is None:
        raise ValueError("No recoverable startup mismatch.")
    current = _parent(parent)
    if (os.path.normcase(current) != os.path.normcase(_PARENT)
            or _binding(persistent) != _START or _legacy(persistent) != _LEGACY):
        raise ValueError("Startup binding or storage scope changed.")
    return current


def _archived_recovery(persistent, parent):
    current = _recovery_parent(persistent, parent)
    status, proof = _ARCHIVE_CHECK or ("backup_required", None)
    if status == "backup_required":
        return _result(status, detail=proof or _BACKUP_REQUIRED)
    if status == "scope_changed":
        return _result(status, detail=_SCOPE_CHANGED)
    try:
        plan = _recovery_plan(current)
        if plan is None:
            return _result("recovery_refused", detail=_RECOVERY_REFUSAL)
        archive.recheck(current, _START, proof)
    except archive.ScopeChanged:
        return _result("scope_changed", detail=_SCOPE_CHANGED)
    except Exception:
        return _result("backup_required", detail=_BACKUP_REQUIRED)
    plan["approval_token"] = storage._digest({"plan": plan, "archive": proof})
    return _result("review_required", plan)


def _recovery_plan(parent):
    status, plan, detail = segmented_recovery.review_reconciliation(parent, dict(_START["checkpoint"]))
    if status == "review_required" and (_LEGACY is None or _legacy_history_matches(parent, plan["target"])):
        return plan
    return None


def prepare_history_recovery(persistent, parent):
    if _WRITING:
        return _result("busy", detail=_RECOVERY_REFUSAL)
    try:
        current = _recovery_parent(persistent, parent)
        if _recovery_plan(current) is not None:
            _recovery_parent(persistent, parent)
            archive.write_request(current, _START)
            return _result("request_ready", detail="KTTC will make a safety copy the next time MAS starts. Close normally, start MAS again, then return to this topic.")
    except Exception:
        return _result("request_refused", detail="KTTC could not prepare the request. Keep your save and history files for review.")
    return _result("recovery_refused", detail=_RECOVERY_REFUSAL)


def review_history_recovery(persistent, parent):
    """Review an exact-ancestor mismatch without changing live evidence."""
    if _WRITING:
        return _result("busy", detail=_RECOVERY_REFUSAL)
    try:
        return _archived_recovery(persistent, parent)
    except Exception:
        return _result("recovery_refused", detail=_RECOVERY_REFUSAL)


def _legacy_history_matches(parent, target):
    status, record, detail = seg.audit(parent, target)
    return status == "active" and record["activated_at_utc"] == _LEGACY


def approve_history_recovery(persistent, parent, approval_token):
    """Apply the approved checkpoint in memory. A full restart must authorize it."""
    global _MODE, _REASON, _PENDING, _WRITING
    if _WRITING:
        return _result("busy", detail=_RECOVERY_REFUSAL)
    _WRITING = True
    try:
        status, plan, detail = _archived_recovery(persistent, parent)
        if status != "review_required":
            return _result(status, detail=detail)
        if plan["approval_token"] != approval_token:
            return _result("recovery_refused", detail=_RECOVERY_REFUSAL)
        _recovery_parent(persistent, parent)
        target = plan["target"]
        pending = _make(target, _LEGACY)
        setattr(persistent, FIELD, pending)
        if _binding(persistent) != pending:
            raise ValueError("Recovery binding could not be verified.")
        _PENDING = _make(target, _LEGACY)
        _MODE = "pending_restart"
        _REASON = "Close MAS normally, then start it again so KTTC can verify the recovered link."
        return _result(_MODE, dict(target), _REASON)
    except Exception:
        _suspend(_RECOVERY_REFUSAL)
        return _result("recovery_refused", detail=_RECOVERY_REFUSAL)
    finally:
        _WRITING = False
