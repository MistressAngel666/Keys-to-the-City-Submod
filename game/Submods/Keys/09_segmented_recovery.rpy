# Offline segmented maintenance, not MAS integration.
init -15 python in kttc_segmented_recovery:
    import os
    import store.kttc_storage as storage
    import store.kttc_segmented as seg
    import store.kttc_recovery as recovery
    # 666
    def _fail(message):
        seg._fail(message)

    def _result(status, value=None, detail=""):
        return seg._result(status, value, detail)

    def _valid(expected):
        return storage.valid_checkpoint(expected, seg.MAX_REVISIONS)
    # 666
    def _ancestor(root, expected):
        if not _valid(expected):
            _fail("Valid external checkpoint required.")
        found = []
        def visit(record):
            if record["revision"] == expected["revision"]:
                found.append(seg._checkpoint(record))
        status, head, detail = seg._scan(root, True, consume=visit)
        if status != "active":
            _fail(detail)
        if found != [expected]:
            _fail("External marker is not an exact ancestor.")
        return head

    def review_reconciliation(parent, expected):
        try:
            root = storage._root(parent)
            head = _ancestor(root, expected)
            target = seg._checkpoint(head)
            if target == expected:
                return _result("current", target, "No reconciliation needed.")
            plan = {"old": expected, "target": target}
            plan["approval_token"] = storage._digest(
                {"source": root, "operation": "reconcile", "plan": plan})
            return _result("review_required", plan, "Exact ancestor verified; approval required.")
        except seg._ERRORS as exc:
            return _result("reconciliation_refused", detail=str(exc))

    def approve_reconciliation(parent, expected, approval_token):
        status, plan, detail = review_reconciliation(parent, expected)
        if status != "review_required" or plan["approval_token"] != approval_token:
            return _result("approval_refused", detail=detail)
        return _result("marker_proposed", plan["target"], "No native marker written.")
    # 666666666666
    def stage_backup(source, destination, expected):
        # Full audit and final source check, no overwrite; source must be offline.
        return seg.stage_packed(source, destination, expected)

    def _evidence(root):
        """Hash recognized roots only, including all raw pending evidence.
        Bounds are per file and number of entries; never reads other files.
        """
        digest = storage.hashlib.sha256()
        count = [0]
        def visit(folder, prefix, depth):
            for name in sorted(seg._directory(folder)):
                count[0] += 1
                if count[0] > 2 * seg.MAX_REVISIONS + 2048:
                    _fail("Evidence entry limit.")
                path = os.path.join(folder, name)
                kind = storage._kind(path)
                key = prefix + "/" + name
                digest.update(storage._canonical([key, kind]) + b"\n")
                if kind == "directory":
                    if depth != 0 or (name != storage.LOCK and
                        name not in set(seg._segment_name(n) for n in range(
                            1, (seg.MAX_REVISIONS + seg.SEGMENT_SIZE - 1)//seg.SEGMENT_SIZE + 1))):
                        _fail("Unexpected evidence directory.")
                    visit(path, key, depth + 1)
                elif kind == "file":
                    if depth == 0 and name != seg.FORMAT:
                        _fail("Unexpected root file.")
                    if depth == 1 and (prefix.endswith("/" + storage.LOCK) or
                        (name not in (seg.PACK, seg.SEAL, seg.PENDING) and
                         not (name.startswith("revision-") or name.startswith("head-")))):
                        _fail("Unexpected evidence file.")
                    limit = (seg.SEGMENT_SIZE * storage.MAX_BYTES + 65536
                             if name == seg.PACK else storage.MAX_BYTES)
                    with storage._open_checked(path) as stream:
                        total = 0
                        file_digest = storage.hashlib.sha256()
                        while True:
                            block = stream.read(65536)
                            if not block:
                                break
                            total += len(block)
                            if total > limit:
                                _fail("Evidence file exceeds size limit.")
                            file_digest.update(block)
                    digest.update(storage._canonical([total, file_digest.hexdigest()]) + b"\n")
                else:
                    _fail("Unsafe evidence entry.")
        visit(root, "data", 0)
        visit(storage._checkpoint_root(root), "checkpoint", 0)
        return digest.hexdigest()

    def _locked_stream(root, expected, consume=None):
        """Recognize only a strict, single interrupted tail. Never modify source."""
        if not _valid(expected):
            _fail("Valid external checkpoint required.")
        witness = storage._checkpoint_root(root)
        lock = os.path.join(root, storage.LOCK)
        if seg._directory(lock):
            _fail("Unexpected lock contents.")
        for folder in (root, witness):
            with storage._open_checked(os.path.join(folder, seg.FORMAT)) as stream:
                if stream.read(len(seg._format_bytes()) + 1) != seg._format_bytes():
                    _fail("Unsupported history format.")
        rn = seg._directory(root) - set((storage.LOCK, seg.FORMAT))
        wn = seg._directory(witness) - set((seg.FORMAT,))
        all_names = rn | wn
        count = len(all_names)
        if not count or count > (seg.MAX_REVISIONS + seg.SEGMENT_SIZE - 1)//seg.SEGMENT_SIZE:
            _fail("Invalid segment count.")
        if all_names != set(seg._segment_name(n) for n in range(1,count+1)):
            _fail("Noncontiguous segment layout.")
        found = []
        head = [None]
        def visit(record):
            head[0] = record
            if record["revision"] == expected["revision"]:
                found.append(seg._checkpoint(record))
            if consume is not None:
                consume(record)
        prior = None
        for number in range(1,count):
            seal = seg._seal_pair(root, number, prior)
            seg._walk_segment(root, number, prior, seal, visit)
            prior = seal
        data, cp = seg._folders(root,count)
        dn = seg._directory(data) if seg._segment_name(count) in rn else set()
        cn = seg._directory(cp) if seg._segment_name(count) in wn else set()
        mode = "published_with_lock"
        if not dn and not cn:
            if prior is None:
                _fail("No published activation; enrollment recovery unsupported.")
            mode = "empty_rollover"
        else:
            if seg._segment_name(count) not in rn or seg._segment_name(count) not in wn:
                _fail("Missing nonempty segment counterpart.")
            if seg.PACK in dn:
                # A packed latest segment must already be fully sealed.
                seal = seg._seal_pair(root,count,prior)
                seg._walk_segment(root,count,prior,seal,visit)
            else:
                lo, hi = seg._bounds(count)
                first = None
                pending_data = seg.PENDING in dn
                pending_cp = seg.PENDING in cn
                base_dn = dn - set((seg.SEAL,seg.PENDING))
                base_cn = cn - set((seg.SEAL,seg.PENDING))
                n = len(base_cn)
                if not 1 <= n <= seg.SEGMENT_SIZE or lo+n-1 > seg.MAX_REVISIONS:
                    _fail("Invalid witnessed tail length.")
                end = lo+n-1
                if base_cn != set(storage._checkpoint_name(i) for i in range(lo,end+1)):
                    _fail("Checkpoint gap or unexpected evidence.")
                published = len(base_dn)
                if published not in (n,n-1) or base_dn != set(
                        storage._revision_name(i) for i in range(lo,lo+published)):
                    _fail("Missing or unexpected published tail record.")
                intent = published == n-1
                if intent and (not pending_data or pending_cp or seg.SEAL in dn or seg.SEAL in cn):
                    _fail("Witnessed candidate not safely identifiable.")
                for i in range(lo,end+1):
                    name = seg.PENDING if intent and i == end else storage._revision_name(i)
                    record = storage._read(os.path.join(data,name), seg.MAX_REVISIONS)
                    previous = head[0]
                    if (record["revision"] != i or
                        record.get("previous_sha256") != (None if previous is None else storage._digest(previous)) or
                        (previous is not None and (record["profile_id"] != previous["profile_id"] or
                          record["activated_at_utc"] != previous["activated_at_utc"]))):
                        _fail("Interrupted tail chain mismatch.")
                    if storage._read_checkpoint(os.path.join(cp,storage._checkpoint_name(i)),
                           seg.MAX_REVISIONS) != seg._checkpoint(record):
                        _fail("Interrupted tail checkpoint mismatch.")
                    if first is None:
                        first = record
                    visit(record)
                if intent:
                    if end == 1:
                        _fail("Interrupted initial enrollment requires support.")
                    mode = "intent_only"
                elif end == hi:
                    value = seg._seal_value(count,first,head[0],prior)
                    expected_bytes = storage._canonical({"seal":value,"sha256":storage._digest(value)})+b"\n"
                    for folder,names in ((data,dn),(cp,cn)):
                        if seg.SEAL in names and seg._read_seal(os.path.join(folder,seg.SEAL)) != value:
                            _fail("Conflicting published seal.")
                        if seg.PENDING in names:
                            with storage._open_checked(os.path.join(folder,seg.PENDING)) as stream:
                                if stream.read(len(expected_bytes)+1) != expected_bytes:
                                    _fail("Unrecognized pending seal.")
                    if pending_data or pending_cp or seg.SEAL not in dn or seg.SEAL not in cn:
                        mode = "seal_incomplete"
                elif pending_data or pending_cp or seg.SEAL in dn or seg.SEAL in cn:
                    _fail("Unwitnessed or ambiguous candidate; preserve for support.")
        if head[0] is None or found != [expected]:
            _fail("External marker not an exact ancestor of candidate.")
        return mode, head[0]
    # 6
    def review_interruption(parent, expected):
        try:
            root = storage._root(parent)
            before = _evidence(root)
            mode, head = _locked_stream(root,expected)
            if _evidence(root) != before:
                _fail("Source evidence changed.")
            plan = {"mode":mode,"expected":expected,"target":seg._checkpoint(head),
                    "evidence":before}
            plan["approval_token"] = storage._digest(
                {"source":root,"operation":"recover","plan":plan})
            return _result("review_required",plan,"Offline review only; candidate is not dialogue delivery proof.")
        except seg._ERRORS as exc:
            return _result("recovery_refused",detail=str(exc))

    def stage_interruption(source,destination,expected,approval_token):
        try:
            status, plan, detail = review_interruption(source,expected)
            if status != "review_required" or plan["approval_token"] != approval_token:
                return _result("approval_refused",detail=detail)
            root = storage._root(source)
            source = os.path.dirname(root)
            if not isinstance(destination,storage._string_type) or not os.path.isabs(destination):
                _fail("Absolute destination required.")
            destination = os.path.normpath(destination)
            if not os.path.basename(destination).startswith("KTTC-segmented-"):
                _fail("Dedicated KTTC-segmented- destination required.")
            storage._root(os.path.dirname(destination))
            if recovery._within(destination,source) or recovery._within(source,destination):
                _fail("Destination must be separate.")
            if storage._kind(destination) != "missing":
                return _result("destination_exists",detail="No overwrite permitted.")
            seg._mkdir(destination)
            target = storage._root(destination)
            seg._new_root(target)
            def consume(record):
                seg._append(target,record)
            mode, head = _locked_stream(root,expected,consume)
            if mode != plan["mode"] or seg._checkpoint(head) != plan["target"]:
                _fail("Recovery target changed.")
            if seg._checked(target,plan["target"],True,True)[:2] != ("active",head):
                _fail("Staged recovery failed full audit.")
            if review_interruption(source,expected)[:2] != (status,plan):
                _fail("Source changed during staging.")
            os.rmdir(os.path.join(target,storage.LOCK))
            return _result("staged",plan["target"],"Separate recovery copy; original lock and files retained.")
        except seg._ERRORS as exc:
            return _result("staging_failed",detail=str(exc))
