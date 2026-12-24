"""Safety copy made at startup before a recovery, and the checks that rely on it.
Live saves and history are only ever read here.
"""
import binascii
import hashlib
import json
import os
import renpy
import store.kttc_storage as storage
import store.kttc_segmented_recovery as recovery

SUFFIX = ".KTTC-recovery-archive"
VERSION = "KTTC recovery archive 1"
REQUEST_VERSION = "KTTC recovery request 2"
REQUEST = "KTTC-recovery-request.json"
MAX_MANIFEST_BYTES = 16384
MAX_NATIVE_BYTES = storage.MAX_OFFLINE_RECORD_BYTES


class ScopeChanged(ValueError):
    pass


def _normalized(path):
    if os.name == "nt" and isinstance(path, bytes):
        path = path.decode("mbcs")
    return os.path.normcase(os.path.normpath(path))


def discover_scope(parent):
    primary = _normalized(os.path.dirname(storage._root(parent)))
    fallback = _normalized(os.path.join(renpy.config.gamedir, "saves"))
    native = {}
    for location in renpy.loadsave.location.active_locations():
        if not isinstance(location, renpy.savelocation.FileLocation):
            raise ScopeChanged()
        folder = _normalized(os.path.dirname(storage._root(location.directory)))
        name = "primary" if folder == primary else "fallback"
        filename = _normalized(location.persistent)
        if folder not in (primary, fallback) or filename != os.path.join(folder, "persistent"):
            raise ScopeChanged()
        native[name] = filename
    if "primary" not in native:
        raise ScopeChanged()
    return {"primary": primary, "native": native}


def _archive_path(scope):
    primary = scope["primary"]
    archive = primary + SUFFIX
    if not os.path.basename(primary):
        raise ScopeChanged()
    for filename in scope["native"].values():
        folder = os.path.dirname(filename)
        if (folder == archive or folder.startswith(archive + os.sep)
                or archive.startswith(folder.rstrip(os.sep) + os.sep)):
            raise ScopeChanged()
    return archive


def _unique(path):
    return path + "." + binascii.hexlify(os.urandom(16)).decode("ascii")


def _request_path():
    basedir = _normalized(os.path.dirname(storage._root(renpy.config.basedir)))
    if _normalized(renpy.config.gamedir) != os.path.join(basedir, "game"):
        raise ScopeChanged()
    return basedir, os.path.join(basedir, REQUEST)


def _read_request(path):
    with storage._open_checked(path) as stream:
        data = stream.read(MAX_MANIFEST_BYTES + 1)
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("Existing recovery request is oversized.")
    value = json.loads(data.decode("utf-8"), object_pairs_hook=storage._unique_object)
    if (not isinstance(value, dict) or set(value) != set(("version", "game", "scope", "binding"))
            or value["version"] != REQUEST_VERSION):
        raise ValueError("An unrecognized file occupies the recovery request path.")
    return value


def write_request(parent, binding):
    """Ask the next startup to make one safety copy. Copies nothing itself."""
    scope = discover_scope(parent)
    _archive_path(scope)
    basedir, path = _request_path()
    payload = storage._canonical({"version": REQUEST_VERSION, "game": basedir,
                "scope": scope, "binding": binding}) + b"\n"
    if len(payload) > MAX_MANIFEST_BYTES:
        raise ValueError("Recovery request exceeds the size limit.")
    kind = storage._kind(path)
    if kind == "file":
        value = _read_request(path)
        if (value["game"] == basedir and value["scope"] == scope
                and value["binding"] == binding):
            return
        # An outdated request from this submod, such as one made before a move.
        os.unlink(path)
    elif kind != "missing":
        raise ValueError("Unsafe recovery request path.")
    candidate = _unique(path) + ".pending"
    try:
        storage._write_candidate(candidate, payload)
        storage._publish(candidate, path)
    except Exception:
        try:
            os.unlink(candidate)
        except (IOError, OSError):
            pass
        raise
    storage._sync_directory(basedir)


def _copy_file(source, target, limit, made):
    """Read the source only. The target must not exist."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    with storage._open_checked(source) as reader:
        fd = os.open(target, flags, 0o600)
        made.append((os.unlink, target))
        with os.fdopen(fd, "wb") as writer:
            total = 0
            for block in iter(lambda: reader.read(65536), b""):
                total += len(block)
                if total > limit:
                    raise ValueError("Recovery source exceeds the size limit.")
                writer.write(block)
            writer.flush()
            os.fsync(writer.fileno())


def _make_directory(path, made):
    os.mkdir(path, 0o700)
    made.append((os.rmdir, path))


def _copy_history(source, target, made):
    # recovery._evidence has already accepted this exact, one-level layout.
    _make_directory(target, made)
    for name in sorted(os.listdir(source)):
        path = os.path.join(source, name)
        copy = os.path.join(target, name)
        if storage._kind(path) != "directory":
            _copy_file(path, copy, MAX_NATIVE_BYTES, made)
            continue
        _make_directory(copy, made)
        for child in sorted(os.listdir(path)):
            _copy_file(os.path.join(path, child), os.path.join(copy, child),
                       MAX_NATIVE_BYTES, made)
        storage._sync_directory(copy)
    storage._sync_directory(target)


def _live_evidence(parent, scope):
    return (recovery._evidence(storage._root(parent)),
            dict((name, _native_digest(filename))
                 for name, filename in scope["native"].items()))


def _make_archive(parent, scope, binding):
    archive = _archive_path(scope)
    folder = os.path.dirname(archive)
    staged = _unique(archive) + ".pending"
    made = []
    try:
        before = _live_evidence(parent, scope)
        _make_directory(staged, made)
        for name, filename in sorted(scope["native"].items()):
            _make_directory(os.path.join(staged, name), made)
            _copy_file(filename, os.path.join(staged, name, "persistent"),
                       MAX_NATIVE_BYTES, made)
        root = storage._root(parent)
        copied = storage._root(os.path.join(staged, "primary"))
        _copy_history(root, copied, made)
        _copy_history(storage._checkpoint_root(root), storage._checkpoint_root(copied), made)
        manifest = os.path.join(staged, "scope.json")
        made.append((os.unlink, manifest))
        storage._write_candidate(manifest, storage._canonical(
            {"version": VERSION, "scope": scope, "binding": binding}) + b"\n")
        for name in scope["native"]:
            storage._sync_directory(os.path.join(staged, name))
        storage._sync_directory(staged)

        native = dict((name, _native_digest(os.path.join(staged, name, "persistent")))
                      for name in scope["native"])
        if ((recovery._evidence(copied), native) != before
                or _live_evidence(parent, scope) != before
                or discover_scope(parent) != scope):
            raise ValueError("Files changed while the safety copy was being made.")

        # Keep any earlier safety copy under its own name.
        if storage._kind(archive) == "directory":
            os.rename(archive, _unique(archive) + ".previous")
        if storage._kind(archive) != "missing":
            raise ValueError("The safety copy location is occupied.")
        os.rename(staged, archive)
    except Exception:
        # Remove only the unfinished copy created by this call.
        for remove, path in reversed(made):
            try:
                remove(path)
            except (IOError, OSError):
                pass
        raise
    storage._sync_directory(folder)


def fulfill_request(parent, binding):
    """Make the requested copy at startup. Returns False when none was asked for."""
    try:
        basedir, path = _request_path()
    except Exception:
        # write_request needs the same location, so no request can be waiting.
        return False
    kind = storage._kind(path)
    if kind == "missing":
        return False
    if kind != "file":
        raise ValueError("Unsafe recovery request path.")
    request = _read_request(path)
    # One request allows one attempt, so a failure cannot repeat every launch.
    os.unlink(path)
    storage._sync_directory(basedir)
    scope = discover_scope(parent)
    if request["game"] != basedir or request["scope"] != scope:
        raise ScopeChanged()
    if request["binding"] != binding:
        raise ValueError("The save changed after this request was made.")
    # The engine takes this lock for every persistent write.
    with renpy.savelocation.disk_lock:
        _make_archive(parent, scope, binding)
    return True


def _manifest(archive, scope, binding):
    storage._root(archive)
    with storage._open_checked(os.path.join(archive, "scope.json")) as stream:
        data = stream.read(MAX_MANIFEST_BYTES + 1)
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("Recovery manifest exceeds the size limit.")
    value = json.loads(data.decode("utf-8"), object_pairs_hook=storage._unique_object)
    if (not isinstance(value, dict) or set(value) != set(("version", "scope", "binding"))
            or value["version"] != VERSION or value["binding"] != binding):
        raise ValueError("Recovery manifest does not match the startup binding.")
    if value["scope"] != scope:
        raise ScopeChanged()
    return hashlib.sha256(data).hexdigest()


def _require_no_pending(filename):
    if any(storage._kind(filename + suffix) != "missing" for suffix in (".tmp", ".new")):
        raise ValueError("Native save has a pending file.")


def _native_digest(filename):
    _require_no_pending(filename)
    digest = hashlib.sha256()
    total = 0
    with storage._open_checked(filename) as stream:
        for block in iter(lambda: stream.read(65536), b""):
            total += len(block)
            if total > MAX_NATIVE_BYTES:
                raise ValueError("Native save exceeds the recovery size limit.")
            digest.update(block)
    _require_no_pending(filename)
    return digest.hexdigest()


def _snapshot(scope, binding):
    archive = _archive_path(scope)
    manifest = _manifest(archive, scope, binding)
    native = {}
    for name in scope["native"]:
        folder = os.path.join(archive, name)
        storage._root(folder)
        native[name] = _native_digest(os.path.join(folder, "persistent"))
    return {"scope": scope, "manifest": manifest, "native": native,
            "history": recovery._evidence(storage._root(os.path.join(archive, "primary")))}


def capture(parent, binding):
    """Called once before the pinned engine enters the splash screen."""
    scope = discover_scope(parent)
    proof = _snapshot(scope, binding)
    if (proof["history"] != recovery._evidence(storage._root(parent))
            or proof["native"] != {name: _native_digest(filename)
                                   for name, filename in scope["native"].items()}):
        raise ValueError("Recovery archive differs from the startup evidence.")
    if discover_scope(parent) != scope:
        raise ScopeChanged()
    return proof


def recheck(parent, binding, proof):
    """Keep the verified startup bytes pinned across ordinary native saves."""
    scope = discover_scope(parent)
    if scope != proof["scope"]:
        raise ScopeChanged()
    if (_snapshot(scope, binding) != proof
            or recovery._evidence(storage._root(parent)) != proof["history"]):
        raise ValueError("Recovery archive or live history changed.")
    for filename in scope["native"].values():
        _require_no_pending(filename)
        if storage._kind(filename) != "file":
            raise ValueError("Expected a native save file in each active location.")
    if discover_scope(parent) != scope:
        raise ScopeChanged()
