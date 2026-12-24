# Keys to the City -- profile-bound revision storage prototype (Milestone 1.5D.1).
init -20 python in kttc_storage:
    # KTTC storage foundation -- development only.
    # No I/O occurs until inspect_storage() or activate() is explicitly called.
    # The parent directory must be an isolated, existing local test directory.
    import os
    import stat
    import errno
    import json
    import hashlib
    import datetime
    import zipfile
    import zlib
    import struct

    try:
        import __builtin__ as _builtins
    except ImportError:
        import builtins as _builtins

    try:
        _string_type = _builtins.basestring
    except AttributeError:
        _string_type = _builtins.str

    SCHEMA_VERSION = 2  # Original enrollment record, unchanged.
    REVISION_SCHEMA = 3
    MAX_REVISIONS = 4096  # Development ceiling, not an indefinite history.
    MAX_LOOSE_REVISIONS = 256
    ARCHIVE = "history-prefix.zip"
    MAX_ARCHIVE_BYTES = 128 * 1024 * 1024
    MAX_OFFLINE_RECORD_BYTES = 64 * 1024 * 1024
    MAX_DEPTH = 12
    MAX_NODES = 4096
    try:
        _integer_types = (_builtins.int, _builtins.long)
    except AttributeError:
        _integer_types = (_builtins.int,)

    DIRECTORY = "KTTC-storage"
    CHECKPOINT_DIRECTORY = "KTTC-checkpoints"
    CHECKPOINT_PENDING = "checkpoint.pending"
    RECORD = "revision-0000000001.json"
    CANDIDATE = "activation.pending"
    LOCK = "write.lock"
    MAX_BYTES = 65536


    class _InvalidData(Exception):
        pass

    # 666
    class _UnsupportedVersion(Exception):
        pass


    def _result(status, record=None, detail=""):
        # All returned data is plain Python data. No open handles are returned.
        return (status, record, detail)


    _FILE_ATTRIBUTE_DIRECTORY = 0x10
    _FILE_ATTRIBUTE_REPARSE_POINT = 0x400
    _INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF


    def _windows_attributes(path):
        # The SDK's Python 2.7 lstat omits Windows reparse attributes.
        try:
            import ctypes
            if isinstance(path, _builtins.bytes):
                wide = path.decode("mbcs")
                if wide.encode("mbcs") != path:
                    raise ValueError("Path is not round-trippable.")
                path = wide

            query = getattr(_windows_attributes, "_query", None)
            if query is None:
                query = ctypes.WinDLL("kernel32", use_last_error=True).GetFileAttributesW
                query.argtypes = (ctypes.c_wchar_p,)
                query.restype = ctypes.c_uint32
                _windows_attributes._query = query
            ctypes.set_last_error(0)
            attributes = query(path)
        except (AttributeError, ImportError, OSError, TypeError, ValueError):
            raise _InvalidData("Windows file attributes could not be verified.")

        if attributes != _INVALID_FILE_ATTRIBUTES:
            return attributes
        error = ctypes.get_last_error()
        if error in (2, 3):  # ERROR_FILE_NOT_FOUND, ERROR_PATH_NOT_FOUND
            return None
        raise _InvalidData("Windows file attributes could not be verified (error {}).".format(error))


    def _reparse(info):
        # Available on modern Windows. Python 2.7 may not expose this field.
        return bool(getattr(info, "st_file_attributes", 0) & _FILE_ATTRIBUTE_REPARSE_POINT)


    def _plain_file_path(info):
        return (stat.S_ISREG(info.st_mode) and not _reparse(info)
                and (info.st_nlink == 1
                     or (os.name == "nt" and info.st_nlink == 0)))


    def _verify_handle(fd, path_info=None):
        # A zero link count on a legacy Windows *path* is not evidence of
        # safety. The actual open handle must report exactly one link.
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or _reparse(info)
                or info.st_nlink != 1):
            raise _InvalidData("File handle is not a verified single-link regular file.")
        if path_info is not None:
            # Legacy Windows path metadata may not contain an inode/device.
            # Compare identities only where reported; POSIX supplies both.
            if (path_info.st_ino and info.st_ino
                    and path_info.st_ino != info.st_ino):
                raise _InvalidData("File identity changed during opening.")
            if os.name == "posix" and path_info.st_dev != info.st_dev:
                raise _InvalidData("File device changed during opening.")
        return info


    def _open_checked(path):
        """Open a recognized file read-only and verify that very handle.
        Use a trusted, local directory. A path check cannot prevent
        concurrent replacement between validation and opening.
        """
        if os.name == "nt":
            attributes = _windows_attributes(path)
            if (attributes is None
                    or attributes & (_FILE_ATTRIBUTE_DIRECTORY | _FILE_ATTRIBUTE_REPARSE_POINT)):
                raise _InvalidData("Unsafe file path.")
        before = os.lstat(path)
        if not _plain_file_path(before):
            raise _InvalidData("Unsafe file path.")
        flags = (os.O_RDONLY | getattr(os, "O_BINARY", 0)
                 | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
        fd = os.open(path, flags)
        try:
            _verify_handle(fd, before)
            return os.fdopen(fd, "rb")
        except Exception:
            os.close(fd)
            raise


    def _kind(path):
        if os.name == "nt":
            attributes = _windows_attributes(path)
            if attributes is None:
                return "missing"
            if attributes & _FILE_ATTRIBUTE_REPARSE_POINT:
                return "unsafe"

        # Do not mistake permission errors for missing files.
        try:
            info = os.lstat(path)
        except OSError as exc:
            if exc.errno == errno.ENOENT:
                return "missing"
            raise
        if _reparse(info):
            return "unsafe"
        if stat.S_ISDIR(info.st_mode):
            return "directory"
        if not _plain_file_path(info):
            return "unsafe"
        if os.name == "nt" and info.st_nlink == 0:
            # Inspect metadata only, not contents. Actual reads independently
            # verify the handle they use. Never accept an unknown link count.
            try:
                with _open_checked(path):
                    pass
            except _InvalidData:
                return "unsafe"
        return "file"


    def _root(parent):
        # The effective save directory must already exist.
        if not isinstance(parent, _string_type) or not parent or "\x00" in parent:
            raise _InvalidData("Storage parent must be a valid absolute path.")
        if not os.path.isabs(parent):
            raise _InvalidData("Storage parent must be an absolute path.")
        parent = os.path.normpath(parent)
        if os.name == "nt":
            # Reject UNC and device namespaces. Drive-rooted paths only.
            drive, tail = os.path.splitdrive(parent)
            if (len(drive) != 2 or drive[1] != ":" or ":" in tail
                    or not tail.startswith("\\")):
                raise _InvalidData("Unsupported Windows save location.")
            directories = [parent]
            while directories[-1] != drive + "\\":
                directories.append(os.path.dirname(directories[-1]))
            # Check top-down before inspecting any path below a junction.
            for directory in reversed(directories):
                attributes = _windows_attributes(directory)
                if attributes is None or not attributes & _FILE_ATTRIBUTE_DIRECTORY:
                    raise _InvalidData("Storage parent must be an existing directory.")
                if attributes & _FILE_ATTRIBUTE_REPARSE_POINT:
                    raise _InvalidData("Save directory uses a Windows reparse point.")
        else:
            if _kind(parent) != "directory":
                raise _InvalidData("Storage parent must be an existing directory.")
            if os.path.normcase(os.path.realpath(parent)) != os.path.normcase(parent):
                raise _InvalidData("Save directory uses a redirected path.")
        return os.path.join(parent, DIRECTORY)

    # 666666666666
    def valid_profile_id(value):
        return (
            isinstance(value, _string_type)
            and len(value) == 32
            and all(ch in "0123456789abcdef" for ch in value)
        )


    def _canonical(value):
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True, allow_nan=False
        ).encode("ascii")


    def _unique_object(pairs):
        result = _builtins.dict()
        for key, value in pairs:
            if key in result:
                raise _InvalidData("Duplicate JSON key.")
            result[key] = value
        return result


    def _digest(record):
        return hashlib.sha256(_canonical(record)).hexdigest()


    def _valid_digest(value):
        return (
            isinstance(value, _string_type) and len(value) == 64
            and all(ch in "0123456789abcdef" for ch in value)
        )


    def _revision_name(number):
        return "revision-{:010d}.json".format(number)


    def _snapshot(value):
        # Copy into ordinary JSON data; reject unsupported types, cycles
        # (by depth limit), enormous inputs and ambiguous object keys.
        count = [0]

        def visit(item, depth):
            count[0] += 1
            if depth > MAX_DEPTH or count[0] > MAX_NODES:
                raise _InvalidData("Narrative state exceeds structure limits.")
            if item is None or type(item) is _builtins.bool:
                return item
            if type(item) in _integer_types:
                if not -2147483648 <= item <= 2147483647:
                    raise _InvalidData("Narrative integer out of range.")
                return item
            if isinstance(item, _string_type):
                if len(item) > 8192:
                    raise _InvalidData("Narrative string too long.")
                return item
            if isinstance(item, _builtins.list):
                return [visit(child, depth + 1) for child in item]
            if isinstance(item, _builtins.dict):
                result = _builtins.dict()
                for key, child in item.items():
                    if (not isinstance(key, _string_type) or not key
                            or len(key) > 128
                            or any(not 32 <= ord(ch) <= 126 for ch in key)):
                        raise _InvalidData("Narrative keys must be printable ASCII strings.")
                    result[key] = visit(child, depth + 1)
                return result
            raise _InvalidData("Unsupported narrative value type.")

        if not isinstance(value, _builtins.dict):
            raise _InvalidData("Narrative state must be an object.")
        return visit(value, 0)


    def revision_token(record, max_revisions=None):
        """Fingerprint for compare-and-commit. Not an authentication secret."""
        _validate(record, max_revisions)
        return _digest(record)


    def _validate(record, max_revisions=None):
        if max_revisions is None:
            max_revisions = MAX_REVISIONS
        if not isinstance(record, _builtins.dict):
            raise _InvalidData("Record is not an object.")
        version = record.get("schema_version")
        if type(version) is not _builtins.int or version < 1:
            raise _InvalidData("Invalid schema version.")
        if version not in (SCHEMA_VERSION, REVISION_SCHEMA):
            raise _UnsupportedVersion("Unsupported schema version.")
        base = set(("schema_version", "revision", "activated_at_utc", "profile_id"))
        number = record.get("revision")
        if type(number) is not _builtins.int or not 1 <= number <= max_revisions:
            raise _InvalidData("Invalid revision number.")
        if version == SCHEMA_VERSION:
            if number != 1 or set(record) != base:
                raise _InvalidData("Invalid original activation record.")
        else:
            if number < 2 or set(record) != base | set(("previous_sha256", "state")):
                raise _InvalidData("Invalid successor record.")
            if not _valid_digest(record["previous_sha256"]):
                raise _InvalidData("Invalid predecessor fingerprint.")
            _snapshot(record["state"])
        if not valid_profile_id(record["profile_id"]):
            raise _InvalidData("Invalid profile identifier.")
        stamp = record["activated_at_utc"]
        if not isinstance(stamp, _string_type):
            raise _InvalidData("Invalid activation timestamp type.")
        try:
            parsed = datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%S.%fZ")
            if parsed.strftime("%Y-%m-%dT%H:%M:%S.%fZ") != stamp:
                raise ValueError("Noncanonical timestamp.")
        except (ValueError, OverflowError):
            raise _InvalidData("Invalid UTC activation timestamp.")
        return record


    def _encode(record, max_revisions=None):
        _validate(record, max_revisions)
        envelope = {
            "record": record,
            "sha256": hashlib.sha256(_canonical(record)).hexdigest()
        }
        payload = _canonical(envelope) + b"\n"
        if len(payload) > MAX_BYTES:
            raise _InvalidData("Record exceeds storage size limit.")
        return payload

    # 6
    def _read(path, max_revisions=None):
        if _kind(path) != "file":
            raise _InvalidData("Record is missing or is not a regular single-link file.")
        with _open_checked(path) as stream:
            raw = stream.read(MAX_BYTES + 1)
        return _decode_record(raw, max_revisions)


    def _decode_record(raw, max_revisions=None):
        if len(raw) > MAX_BYTES:
            raise _InvalidData("Record exceeds storage size limit.")
        try:
            envelope = json.loads(
                raw.decode("utf-8"), object_pairs_hook=_unique_object
            )
            if not isinstance(envelope, _builtins.dict):
                raise _InvalidData("Invalid record envelope.")
            if set(envelope) != set(("record", "sha256")):
                raise _InvalidData("Unexpected or missing envelope fields.")
            record = envelope["record"]
            expected = hashlib.sha256(_canonical(record)).hexdigest()
            if envelope["sha256"] != expected:
                raise _InvalidData("Integrity checksum mismatch.")
            return _validate(record, max_revisions)
        except (ValueError, TypeError, OverflowError, RuntimeError) as exc:
            raise _InvalidData("Invalid JSON or record encoding: {}".format(exc))


    def _archive_records(path):
        """Read bounded ZIP prefix without extraction; canonical names only."""
        try:
            with _open_checked(path) as backing:
                if os.fstat(backing.fileno()).st_size > MAX_ARCHIVE_BYTES:
                    raise _InvalidData("Unsafe or oversized history archive.")
                with zipfile.ZipFile(backing, "r") as archive:
                    entries = archive.infolist()
                    if not 1 <= len(entries) < MAX_REVISIONS:
                        raise _InvalidData("Invalid archive entry count.")
                    for number, entry in enumerate(entries, 1):
                        if (entry.filename != _revision_name(number)
                                or entry.orig_filename != entry.filename
                                or entry.file_size > MAX_BYTES
                                or entry.flag_bits & 1
                                or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                            raise _InvalidData("Unexpected or oversized archive member.")
                        with archive.open(entry, "r") as stream:
                            raw = stream.read(MAX_BYTES + 1)
                        if len(raw) != entry.file_size:
                            raise _InvalidData("Archive member length mismatch.")
                        yield _decode_record(raw)
        except (zipfile.BadZipfile, EOFError, RuntimeError, ValueError,
                NotImplementedError, zlib.error, struct.error) as exc:
            raise _InvalidData("Invalid history archive: " + str(exc))


    def _scan_data(root, own_lock=False, records=None, fingerprints=None, review_candidate=False):
        kind = _kind(root)
        if kind == "missing":
            return _result("inactive", detail="No KTTC storage directory.")
        if kind != "directory":
            return _result("invalid_data", detail="Unsafe KTTC storage directory.")
        names = set(os.listdir(root))
        if LOCK in names and not own_lock:
            return _result("blocked", detail="Write lock present; operation may be in progress or interrupted.")
        if own_lock:
            if LOCK not in names or _kind(os.path.join(root, LOCK)) != "directory":
                return _result("blocked", detail="Write lock is missing or unsafe.")
            names.remove(LOCK)
        candidate_present = CANDIDATE in names
        if candidate_present:
            if not (own_lock and review_candidate):
                return _result("blocked", detail="Unfinished candidate preserved.")
            names.remove(CANDIDATE)
        if not names:
            if own_lock:
                return _result("inactive", detail="New directory under write lock.")
            return _result("missing_data", detail="Existing KTTC directory has no activation record.")
        loose = names - set((ARCHIVE,))
        if not loose or len(loose) > MAX_LOOSE_REVISIONS:
            return _result("invalid_data", detail="Missing loose head or loose revision entry limit exceeded.")

        def iter_records():
            if ARCHIVE in names:
                for archived in _archive_records(os.path.join(root, ARCHIVE)):
                    yield None, archived
            for name in sorted(loose):
                if (len(name) != len(RECORD) or not name.startswith("revision-")
                        or not name.endswith(".json") or not name[9:19].isdigit()):
                    raise _InvalidData("Unexpected storage entry.")
                yield name, _read(os.path.join(root, name))

        previous = None
        collected_bytes = 0
        for number, pair in enumerate(iter_records(), 1):
            name, record = pair
            if number > MAX_REVISIONS or (name is not None and name != _revision_name(number)):
                return _result("invalid_data", detail="Unexpected entry or gap in revision chain.")
            if record["revision"] != number:
                raise _InvalidData("Filename and revision disagree.")
            if previous is not None:
                if (record["profile_id"] != previous["profile_id"]
                        or record["activated_at_utc"] != previous["activated_at_utc"]
                        or record["previous_sha256"] != _digest(previous)):
                    raise _InvalidData("Revision chain or immutable fields disagree.")
            previous = record
            if records is not None:
                collected_bytes += len(_encode(record))
                if collected_bytes > MAX_OFFLINE_RECORD_BYTES:
                    raise _InvalidData("Offline review memory budget exceeded.")
                records.append(record)
            if fingerprints is not None:
                fingerprints.append(checkpoint_for(record))
        expected = names | (set((LOCK,)) if own_lock else set())
        if candidate_present:
            expected.add(CANDIDATE)
        if set(os.listdir(root)) != expected:
            return _result("blocked", detail="Directory changed during inspection.")
        return _result("active", previous, "Revision chain validated on disk.")

    # 666
    def checkpoint_for(record, max_revisions=None):
        """Small independent head identity; no narrative payload."""
        return {
            "profile_id": record["profile_id"],
            "revision": record["revision"],
            "sha256": revision_token(record, max_revisions)
        }


    def valid_checkpoint(value, max_revisions=None):
        if max_revisions is None:
            max_revisions = MAX_REVISIONS
        return (
            isinstance(value, _builtins.dict)
            and set(value) == set(("profile_id", "revision", "sha256"))
            and valid_profile_id(value["profile_id"])
            and type(value["revision"]) is _builtins.int
            and 1 <= value["revision"] <= max_revisions
            and _valid_digest(value["sha256"])
        )


    def _checkpoint_root(root):
        return os.path.join(os.path.dirname(root), CHECKPOINT_DIRECTORY)


    def _checkpoint_name(number):
        return "head-{:010d}.json".format(number)


    def _checkpoint_bytes(value, max_revisions=None):
        if not valid_checkpoint(value, max_revisions):
            raise _InvalidData("Invalid checkpoint.")
        return _canonical({"checkpoint": value, "sha256": _digest(value)}) + b"\n"


    def _read_checkpoint(path, max_revisions=None):
        if _kind(path) != "file":
            raise _InvalidData("Unsafe checkpoint file.")
        with _open_checked(path) as stream:
            raw = stream.read(2049)
        if len(raw) > 2048:
            raise _InvalidData("Checkpoint exceeds size limit.")
        try:
            envelope = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
            if (not isinstance(envelope, _builtins.dict)
                    or set(envelope) != set(("checkpoint", "sha256"))):
                raise _InvalidData("Invalid checkpoint envelope.")
            value = envelope["checkpoint"]
            if not valid_checkpoint(value, max_revisions) or envelope["sha256"] != _digest(value):
                raise _InvalidData("Invalid checkpoint or checksum.")
            return value
        except (ValueError, TypeError, OverflowError, RuntimeError) as exc:
            raise _InvalidData("Invalid checkpoint encoding: {}".format(exc))


    def _read_checkpoints(root):
        """Read-only evidence inspection; does not authorize progression."""
        folder = _checkpoint_root(root)
        kind = _kind(folder)
        if kind == "missing":
            return "absent", [], "No independent checkpoint directory."
        if kind != "directory":
            return "checkpoint_invalid", [], "Unsafe checkpoint directory."
        names = set(os.listdir(folder))
        if CHECKPOINT_PENDING in names:
            return "blocked", [], "Unfinished checkpoint candidate preserved."
        if not names:
            return "checkpoint_missing", [], "Empty checkpoint directory."
        if len(names) > MAX_REVISIONS:
            return "checkpoint_invalid", [], "Checkpoint entry limit exceeded."
        values = []
        try:
            for number, name in enumerate(sorted(names), 1):
                if name != _checkpoint_name(number):
                    raise _InvalidData("Unexpected entry or gap in checkpoints.")
                value = _read_checkpoint(os.path.join(folder, name))
                if (value["revision"] != number or
                        (values and value["profile_id"] != values[0]["profile_id"])):
                    raise _InvalidData("Checkpoint number or profile differs.")
                values.append(value)
        except _InvalidData as exc:
            return "checkpoint_invalid", [], str(exc)
        if set(os.listdir(folder)) != names:
            return "blocked", [], "Checkpoint directory changed during inspection."
        return "ok", values, "Checkpoint records validated."


    def _scan(root, own_lock=False):
        records = []
        status, head, detail = _scan_data(root, own_lock, fingerprints=records)
        if status not in ("inactive", "missing_data", "active"):
            return _result(status, detail=detail)
        cstatus, checkpoints, cdetail = _read_checkpoints(root)
        if cstatus not in ("absent", "ok"):
            return _result(cstatus, detail=cdetail)
        if not records:
            if checkpoints:
                return _result("checkpoint_ahead", detail="Checkpoint evidence exists but narrative records are missing.")
            return _result(status, detail=detail)
        if cstatus == "absent":
            return _result("checkpoint_missing", detail="History has no independent checkpoints; no automatic adoption.")
        for record, checkpoint in zip(records, checkpoints):
            if record != checkpoint:
                return _result("checkpoint_mismatch", detail="Narrative and checkpoint fingerprints differ.")
        if len(checkpoints) > len(records):
            return _result("checkpoint_ahead", detail="Checkpoint evidence is newer than narrative history; possible interrupted commit or lost suffix.")
        if len(checkpoints) < len(records):
            return _result("checkpoint_behind", detail="Narrative history exceeds its checkpoint evidence.")
        return _result("active", head, "Narrative chain and independent checkpoints match.")


    def _write_checkpoint(root, record):
        """Write-ahead evidence: caller holds primary lock. Never overwrite."""
        folder = _checkpoint_root(root)
        if _kind(folder) == "missing":
            if record["revision"] != 1:
                raise _InvalidData("Checkpoint directory disappeared.")
            os.mkdir(folder, 0o700)
            _sync_directory(os.path.dirname(folder))
        if _kind(folder) != "directory":
            raise _InvalidData("Unsafe checkpoint directory.")
        value = checkpoint_for(record)
        pending = os.path.join(folder, CHECKPOINT_PENDING)
        final = os.path.join(folder, _checkpoint_name(record["revision"]))
        _write_candidate(pending, _checkpoint_bytes(value))
        if _read_checkpoint(pending) != value:
            raise _InvalidData("Checkpoint candidate verification failed.")
        _publish(pending, final)
        _sync_directory(folder)
        if _read_checkpoint(final) != value:
            raise _InvalidData("Published checkpoint verification failed.")


    def inspect_storage(parent):
        """
        Read-only inspection. Returns (status, record_or_None, detail).
        No directories or files are created, removed or repaired.
        """
        try:
            root = _root(parent)
            result = _scan(root)
            # Recheck for a cooperative writer that started during inspection.
            if _kind(root) == "directory" and _kind(os.path.join(root, LOCK)) != "missing":
                return _result("blocked", detail="Write lock present.")
            return result
        except _UnsupportedVersion as exc:
            return _result("unsupported_version", detail=str(exc))
        except _InvalidData as exc:
            return _result("invalid_data", detail=str(exc))
        except (IOError, OSError) as exc:
            return _result("storage_error", detail=str(exc))


    def _sync_directory(path):
        # Python 2.7 has no portable Windows directory-fsync API.
        # File fsync is still required on Windows.
        if os.name != "posix":
            return False
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        fd = os.open(path, flags)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        return True

    # 6
    def _write_candidate(path, payload):
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        flags |= getattr(os, "O_BINARY", 0)
        fd = os.open(path, flags, 0o600)
        try:
            _verify_handle(fd)
            stream = os.fdopen(fd, "wb")
        except Exception:
            os.close(fd)
            raise
        with stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())


    def _publish(candidate, final):
        # No replacement of committed files. POSIX link fails if final exists;
        # Windows rename fails if final exists. No unsafe fallback.
        if os.name == "posix":
            os.link(candidate, final)
            # A crash before unlink leaves two links and the lock; fail closed.
            os.unlink(candidate)
        elif os.name == "nt":
            os.rename(candidate, final)
        else:
            raise OSError(errno.ENOSYS, "Unsupported publication platform.")


    def activate(parent, profile_id):
        """
        Low-level publication of revision 1, bound to profile_id.
        Gameplay must use the profile layer, not this function directly.
        Explicit calls only; never call from init, screen prediction or rollback.
        Returns (status, record_or_None, detail). Only 'created' is a new commit.
        A failure after locking retains the lock and any candidate for inspection.
        """
        acquired = False
        try:
            if not valid_profile_id(profile_id):
                raise _InvalidData("Invalid profile identifier.")
            root = _root(parent)
            initial = _scan(root)
            if initial[0] != "inactive":
                if initial[0] == "active" and initial[1]["profile_id"] != profile_id:
                    return _result("profile_mismatch", detail="Existing record belongs to a different identifier.")
                return initial

            if _kind(root) != "missing":
                return _result("missing_data", detail="Existing empty KTTC directory; new activation refused.")

            try:
                os.mkdir(root, 0o700)
            except OSError as exc:
                if exc.errno != errno.EEXIST:
                    raise
                return _result("blocked", detail="Storage directory appeared during activation.")
            if _kind(root) != "directory":
                return _result("invalid_data", detail="Unsafe KTTC storage directory.")

            lock = os.path.join(root, LOCK)
            try:
                os.mkdir(lock, 0o700)
            except OSError as exc:
                if exc.errno == errno.EEXIST:
                    return _result("blocked", detail="Another or interrupted writer holds the lock.")
                raise
            acquired = True

            # Recheck under the lock, not just before acquiring it.
            current = _scan(root, own_lock=True)
            if current[0] != "inactive":
                os.rmdir(lock)
                acquired = False
                if current[0] == "active" and current[1]["profile_id"] != profile_id:
                    return _result("profile_mismatch", detail="Existing record belongs to a different identifier.")
                return current

            # Persist the new root and lock entries where supported.
            _sync_directory(os.path.dirname(root))
            _sync_directory(root)

            record = {
                "schema_version": SCHEMA_VERSION,
                "revision": 1,
                "profile_id": profile_id,
                "activated_at_utc": datetime.datetime.utcnow().strftime(
                    "%Y-%m-%dT%H:%M:%S.%fZ"
                )
            }
            candidate = os.path.join(root, CANDIDATE)
            final = os.path.join(root, RECORD)
            _write_candidate(candidate, _encode(record))
            if _read(candidate) != record:
                raise _InvalidData("Candidate read-back does not match proposed state.")

            # Cooperative writers use the same lock. Never replace an existing
            # committed file. The candidate and final path are on one filesystem.
            if _kind(final) != "missing":
                raise _InvalidData("Committed record already exists.")
            _write_checkpoint(root, record)
            _publish(candidate, final)
            directory_synced = _sync_directory(root)
            if _scan(root, own_lock=True)[:2] != ("active", record):
                raise _InvalidData("Published record and checkpoints did not pass verification.")

            os.rmdir(lock)
            acquired = False
            # The committed file was already synced before releasing the lock.
            # A crash could leave a stale lock entry, which will block progression.
            detail = "Record published, flushed and verified."
            if not directory_synced:
                detail += " Directory durability could not be confirmed on this platform."
            return _result("created", record, detail)

        except (_UnsupportedVersion, _InvalidData, IOError, OSError) as exc:
            if acquired:
                return _result(
                    "save_failed", detail="Write outcome uncertain; files and lock retained. " + str(exc)
                )
            if isinstance(exc, _UnsupportedVersion):
                return _result("unsupported_version", detail=str(exc))
            if isinstance(exc, _InvalidData):
                return _result("invalid_data", detail=str(exc))
            return _result("storage_error", detail=str(exc))

    def commit_revision(parent, profile_id, expected_token, state):
        """
        Internal only. Append a full snapshot if the on-disk head still matches
        expected_token. Only 'committed' authorizes new narrative progress.
        On uncertain write failure retain the lock and evidence.
        """
        acquired = False
        writing = False
        try:
            if not valid_profile_id(profile_id) or not _valid_digest(expected_token):
                raise _InvalidData("Invalid profile identifier or revision token.")
            snapshot = _snapshot(state)
            # Round-trip once before locking; reject malformed serialization.
            payload = _canonical(snapshot)
            if len(payload) > MAX_BYTES:
                raise _InvalidData("Narrative state exceeds storage size limit.")
            snapshot = json.loads(payload.decode("ascii"), object_pairs_hook=_unique_object)
            root = _root(parent)
            if _kind(root) != "directory":
                return _result("missing_data", detail="No safe existing storage directory.")
            lock = os.path.join(root, LOCK)
            try:
                os.mkdir(lock, 0o700)
            except OSError as exc:
                if exc.errno == errno.EEXIST:
                    return _result("blocked", detail="Another or interrupted writer holds the lock.")
                raise
            acquired = True
            status, head, detail = _scan(root, own_lock=True)
            if status == "inactive":
                status, head, detail = "missing_data", None, "Activation record missing."
            if status == "active":
                if head["profile_id"] != profile_id:
                    status, detail = "profile_mismatch", "Profile identifier differs."
                elif _digest(head) != expected_token:
                    status, detail = "stale_revision", "Disk head changed; inspect again."
                elif head["revision"] >= MAX_REVISIONS:
                    status, detail = "revision_limit", "Prototype total revision limit reached; no pruning."
                elif len(os.listdir(root)) - 1 - int(_kind(os.path.join(root, ARCHIVE)) == "file") >= MAX_LOOSE_REVISIONS:
                    status, detail = "revision_limit", "Loose revision limit reached; offline packing required."
            if status != "active":
                os.rmdir(lock)
                acquired = False
                return _result(status, detail=detail)

            record = {
                "schema_version": REVISION_SCHEMA,
                "revision": head["revision"] + 1,
                "profile_id": head["profile_id"],
                "activated_at_utc": head["activated_at_utc"],
                "previous_sha256": _digest(head),
                "state": snapshot
            }
            encoded = _encode(record)
            candidate = os.path.join(root, CANDIDATE)
            final = os.path.join(root, _revision_name(record["revision"]))
            # From this point errors have uncertain write outcomes.
            writing = True
            _sync_directory(root)
            _write_candidate(candidate, encoded)
            if _read(candidate) != record:
                raise _InvalidData("Candidate verification failed.")
            _write_checkpoint(root, record)
            _publish(candidate, final)
            directory_synced = _sync_directory(root)
            # Verify the complete chain, not only the new file.
            verified = _scan(root, own_lock=True)
            if verified[:2] != ("active", record):
                raise _InvalidData("Published revision chain verification failed.")
            os.rmdir(lock)
            acquired = False
            detail = "New revision published, flushed and verified."
            if not directory_synced:
                detail += " Directory durability could not be confirmed on this platform."
            return _result("committed", record, detail)
        except (_UnsupportedVersion, _InvalidData, IOError, OSError,
                ValueError, TypeError, OverflowError, RuntimeError) as exc:
            if acquired and writing:
                return _result("save_failed", detail="Write outcome uncertain; lock and evidence retained. " + str(exc))
            if acquired:
                try:
                    os.rmdir(lock)
                except OSError as cleanup_error:
                    return _result("blocked", detail="Lock release failed: " + str(cleanup_error))
            if isinstance(exc, _UnsupportedVersion):
                return _result("unsupported_version", detail=str(exc))
            if isinstance(exc, (IOError, OSError)):
                return _result("storage_error", detail=str(exc))
            return _result("invalid_data", detail=str(exc))
