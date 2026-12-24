# Keys to the City -- timeline, backup and recovery prototype (1.5D).
# No MAS access, no startup I/O, no automatic repair.
init -18 python in kttc_recovery:
    import os
    import datetime
    import store.kttc_storage as storage
    import store.kttc_profile as profile

    # 666
    def _compare(actual, expected):
        """Compare a validated actual head with a trusted external checkpoint."""
        if expected is None:
            return "timeline_unconfirmed", "No independently retained timeline checkpoint."
        if not storage.valid_checkpoint(expected):
            return "invalid_timeline", "Malformed external timeline checkpoint."
        if actual["profile_id"] != expected["profile_id"]:
            return "timeline_mismatch", "Timeline checkpoint belongs to another profile."
        if actual["revision"] < expected["revision"]:
            return "timeline_older", "KTTC history is older than the external checkpoint."
        if actual["revision"] > expected["revision"]:
            return "timeline_newer", "KTTC history is newer than the external checkpoint."
        if actual["sha256"] != expected["sha256"]:
            return "timeline_mismatch", "Same revision number, different fingerprint."
        return "active", "External timeline checkpoint matches."


    def inspect_timeline(savedir, startup_anchor, current_anchor,
                         expected_checkpoint, legacy_state=None):
        """Gameplay-facing inspection. Expected checkpoint must come from the
        loaded MAS marker at startup, or the trusted session head after a
        successful commit. Never derive it from the data being inspected.
        """
        status, record, detail = profile.inspect_profile(
            savedir, startup_anchor, current_anchor, legacy_state)
        if status != "active":
            # A surviving checkpoint is evidence against fresh enrollment.
            if status == "inactive" and expected_checkpoint is not None:
                return storage._result("missing_data", detail="External checkpoint exists but history is missing.")
            return storage._result(status, detail=detail)
        status, detail = _compare(storage.checkpoint_for(record), expected_checkpoint)
        if status != "active":
            return storage._result(status, detail=detail)
        return storage._result("active", record, detail)


    def begin_enrollment(savedir, startup_anchor, current_anchor,
                         expected_checkpoint, legacy_state=None):
        """Only explicit player confirmation. pending_anchor returns the
        initial record; adapter binds ID AND checkpoint, waits for restart.
        """
        status, record, detail = inspect_timeline(
            savedir, startup_anchor, current_anchor, expected_checkpoint, legacy_state)
        if status != "inactive":
            return storage._result(status, detail=detail)
        return profile.begin_enrollment(savedir, startup_anchor, current_anchor, legacy_state)


    def commit_timeline(savedir, startup_anchor, current_anchor,
                        expected_checkpoint, state, legacy_state=None):
        """Only committed authorizes a new session checkpoint and narrative
        side effects. The caller must have built state from this exact head.
        """
        status, record, detail = inspect_timeline(
            savedir, startup_anchor, current_anchor, expected_checkpoint, legacy_state)
        if status != "active":
            return storage._result(status, detail=detail)
        return profile.commit_profile(
            savedir, startup_anchor, current_anchor,
            expected_checkpoint["sha256"], state, legacy_state)


    def _checked_history(parent, expected):
        status, record, detail = storage.inspect_storage(parent)
        if status != "active":
            return storage._result(status, detail=detail)
        status, detail = _compare(storage.checkpoint_for(record), expected)
        if status != "active":
            return storage._result(status, detail=detail)
        return storage._result("active", record, detail)

    # 666666666666
    def _within(path, parent):
        # Python 2.7-compatible containment for normalized absolute paths.
        path, parent = os.path.normcase(path), os.path.normcase(parent)
        return path == parent or path.startswith(parent.rstrip(os.sep) + os.sep)

    # 666
    def _copy_archive(source, target, limit):
        """Bounded streaming exclusive copy, with no replacement."""
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
        with storage._open_checked(source) as reader:
            fd = os.open(target, flags, 0o600)
            try:
                storage._verify_handle(fd)
                writer = os.fdopen(fd, "wb")
            except Exception:
                os.close(fd)
                raise
            with writer:
                remaining = limit
                while True:
                    data = reader.read(min(65536, remaining + 1))
                    if not data:
                        break
                    remaining -= len(data)
                    if remaining < 0:
                        raise storage._InvalidData("Archive exceeds size limit.")
                    writer.write(data)
                writer.flush()
                os.fsync(writer.fileno())


    def create_backup(source_parent, destination, expected_checkpoint):
        """Create a verified standalone KTTC backup; offline only."""
        return _create_backup(source_parent, destination, expected_checkpoint)


    def _create_backup(source_parent, destination, expected_checkpoint,
                       recovery_source=None, recovery_candidate=None):
        """Offline only: both games closed, no cooperating writer running.
        destination must be an absolute, nonexistent folder outside source.
        Copy only validated KTTC files, never MAS persistent or its backups.
        Incomplete destinations are preserved, not deleted. Returns
        (status, record_or_None, detail); backup_created means read-back passed.
        Also useful to stage a recovery copy in a separate empty location.
        """
        created = False
        try:
            root = storage._root(source_parent)
            source_parent = os.path.dirname(root)
            if (not isinstance(destination, storage._string_type)
                    or not os.path.isabs(destination)
                    or "\x00" in destination):
                raise storage._InvalidData("Backup destination must be a new absolute directory.")
            destination = os.path.normpath(destination)
            dest_parent = os.path.dirname(destination)
            if not os.path.basename(destination).startswith(("KTTC-backup-", "KTTC-recovery-")):
                raise storage._InvalidData("Use a dedicated KTTC-backup- or KTTC-recovery- folder name.")
            storage._root(dest_parent)  # validates existing parent, no writes
            if (_within(destination, source_parent)
                    or _within(source_parent, destination)):
                raise storage._InvalidData("Backup must be outside the source save directory.")
            if storage._kind(destination) != "missing":
                return storage._result("destination_exists", detail="Refusing to overwrite any backup destination.")
            status, record, detail = _checked_history(source_parent, expected_checkpoint)
            if status != "active":
                return storage._result(status, detail=detail)
            # Exclusive mkdir: no overwrite, no recursive parent creation.
            os.mkdir(destination, 0o700)
            created = True
            storage._sync_directory(dest_parent)
            for folder_name in (storage.DIRECTORY, storage.CHECKPOINT_DIRECTORY):
                src = os.path.join(source_parent, folder_name)
                dst = os.path.join(destination, folder_name)
                os.mkdir(dst, 0o700)
                if folder_name == storage.DIRECTORY:
                    backup_lock = os.path.join(dst, storage.LOCK)
                    os.mkdir(backup_lock, 0o700)
                    storage._sync_directory(dst)

                    names = sorted(os.listdir(src))
                    recognized = set(storage._revision_name(n) for n in range(1, record["revision"] + 1))
                else:
                    names = [storage._checkpoint_name(n) for n in range(1, record["revision"] + 1)]
                for name in names:
                    if folder_name == storage.DIRECTORY:
                        if name == storage.ARCHIVE:
                            limit = storage.MAX_ARCHIVE_BYTES
                        elif name in recognized:
                            limit = storage.MAX_BYTES
                        else:
                            raise storage._InvalidData("Unexpected source entry.")
                    else:
                        limit = 2048
                    source = os.path.join(src, name)
                    if storage._kind(src) != "directory" or storage._kind(source) != "file":
                        raise storage._InvalidData("Source changed or unsafe backup file.")
                    if name == storage.ARCHIVE:
                        _copy_archive(source, os.path.join(dst, name), limit)
                    else:
                        with storage._open_checked(source) as stream:
                            raw = stream.read(limit + 1)
                        if len(raw) > limit:
                            raise storage._InvalidData("Backup input exceeds size limit.")
                        storage._write_candidate(os.path.join(dst, name), raw)
                storage._sync_directory(dst)
            storage._sync_directory(destination)
            if storage._scan(os.path.join(destination, storage.DIRECTORY), own_lock=True)[:2] != ("active", record):
                raise storage._InvalidData("Backup failed verification.")
            if _checked_history(source_parent, expected_checkpoint)[:2] != ("active", record):
                raise storage._InvalidData("Source changed during backup.")
            # Recovery stages must remain blocked until the *live* evidence,
            # not just the backup input, has passed its final recheck.
            if recovery_source is not None:
                live_result = assess_recovery(recovery_source, source_parent,
                                              expected_checkpoint)
                if live_result[:2] != ("candidate_matches_evidence", recovery_candidate):
                    return storage._result("recovery_unconfirmed",
                        detail="Live evidence changed; staged copy preserved under lock.")
            os.rmdir(backup_lock)
            return storage._result("backup_created", record, "Both KTTC directories copied and validated; MAS files excluded.")
        except (storage._InvalidData, storage._UnsupportedVersion, IOError, OSError,
                ValueError, TypeError, OverflowError, RuntimeError) as exc:
            if created:
                return storage._result("backup_failed", detail="Incomplete destination preserved: " + str(exc))
            return storage._result("storage_error", detail=str(exc))


    def assess_recovery(source_parent, backup_parent, expected_checkpoint):
        """Read-only offline evidence assessment, NOT permission to restore.
        Requires a separately retained expected checkpoint, checks a candidate
        against surviving live checkpoint evidence, including write-ahead intent.
        Returns no record on error, and never edits either location.
        """
        try:
            root = storage._root(source_parent)
            backup_root = storage._root(backup_parent)
            if os.path.normcase(root) == os.path.normcase(backup_root):
                return storage._result("recovery_unconfirmed", detail="Candidate must be independent of the live location.")
            status, candidate, detail = _checked_history(backup_parent, expected_checkpoint)
            if status != "active":
                return storage._result(status, detail=detail)
            # A write-ahead checkpoint might represent an interrupted commit;
            # never infer that it was successfully played or safe to discard.
            cstatus, checkpoints, cdetail = storage._read_checkpoints(root)
            if cstatus != "ok":
                return storage._result("recovery_unconfirmed", detail="Live checkpoint evidence unavailable or uncertain: " + cdetail)
            actual = storage.checkpoint_for(candidate)
            comparison, detail = _compare(actual, checkpoints[-1])
            if comparison != "active":
                return storage._result(comparison, detail="Candidate differs from surviving live evidence. " + detail)
            return storage._result("candidate_matches_evidence", candidate,
                "Candidate matches retained external and live checkpoints. Manual offline review required; no restore performed.")
        except (storage._InvalidData, storage._UnsupportedVersion, IOError, OSError,
                ValueError, TypeError, OverflowError, RuntimeError) as exc:
            return storage._result("storage_error", detail=str(exc))



    def stage_recovery(source_parent, backup_parent, destination, expected_checkpoint):
        """Create an offline review copy only after candidate matches evidence.
        No replacement, lock clearing or automatic adoption of any live data.
        """
        try:
            live_parent = os.path.dirname(storage._root(source_parent))
            if (not isinstance(destination, storage._string_type)
                    or not os.path.isabs(destination)
                    or "\x00" in destination):
                raise storage._InvalidData("Recovery destination must be absolute.")
            destination = os.path.normpath(destination)
            if (not os.path.basename(destination).startswith("KTTC-recovery-")
                    or _within(destination, live_parent)
                    or _within(live_parent, destination)):
                raise storage._InvalidData("Use a new KTTC-recovery- folder outside the live save directory.")
            status, candidate, detail = assess_recovery(
                source_parent, backup_parent, expected_checkpoint)
            if status != "candidate_matches_evidence":
                return storage._result(status, detail=detail)
            status, record, detail = _create_backup(
                backup_parent, destination, expected_checkpoint,
                recovery_source=source_parent, recovery_candidate=candidate)
            if status != "backup_created":
                return storage._result(status, detail=detail)
            return storage._result("recovery_staged", record,
                "Verified review copy created. Live files unchanged; no automatic restore.")
        except (storage._InvalidData, IOError, OSError, ValueError, TypeError) as exc:
            return storage._result("storage_error", detail=str(exc))

    # 6
    def preview_legacy(legacy_state):
        """Read-only migration preview. Never clears or changes old data."""
        if not isinstance(legacy_state, storage._builtins.dict):
            return storage._result("invalid_legacy", detail="Legacy record is not a dictionary.")
        if (type(legacy_state.get("schema_version")) is not storage._builtins.int
                or legacy_state["schema_version"] != 1
                or set(legacy_state) != set(("schema_version", "activated_at"))):
            return storage._result("invalid_legacy", detail="Unsupported legacy record; preserved.")
        stamp = legacy_state["activated_at"]
        if type(stamp) is not datetime.datetime or stamp.tzinfo is not None:
            return storage._result("invalid_legacy", detail="Legacy UTC timestamp invalid.")
        try:
            value = stamp.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
            if datetime.datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ") != stamp:
                raise ValueError("Noncanonical timestamp.")
        except (ValueError, OverflowError) as exc:
            return storage._result("invalid_legacy", detail=str(exc))
        return storage._result("migration_preview", {"activated_at_utc": value},
            "Original timestamp identified. Explicit migration not implemented.")
