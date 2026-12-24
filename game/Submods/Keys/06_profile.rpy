# Keys to the City -- profile association prototype.
# Standalone development module. No MAS persistent access or init-time I/O.
init -19 python in kttc_profile:
    import os
    import store.kttc_storage as storage

    ANCHOR_FIELD = "_kttc_profile_id"

    # 666
    def _generate_profile_id():
        # No UUID dependency. No fallback to predictable identifiers.
        import binascii
        raw = os.urandom(16)
        if type(raw) is not storage._builtins.bytes or len(raw) != 16:
            raise ValueError("Random source returned an invalid byte count or type.")
        identifier = binascii.hexlify(raw).decode("ascii")
        if not storage.valid_profile_id(identifier):
            raise ValueError("Invalid random identifier encoding.")
        return identifier

    # 666666666666
    def inspect_profile(savedir, startup_anchor, current_anchor, legacy_state=None):
        """
        Read only. Returns (status, record_or_None, detail).
        startup_anchor: value captured from loaded MAS persistent at real
        process startup, not from a menu revisit or a Ren'Py soft restart.
        current_anchor: current MAS marker value.
        legacy_state: existing persistent._kttc_state, if present.
        This module does not read or write MAS persistent itself.
        """
        # Never silently replace legacy progress. Migration is a separate task.
        if legacy_state is not None:
            return storage._result("legacy_state", detail="Legacy KTTC data requires explicit migration.")

        for anchor in (startup_anchor, current_anchor):
            if anchor is not None and not storage.valid_profile_id(anchor):
                return storage._result("invalid_anchor", detail="Malformed profile identifier; no repair attempted.")

        if startup_anchor is not None and startup_anchor != current_anchor:
            return storage._result("anchor_changed", detail="Profile identifier changed since startup.")

        result = storage.inspect_storage(savedir)
        status, record, detail = result

        if status == "inactive":
            if startup_anchor is not None or current_anchor is not None:
                return storage._result("missing_data", detail="Profile identifier exists but KTTC data is absent.")
            return result

        if status != "active":
            # Retain storage-level errors. Do not leak an unverified record.
            return storage._result(status, detail=detail)

        if current_anchor is None:
            return storage._result("unbound", detail="KTTC data exists but the current MAS profile has no identifier.")

        if record["profile_id"] != current_anchor:
            return storage._result("profile_mismatch", detail="MAS profile and KTTC storage identifiers differ.")

        if startup_anchor is None:
            return storage._result("pending_restart", detail="Matching identifier in memory; real restart confirmation required.")

        return storage._result("active", record, "Matching startup profile identifier and validated KTTC record.")


    def begin_enrollment(savedir, startup_anchor, current_anchor, legacy_state=None):
        """
        Explicit player-confirmed enrollment only; never from init or prediction.
        Returns (status, record_or_None, detail). Only pending_anchor authorizes
        the future integration to assign record["profile_id"] to the new
        namespaced MAS persistent field. It must not set any other MAS data.
        No immediate MAS save is requested by this module.
        """
        status, record, detail = inspect_profile(
            savedir, startup_anchor, current_anchor, legacy_state
        )
        if status != "inactive":
            return storage._result(status, detail=detail)

        try:
            # Random 128-bit identifier. No MAC address, username or machine ID.
            profile_id = _generate_profile_id()
        except (IOError, OSError, NotImplementedError, ImportError, ValueError, TypeError, AttributeError) as exc:
            return storage._result("storage_error", detail="Random identifier unavailable: {}".format(exc))

        status, record, detail = storage.activate(savedir, profile_id)
        if status != "created":
            # A concurrent writer might have enrolled after our initial scan.
            # Never adopt their identifier or return their record for binding.
            if status == "active":
                status = "unbound"
            return storage._result(status, detail=detail)

        return storage._result(
            "pending_anchor", record,
            "KTTC record published; profile binding and real restart required. " + detail
        )
    # 6
    def commit_profile(savedir, startup_anchor, current_anchor,
                       expected_token, state, legacy_state=None):
        """Explicit gameplay commit only; never from init or prediction.
        Only committed is success. No MAS state is accessed or modified here.
        """
        status, record, detail = inspect_profile(
            savedir, startup_anchor, current_anchor, legacy_state
        )
        if status != "active":
            return storage._result(status, detail=detail)
        return storage.commit_revision(
            savedir, current_anchor, expected_token, state
        )
