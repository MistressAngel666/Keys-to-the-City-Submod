# KTTC 1.5D.5 experimental segmented backend; not integrated with MAS.
init -16 python in kttc_segmented:
    import os
    import store.kttc_storage as storage
    import store.kttc_recovery as recovery

    # This is a parallel development backend, never selected automatically.
    SEGMENT_SIZE = 128
    MAX_REVISIONS = 32768
    FORMAT = "format.json"
    SEAL = "seal.json"
    PACK = "sealed.zip"
    PENDING = "pending.json"
    _ERRORS = (storage._InvalidData, storage._UnsupportedVersion, IOError,
               OSError, ValueError, TypeError, OverflowError, RuntimeError,
               storage.zipfile.BadZipfile, storage.zlib.error, storage.struct.error)


    def _fail(message):
        raise storage._InvalidData(message)


    def _result(status, record=None, detail=""):
        return storage._result(status, record, detail)


    def _checkpoint(record):
        return storage.checkpoint_for(record, MAX_REVISIONS)


    def _segment_name(number):
        return "segment-{:06d}".format(number)

    # 666
    def _bounds(number):
        return (number - 1) * SEGMENT_SIZE + 1, number * SEGMENT_SIZE


    def _number(revision):
        return (revision - 1) // SEGMENT_SIZE + 1


    def _folders(root, number):
        name = _segment_name(number)
        return (os.path.join(root, name),
                os.path.join(storage._checkpoint_root(root), name))


    def _directory(path):
        if storage._kind(path) != "directory":
            _fail("Missing or unsafe segment directory.")
        return set(os.listdir(path))


    def _seal_value(number, first, last, prior):
        return {
            "format": 1, "segment": number,
            "first": first["revision"], "last": last["revision"],
            "profile_id": last["profile_id"],
            "activated_at_utc": last["activated_at_utc"],
            "previous_sha256": first.get("previous_sha256"),
            "head_sha256": storage._digest(last),
            "previous_seal": None if prior is None else storage._digest(prior)
        }


    def _read_seal(path):
        with storage._open_checked(path) as stream:
            raw = stream.read(4097)
        if len(raw) > 4096:
            _fail("Oversized segment seal.")
        envelope = storage.json.loads(raw.decode("ascii"),
                                      object_pairs_hook=storage._unique_object)
        if (not isinstance(envelope, storage._builtins.dict)
                or set(envelope) != set(("seal", "sha256"))):
            _fail("Invalid segment seal envelope.")
        value = envelope["seal"]
        if (not isinstance(value, storage._builtins.dict)
                or set(value) != set(("format", "segment", "first", "last",
                    "profile_id", "activated_at_utc", "previous_sha256",
                    "head_sha256", "previous_seal"))
                or storage._digest(value) != envelope["sha256"]):
            _fail("Invalid segment seal checksum or fields.")
        for key in ("format", "segment", "first", "last"):
            if type(value[key]) is not storage._builtins.int:
                _fail("Invalid seal number.")
        if (value["format"] != 1
                or not storage.valid_profile_id(value["profile_id"])
                or not storage._valid_digest(value["head_sha256"])):
            _fail("Invalid seal identity.")
        # Reuse the exact legacy activation timestamp validator.
        storage._validate({"schema_version": storage.SCHEMA_VERSION,
            "revision": 1, "profile_id": value["profile_id"],
            "activated_at_utc": value["activated_at_utc"]})
        return value


    def _seal_pair(root, number, prior):
        data, witness = _folders(root, number)
        left = _read_seal(os.path.join(data, SEAL))
        right = _read_seal(os.path.join(witness, SEAL))
        first, last = _bounds(number)
        if (left != right or left["segment"] != number
                or left["first"] != first or left["last"] != last
                or left["previous_seal"] != (None if prior is None else storage._digest(prior))
                or left["previous_sha256"] != (None if prior is None else prior["head_sha256"])
                or (prior is not None and
                    (left["profile_id"] != prior["profile_id"] or
                     left["activated_at_utc"] != prior["activated_at_utc"]))):
            _fail("Segment seal chain or independent evidence disagrees.")
        return left


    def _walk_segment(root, number, prior, seal, consume=None):
        """Validate every record and checkpoint in this segment; one at a time."""
        data, witness = _folders(root, number)
        dn, wn = _directory(data), _directory(witness)
        extras = set((SEAL,)) if seal is not None else set()
        lo, hi = _bounds(number)
        count = len(wn - extras)
        if not 1 <= count <= SEGMENT_SIZE or (seal is not None and count != SEGMENT_SIZE):
            _fail("Invalid segment length.")
        end = lo + count - 1
        if end > MAX_REVISIONS or end > hi:
            _fail("Segment exceeds revision limit.")
        revisions = set(storage._revision_name(n) for n in range(lo, end + 1))
        checkpoints = set(storage._checkpoint_name(n) for n in range(lo, end + 1))
        packed = PACK in dn
        if wn != checkpoints | extras:
            _fail("Missing or unexpected checkpoint segment entry.")
        if packed:
            if seal is None or dn != extras | set((PACK,)):
                _fail("Unexpected packed segment layout.")
        elif dn != revisions | extras:
            _fail("Missing or unexpected narrative segment entry.")
        # 666666666666
        def records():
            if not packed:
                for n in range(lo, end + 1):
                    yield storage._read(os.path.join(data, storage._revision_name(n)), MAX_REVISIONS)
                return
            with storage._open_checked(os.path.join(data, PACK)) as backing:
                if os.fstat(backing.fileno()).st_size > SEGMENT_SIZE * storage.MAX_BYTES + 65536:
                    _fail("Packed segment exceeds byte limit.")
                with storage.zipfile.ZipFile(backing, "r") as archive:
                    entries = archive.infolist()
                    if len(entries) != count:
                        _fail("Invalid packed segment count.")
                    for n, entry in enumerate(entries, lo):
                        if (entry.filename != storage._revision_name(n)
                                or entry.orig_filename != entry.filename
                                or entry.file_size > storage.MAX_BYTES
                                or entry.flag_bits & 1
                                or entry.compress_type not in (storage.zipfile.ZIP_STORED,
                                                              storage.zipfile.ZIP_DEFLATED)):
                            _fail("Invalid packed segment member.")
                        with archive.open(entry, "r") as stream:
                            raw = stream.read(storage.MAX_BYTES + 1)
                        if len(raw) != entry.file_size:
                            _fail("Packed segment member length mismatch.")
                        yield storage._decode_record(raw, MAX_REVISIONS)

        previous = None
        first = None
        for n, record in enumerate(records(), lo):
            if record["revision"] != n:
                _fail("Revision number disagrees with segment position.")
            if previous is None:
                first = record
                boundary = None if prior is None else prior["head_sha256"]
                if (record.get("previous_sha256") != boundary
                        or (prior is not None and
                            (record["profile_id"] != prior["profile_id"] or
                             record["activated_at_utc"] != prior["activated_at_utc"]))):
                    _fail("Segment predecessor or immutable fields disagree.")
            elif (record["previous_sha256"] != storage._digest(previous)
                    or record["profile_id"] != previous["profile_id"]
                    or record["activated_at_utc"] != previous["activated_at_utc"]):
                _fail("Revision chain or immutable fields disagree.")
            cp = storage._read_checkpoint(
                os.path.join(witness, storage._checkpoint_name(n)), MAX_REVISIONS)
            if cp != _checkpoint(record):
                _fail("Revision and independent checkpoint differ.")
            if consume is not None:
                consume(record)
            previous = record
        if previous is None or previous["revision"] != end:
            _fail("Segment record count differs.")
        if seal is not None and seal != _seal_value(number, first, previous, prior):
            _fail("Sealed contents do not match boundary.")
        if seal is None and count == SEGMENT_SIZE:
            _fail("Full segment has no durable seal.")
        if _directory(data) != dn or _directory(witness) != wn:
            _fail("Segment changed during inspection.")
        return previous


    def _scan(root, full, own_lock=False, consume=None):
        """Lock-aware scan. Full visits all payloads; quick visits latest only."""
        witness = storage._checkpoint_root(root)
        rk, wk = storage._kind(root), storage._kind(witness)
        if rk == wk == "missing":
            return _result("inactive", detail="No segmented history.")
        if rk != "directory" or wk != "directory":
            return _result("missing_data", detail="Both safe history directories required.")
        rn, wn = _directory(root), _directory(witness)
        if storage.LOCK in rn and not own_lock:
            return _result("blocked", detail="Write or staging lock present.")
        if own_lock and (storage.LOCK not in rn or
                        storage._kind(os.path.join(root, storage.LOCK)) != "directory"):
            return _result("blocked", detail="Owned lock missing.")
        header = _format_bytes()
        for folder in (root, witness):
            with storage._open_checked(os.path.join(folder, FORMAT)) as stream:
                if stream.read(len(header) + 1) != header:
                    _fail("Unsupported or inconsistent segmented format.")
        segments = rn - set((storage.LOCK, FORMAT))
        if (segments != wn - set((FORMAT,)) or not segments
                or len(segments) > (MAX_REVISIONS + SEGMENT_SIZE - 1) // SEGMENT_SIZE
                or segments != set(_segment_name(n) for n in range(1, len(segments) + 1))):
            _fail("Missing, unexpected or legacy segment layout.")
        prior = None
        head = None
        for n in range(1, len(segments) + 1):
            data, cp = _folders(root, n)
            if storage._kind(data) != "directory" or storage._kind(cp) != "directory":
                _fail("Missing or unsafe segment folder.")
            left, right = (storage._kind(os.path.join(data, SEAL)),
                           storage._kind(os.path.join(cp, SEAL)))
            if left == right == "file":
                seal = _seal_pair(root, n, prior)
            elif left == right == "missing" and n == len(segments):
                seal = None
            else:
                _fail("Missing, unsafe or interrupted segment seal.")
            if full or n == len(segments):
                head = _walk_segment(root, n, prior, seal, consume)
            prior = seal
        if _directory(root) != rn or _directory(witness) != wn:
            return _result("blocked", detail="History directory changed during inspection.")
        return _result("active", head,
            "Full historical audit passed." if full else
            "Latest segment and seal references checked; older payloads not audited.")


    def _compare(record, expected):
        if not storage.valid_checkpoint(expected, MAX_REVISIONS):
            return _result("timeline_unconfirmed", detail="Valid independent external checkpoint required.")
        actual = _checkpoint(record)
        if actual == expected:
            return None
        if actual["profile_id"] != expected["profile_id"]:
            status = "timeline_mismatch"
        elif actual["revision"] < expected["revision"]:
            status = "timeline_older"
        elif actual["revision"] > expected["revision"]:
            status = "timeline_newer"
        else:
            status = "timeline_mismatch"
        return _result(status, detail="External checkpoint and disk head differ.")


    def _checked(root, expected, full, own_lock=False, consume=None):
        result = _scan(root, full, own_lock, consume)
        if result[0] == "inactive" and expected is not None:
            return _result("missing_data", detail="External history evidence survives.")
        if result[0] != "active":
            return result
        return _compare(result[1], expected) or result


    def _inspect(parent, expected, full):
        try:
            return _checked(storage._root(parent), expected, full)
        except _ERRORS as exc:
            return _result("invalid_data", detail=str(exc))


    def inspect_quick(parent, expected):
        """Latest payload segment + all seals; not a historical integrity audit."""
        status, record, detail = _inspect(parent, expected, False)
        # Intentionally distinct from the full audit's 'active' result.
        return _result("quick_ok" if status == "active" else status, record, detail)


    def audit(parent, expected):
        """Read-only streaming full audit; no MAS or native persistent access."""
        return _inspect(parent, expected, True)

    # 666
    def _mkdir(path):
        os.mkdir(path, 0o700)
        storage._sync_directory(os.path.dirname(path))


    def _new_root(root):
        if (storage._kind(root) != "missing"
                or storage._kind(storage._checkpoint_root(root)) != "missing"):
            _fail("Existing history evidence; fresh enrollment refused.")
        _mkdir(root)
        # A root created before its lock is still incomplete and cannot be active.
        _mkdir(os.path.join(root, storage.LOCK))
        _mkdir(storage._checkpoint_root(root))
        _publish_bytes(storage._checkpoint_root(root), FORMAT, _format_bytes())
        _publish_bytes(root, FORMAT, _format_bytes())


    def _format_bytes():
        return storage._canonical({"format": "kttc-segmented", "version": 1,
                                   "segment_size": SEGMENT_SIZE}) + b"\n"


    def _prepare(folder, payload):
        pending = os.path.join(folder, PENDING)
        storage._write_candidate(pending, payload)
        with storage._open_checked(pending) as stream:
            if stream.read(len(payload) + 1) != payload:
                _fail("Candidate readback mismatch.")
        storage._sync_directory(folder)

    # 6
    def _finish(folder, name, payload):
        pending, final = os.path.join(folder, PENDING), os.path.join(folder, name)
        storage._publish(pending, final)
        storage._sync_directory(folder)
        with storage._open_checked(final) as stream:
            if stream.read(len(payload) + 1) != payload:
                _fail("Publication readback mismatch.")


    def _publish_bytes(folder, name, payload):
        _prepare(folder, payload)
        _finish(folder, name, payload)


    def _append(root, record, packed_writer=None):
        n = _number(record["revision"])
        lo, hi = _bounds(n)
        data, witness = _folders(root, n)
        if record["revision"] == lo:
            _mkdir(data)
            _mkdir(witness)
        if storage._kind(data) != "directory" or storage._kind(witness) != "directory":
            _fail("Unsafe append segment.")
        # Prepare narrative candidate, publish independent intent, then publish
        # narrative. Offline packed copies have the preserved source instead.
        encoded = storage._encode(record, MAX_REVISIONS)
        if packed_writer is None:
            _prepare(data, encoded)
        _publish_bytes(witness, storage._checkpoint_name(record["revision"]),
                       storage._checkpoint_bytes(_checkpoint(record), MAX_REVISIONS))
        if packed_writer is None:
            _finish(data, storage._revision_name(record["revision"]), encoded)
        else:
            packed_writer(data, record, encoded)
        if record["revision"] == hi and packed_writer is None:
            _seal_segment(root, n, record)


    def _seal_segment(root, n, head, first=None):
        data, witness = _folders(root, n)
        lo, hi = _bounds(n)
        if first is None:
            first = storage._read(os.path.join(data, storage._revision_name(lo)), MAX_REVISIONS)
        prior = None if n == 1 else _read_seal(os.path.join(_folders(root, n - 1)[0], SEAL))
        value = _seal_value(n, first, head, prior)
        payload = storage._canonical({"seal": value, "sha256": storage._digest(value)}) + b"\n"
        _publish_bytes(witness, SEAL, payload)
        _publish_bytes(data, SEAL, payload)


    def create(parent, profile_id, activated_at_utc=None):
        """Development enrollment only; adapter must later confirm native binding."""
        try:
            if not storage.valid_profile_id(profile_id):
                _fail("Invalid profile identifier.")
            if activated_at_utc is None:
                activated_at_utc = storage.datetime.datetime.utcnow().strftime(
                    "%Y-%m-%dT%H:%M:%S.%fZ")
            record = {"schema_version": storage.SCHEMA_VERSION, "revision": 1,
                      "profile_id": profile_id,
                      "activated_at_utc": activated_at_utc}
            storage._validate(record, MAX_REVISIONS)
            root = storage._root(parent)
            _new_root(root)
            _append(root, record)
            if _checked(root, _checkpoint(record), True, True)[:2] != ("active", record):
                _fail("Initial record failed verification.")
            os.rmdir(os.path.join(root, storage.LOCK))
            return _result("created", record, "Enrollment written; external binding not established.")
        except _ERRORS as exc:
            return _result("creation_refused", detail=str(exc))


    def commit(parent, expected, state):
        """Development compare-and-append; caller must have audited at startup.
        No native profile association, rollback or session handling here.
        """
        locked = False
        writing = False
        try:
            if not storage.valid_checkpoint(expected, MAX_REVISIONS):
                return _result("timeline_unconfirmed", detail="Valid external checkpoint required.")
            snapshot = storage._snapshot(state)
            root = storage._root(parent)
            if storage._kind(root) != "directory":
                return _result("missing_data", detail="No safe segmented history.")
            lock = os.path.join(root, storage.LOCK)
            try:
                os.mkdir(lock, 0o700)
            except OSError as exc:
                if exc.errno == storage.errno.EEXIST:
                    return _result("blocked", detail="Existing write lock.")
                raise
            locked = True
            status, head, detail = _checked(root, expected, False, True)
            if status != "active" or head["revision"] >= MAX_REVISIONS:
                os.rmdir(lock)
                locked = False
                return _result(status if status != "active" else "revision_limit", detail=detail)
            record = {"schema_version": storage.REVISION_SCHEMA,
                      "revision": head["revision"] + 1,
                      "profile_id": head["profile_id"],
                      "activated_at_utc": head["activated_at_utc"],
                      "previous_sha256": storage._digest(head), "state": snapshot}
            storage._encode(record, MAX_REVISIONS)
            writing = True
            storage._sync_directory(root)
            _append(root, record)
            if _checked(root, _checkpoint(record), False, True)[:2] != ("active", record):
                _fail("New revision failed verification.")
            os.rmdir(lock)
            locked = False
            return _result("committed", record, "Latest segment verified; older payloads not audited.")
        except _ERRORS as exc:
            if locked and not writing:
                try:
                    os.rmdir(lock)
                    locked = False
                except OSError:
                    pass
            return _result("save_failed" if locked else "invalid_data", detail=str(exc))


    def _legacy_stream(root, consume):
        # Caller checks complete legacy chain before and after. Read only.
        status, head, detail = storage._scan(root)
        if status != "active":
            _fail(detail)
        if storage.ARCHIVE in os.listdir(root):
            for record in storage._archive_records(os.path.join(root, storage.ARCHIVE)):
                consume(record)
        for name in sorted(os.listdir(root)):
            if name != storage.ARCHIVE:
                consume(storage._read(os.path.join(root, name)))
        return head


    def _stage(source, destination, expected, legacy):
        """Offline, separate copy. Retains source and leaves failed copy blocked.
        Only explicit external checkpoint accepted; never auto-selects a format.
        """
        try:
            root = storage._root(source)
            source = os.path.dirname(root)
            if not isinstance(destination, storage._string_type) or not os.path.isabs(destination):
                _fail("Destination must be a new absolute directory.")
            destination = os.path.normpath(destination)
            if not os.path.basename(destination).startswith("KTTC-segmented-"):
                _fail("Dedicated KTTC-segmented- destination required.")
            storage._root(os.path.dirname(destination))
            if recovery._within(destination, source) or recovery._within(source, destination):
                _fail("Destination must be separate from source.")
            if storage._kind(destination) != "missing":
                return _result("destination_exists", detail="No overwrite permitted.")
            before = (recovery._checked_history(source, expected) if legacy
                      else audit(source, expected))
            if before[0] != "active":
                return before
            _mkdir(destination)
            target = storage._root(destination)
            _new_root(target)
            # Build sealed ZIPs only in new review copies. Each archive is
            # written incrementally to a checked, exclusive, fsynced handle.
            # Keep the latest segment loose, even if full, for ordinary reads.
            last_segment = _number(before[1]["revision"])
            archive_state = {"zip": None, "stream": None, "first": None}

            def pack(data, record, encoded):
                if archive_state["zip"] is None:
                    flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
                    fd = os.open(os.path.join(data, PENDING), flags, 0o600)
                    try:
                        storage._verify_handle(fd)
                        stream = os.fdopen(fd, "w+b")
                    except Exception:
                        os.close(fd)
                        raise
                    archive_state["stream"] = stream
                    archive_state["zip"] = storage.zipfile.ZipFile(
                        stream, "w", storage.zipfile.ZIP_DEFLATED)
                    archive_state["first"] = record
                archive_state["zip"].writestr(storage._revision_name(record["revision"]), encoded)
                if record["revision"] % SEGMENT_SIZE == 0:
                    archive_state["zip"].close()
                    archive_state["zip"] = None
                    stream = archive_state["stream"]
                    stream.flush()
                    os.fsync(stream.fileno())
                    stream.close()
                    archive_state["stream"] = None
                    storage._publish(os.path.join(data, PENDING), os.path.join(data, PACK))
                    storage._sync_directory(data)
                    _seal_segment(target, _number(record["revision"]), record, archive_state["first"])
                    archive_state["first"] = None

            def consume(record):
                _append(target, record, pack if _number(record["revision"]) < last_segment else None)

            try:
                if legacy:
                    if _legacy_stream(root, consume) != before[1]:
                        _fail("Legacy source changed.")
                else:
                    if _checked(root, expected, True, consume=consume)[:2] != before[:2]:
                        _fail("Segmented source changed.")
            finally:
                try:
                    if archive_state["zip"] is not None:
                        archive_state["zip"].close()
                finally:
                    if archive_state["stream"] is not None:
                        archive_state["stream"].close()
            if _checked(target, expected, True, True)[:2] != before[:2]:
                _fail("Review copy failed full audit.")
            after = (recovery._checked_history(source, expected) if legacy
                     else audit(source, expected))
            if after[:2] != before[:2]:
                _fail("Source changed during staging.")
            os.rmdir(os.path.join(target, storage.LOCK))
            return _result("staged", before[1], "Verified separate copy; no live adoption performed.")
        except _ERRORS as exc:
            return _result("staging_failed", detail=str(exc))

    # 6
    def stage_legacy(source, destination, expected):
        return _stage(source, destination, expected, True)


    def stage_packed(source, destination, expected):
        return _stage(source, destination, expected, False)
