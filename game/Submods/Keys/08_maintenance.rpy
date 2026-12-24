# Offline recovery/retention staging. No MAS access, live replacements or init I/O.
init -17 python in kttc_maintenance:
    import os
    import store.kttc_storage as storage
    import store.kttc_recovery as recovery

    _ERRORS = (storage._InvalidData, storage._UnsupportedVersion, IOError,
               OSError, ValueError, TypeError, OverflowError, RuntimeError,
               storage.zipfile.BadZipfile, storage.zlib.error, storage.struct.error)


    def _history(parent, expected, allow_interrupted=False):
        """Offline evidence review, not a gameplay authorization.
        Caller must close all game instances. Cannot prove lock owner is gone.
        """
        root = storage._root(parent)
        if not storage.valid_checkpoint(expected):
            raise storage._InvalidData("An independently retained external checkpoint is required.")
        if storage._kind(root) != "directory":
            raise storage._InvalidData("Missing or unsafe narrative directory.")
        lock = os.path.join(root, storage.LOCK)
        locked = storage._kind(lock) != "missing"
        if locked:
            if (not allow_interrupted or storage._kind(lock) != "directory"
                    or os.listdir(lock)):
                raise storage._InvalidData("Unexpected or nonempty write lock.")
        records = []
        status, head, detail = storage._scan_data(
            root, own_lock=locked, records=records, review_candidate=locked)
        if status != "active":
            raise storage._InvalidData("No validated published prefix: " + detail)
        cstatus, checkpoints, detail = storage._read_checkpoints(root)
        if cstatus != "ok":
            raise storage._InvalidData("Checkpoint evidence uncertain: " + detail)
        for record, checkpoint in zip(records, checkpoints):
            if storage.checkpoint_for(record) != checkpoint:
                raise storage._InvalidData("Published prefix conflicts with checkpoint evidence.")
        if len(checkpoints) < len(records):
            raise storage._InvalidData("Missing checkpoints for published records.")
        candidate_path = os.path.join(root, storage.CANDIDATE)
        candidate_kind = storage._kind(candidate_path)
        mode = "published"
        unwitnessed_sha256 = None
        if candidate_kind != "missing":
            if not locked or candidate_kind != "file":
                raise storage._InvalidData("Unsafe or unowned candidate.")
            if len(checkpoints) == len(records):
                # Nothing beyond the prefix was witnessed. A new review copy
                # may abandon the unpublished proposal only with explicit
                # approval and an exact external marker for the prefix.
                if expected != storage.checkpoint_for(head):
                    raise storage._InvalidData("Unwitnessed candidate requires exact external prefix evidence.")
                with storage._open_checked(candidate_path) as stream:
                    raw = stream.read(storage.MAX_BYTES + 1)
                if len(raw) > storage.MAX_BYTES:
                    raise storage._InvalidData("Unwitnessed candidate exceeds review limit.")
                unwitnessed_sha256 = storage.hashlib.sha256(raw).hexdigest()
                mode = "unwitnessed_candidate"
            else:
                candidate = storage._read(candidate_path)
                if (len(checkpoints) != len(records) + 1
                        or storage.checkpoint_for(candidate) != checkpoints[-1]
                        or candidate["revision"] != head["revision"] + 1
                        or candidate["schema_version"] != storage.REVISION_SCHEMA
                        or candidate["profile_id"] != head["profile_id"]
                        or candidate["activated_at_utc"] != head["activated_at_utc"]
                        or candidate["previous_sha256"] != storage.revision_token(head)):
                    raise storage._InvalidData("Candidate lacks matching independent intent and predecessor.")
                records.append(candidate)
                mode = "intent_only"
        elif len(checkpoints) != len(records):
            raise storage._InvalidData("Newer checkpoint exists but no matching candidate.")
        elif locked:
            mode = "published_with_lock"

        actual = storage.checkpoint_for(records[-1])
        if expected["profile_id"] != actual["profile_id"]:
            raise storage._InvalidData("Profile mismatch.")
        if expected["revision"] > actual["revision"]:
            raise storage._InvalidData("History is older than the external checkpoint.")
        if storage.checkpoint_for(records[expected["revision"] - 1]) != expected:
            raise storage._InvalidData("External checkpoint is not an exact ancestor.")
        if not locked and storage.inspect_storage(parent)[:2] != ("active", records[-1]):
            raise storage._InvalidData("Published history changed or failed validation.")
        plan = {
            "source": os.path.dirname(root),
            "expected": expected,
            "target": actual,
            "mode": mode,
            "marker_change": expected != actual,
            "unwitnessed_sha256": unwitnessed_sha256
        }
        plan["approval_token"] = storage._digest(plan)
        return plan, records

    # 666666666666
    def review_interruption(parent, expected):
        """Read only. Plan is NOT permission to proceed or change MAS marker."""
        try:
            plan, records = _history(parent, expected, allow_interrupted=True)
            if plan["mode"] == "published" and not plan["marker_change"]:
                return storage._result("no_recovery_needed", plan, "Published history matches external evidence.")
            return storage._result("review_required", plan,
                "Offline explicit approval required. Unwitnessed proposals are excluded only from the new copy; intent-only does not prove narrative was delivered.")
        except _ERRORS as exc:
            return storage._result("recovery_unconfirmed", detail=str(exc))

    # 666
    def review_reconciliation(parent, expected):
        """Only allow a proposed marker advance along an exact validated chain.
        Never choose a fork or roll the marker backward. No persistent access.
        """
        try:
            plan, records = _history(parent, expected)
            if not plan["marker_change"]:
                return storage._result("no_recovery_needed", plan, "Marker matches.")
            return storage._result("review_required", plan,
                "Newer history contains the exact old marker; explicit review is necessary.")
        except _ERRORS as exc:
            return storage._result("recovery_unconfirmed", detail=str(exc))


    def approve_reconciliation(parent, expected, approval_token):
        """Return a proposed marker only. Adapter must handle consent,
        session identity, native save/restart confirmation and failure.
        A token binds evidence, is not a security credential.
        """
        status, plan, detail = review_reconciliation(parent, expected)
        if status != "review_required":
            return storage._result(status, detail=detail)
        if plan["approval_token"] != approval_token:
            return storage._result("approval_mismatch", detail="Evidence differs from reviewed plan.")
        return storage._result("marker_proposed", plan["target"],
            "Explicitly reviewed marker proposal; no MAS data modified.")

    # 6
    def _destination(source, destination, prefix):
        if (not isinstance(destination, storage._string_type)
                or not os.path.isabs(destination) or "\x00" in destination):
            raise storage._InvalidData("Destination must be absolute.")
        destination = os.path.normpath(destination)
        if (not os.path.basename(destination).startswith(prefix)
                or recovery._within(destination, source)
                or recovery._within(source, destination)):
            raise storage._InvalidData("Use a new dedicated folder outside the source save directory.")
        storage._root(os.path.dirname(destination))
        if storage._kind(destination) != "missing":
            raise storage._InvalidData("Destination already exists; no overwrite.")
        return destination


    def _pack_archive(path, records):
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
        fd = os.open(path, flags, 0o600)
        try:
            storage._verify_handle(fd)
            stream = os.fdopen(fd, "wb")
        except Exception:
            os.close(fd)
            raise
        with stream:
            with storage.zipfile.ZipFile(stream, "w", storage.zipfile.ZIP_DEFLATED,
                                         allowZip64=False) as archive:
                for record in records:
                    archive.writestr(storage._revision_name(record["revision"]),
                                     storage._encode(record))
            stream.flush()
            os.fsync(stream.fileno())
        if os.path.getsize(path) > storage.MAX_ARCHIVE_BYTES:
            raise storage._InvalidData("Packed history exceeds archive limit.")


    def _stage(source, destination, plan, records, keep_loose, prefix, allow_interrupted):
        created = False
        try:
            if type(keep_loose) is not storage._builtins.int or not 1 <= keep_loose <= storage.MAX_LOOSE_REVISIONS:
                raise storage._InvalidData("Invalid loose retention count.")
            destination = _destination(source, destination, prefix)
            os.mkdir(destination, 0o700)
            created = True
            storage._sync_directory(os.path.dirname(destination))
            root = os.path.join(destination, storage.DIRECTORY)
            witness = os.path.join(destination, storage.CHECKPOINT_DIRECTORY)
            os.mkdir(root, 0o700)
            lock = os.path.join(root, storage.LOCK)
            os.mkdir(lock, 0o700)
            storage._sync_directory(root)
            os.mkdir(witness, 0o700)
            cut = max(0, len(records) - keep_loose)
            if cut:
                _pack_archive(os.path.join(root, storage.ARCHIVE), records[:cut])
            for record in records[cut:]:
                storage._write_candidate(os.path.join(root, storage._revision_name(record["revision"])),
                                         storage._encode(record))
            for record in records:
                checkpoint = storage.checkpoint_for(record)
                storage._write_candidate(os.path.join(witness, storage._checkpoint_name(record["revision"])),
                                         storage._checkpoint_bytes(checkpoint))
            storage._sync_directory(root)
            storage._sync_directory(witness)
            storage._sync_directory(destination)
            if storage._scan(root, own_lock=True)[:2] != ("active", records[-1]):
                raise storage._InvalidData("Staged copy failed validation.")
            # Compare exact source plan again; no approval if evidence changed.
            fresh, ignored = _history(source, plan["expected"], allow_interrupted)
            if fresh != plan:
                raise storage._InvalidData("Source evidence changed.")
            os.rmdir(lock)
            return storage._result("review_copy_created", plan["target"],
                "Verified separate copy created. Original files untouched; no live adoption or MAS marker change.")
        except _ERRORS as exc:
            return storage._result("stage_failed" if created else "stage_refused",
                detail=("Incomplete or unapproved copy preserved. " if created else "") + str(exc))

    # 666
    def stage_interruption(parent, destination, expected, approval_token, keep_loose=32):
        """Offline only, after explicit user approval. No lock removal in source.
        Intent-only candidate is preserved as a proposed revision in a separate
        copy, not proof a story event was seen. Caller must review that fact.
        """
        try:
            plan, records = _history(parent, expected, allow_interrupted=True)
            if plan["approval_token"] != approval_token:
                return storage._result("approval_mismatch", detail="Evidence differs from reviewed plan.")
            if plan["mode"] == "published" and not plan["marker_change"]:
                return storage._result("no_recovery_needed", detail="No interrupted operation.")
            return _stage(plan["source"], destination, plan, records, keep_loose,
                          "KTTC-recovery-", True)
        except _ERRORS as exc:
            return storage._result("recovery_unconfirmed", detail=str(exc))


    def stage_retention(parent, destination, expected, keep_loose=32):
        """Offline packing into a fresh directory. No automatic deletion.
        Exact current external checkpoint required. Every record retained and
        validated; packed copy can accept future append commits after adoption.
        """
        try:
            plan, records = _history(parent, expected)
            if plan["marker_change"]:
                return storage._result("recovery_unconfirmed", detail="Reconcile marker before packing.")
            return _stage(plan["source"], destination, plan, records, keep_loose,
                          "KTTC-retention-", False)
        except _ERRORS as exc:
            return storage._result("recovery_unconfirmed", detail=str(exc))
