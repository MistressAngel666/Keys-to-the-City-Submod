"""Publish a bundled KTTC lore file beside DDLC's character files."""
from __future__ import unicode_literals

from contextlib import contextmanager
import errno
import hashlib
import os
import stat
import sys
import tempfile


FILENAMES = frozenset((
    "Keys to the City.txt",
    "MES Server Transcript #1.txt",
    "MES Server Transcript #2.txt",
    "MES Server Transcript #666.txt",
))
WINDOWS = os.name == "nt"

if WINDOWS:
    import ctypes
    from ctypes import wintypes

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _get_attributes = _kernel.GetFileAttributesW
    _get_attributes.argtypes = [wintypes.LPCWSTR]
    _get_attributes.restype = wintypes.DWORD
    _create_file = _kernel.CreateFileW
    _create_file.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    _create_file.restype = wintypes.HANDLE

    class _FileInformation(ctypes.Structure):
        _fields_ = [
            ("attributes", wintypes.DWORD),
            ("creation_time", wintypes.FILETIME),
            ("last_access_time", wintypes.FILETIME),
            ("last_write_time", wintypes.FILETIME),
            ("volume_serial", wintypes.DWORD),
            ("size_high", wintypes.DWORD),
            ("size_low", wintypes.DWORD),
            ("link_count", wintypes.DWORD),
            ("index_high", wintypes.DWORD),
            ("index_low", wintypes.DWORD),
        ]

    _get_file_information = _kernel.GetFileInformationByHandle
    _get_file_information.argtypes = [wintypes.HANDLE, ctypes.POINTER(_FileInformation)]
    _get_file_information.restype = wintypes.BOOL
    _read_file = _kernel.ReadFile
    _read_file.argtypes = [
        wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID,
    ]
    _read_file.restype = wintypes.BOOL
    _move_file = _kernel.MoveFileExW
    _move_file.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD]
    _move_file.restype = wintypes.BOOL
    _close_handle = _kernel.CloseHandle
    _close_handle.argtypes = [wintypes.HANDLE]
    _close_handle.restype = wintypes.BOOL
    _invalid_handle = ctypes.c_void_p(-1).value
    _invalid_attributes = 0xFFFFFFFF
    _reparse_point = 0x400
    _directory = 0x10
    _open_existing = 3
    _open_without_reparse = 0x02200000  # BACKUP_SEMANTICS | OPEN_REPARSE_POINT


class UnsafePath(Exception):
    pass


def _root(basedir):
    if not isinstance(basedir, unicode):
        basedir = basedir.decode(sys.getfilesystemencoding())
    if not os.path.isabs(basedir):
        raise UnsafePath("The game directory must be absolute.")
    return os.path.normcase(os.path.realpath(basedir))


def install_scope(basedir):
    root = _root(basedir)
    return hashlib.sha256(root.encode("utf-8")).hexdigest()


def _dir_identity(path):
    info = os.lstat(path)
    if not stat.S_ISDIR(info.st_mode):
        raise UnsafePath("The characters path must be a direct directory.")
    return info.st_dev, info.st_ino


@contextmanager
def _pin_windows(path):
    # Hold the directories without delete sharing so an ancestor cannot be
    # renamed or swapped for a junction between the check and publication.
    parts = [path]
    while True:
        parent = os.path.dirname(parts[-1])
        if parent == parts[-1]:
            break
        parts.append(parent)

    handles = []
    try:
        for part in reversed(parts):
            # FILE_READ_ATTRIBUTES, FILE_SHARE_READ | FILE_SHARE_WRITE,
            # OPEN_EXISTING, BACKUP_SEMANTICS | OPEN_REPARSE_POINT.
            handle = _create_file(part, 0x80, 3, None, _open_existing, _open_without_reparse, None)
            if handle in (None, _invalid_handle):
                raise ctypes.WinError(ctypes.get_last_error())
            handles.append(handle)
            flags = _get_attributes(part)
            if flags == _invalid_attributes or not flags & _directory or flags & _reparse_point:
                raise UnsafePath("The characters path contains a reparse point or a non-directory.")
        yield path
    finally:
        for handle in reversed(handles):
            _close_handle(handle)


@contextmanager
def _pin_posix(path):
    initial = _dir_identity(path)
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        info = os.fstat(fd)
        if not stat.S_ISDIR(info.st_mode) or initial != (info.st_dev, info.st_ino):
            raise UnsafePath("The characters directory changed.")
        # On Linux, resolve file operations through the pinned directory.
        pinned = "/proc/self/fd/{}".format(fd)
        yield pinned if sys.platform.startswith("linux") and os.path.isdir(pinned) else path
        if _dir_identity(path) != initial:
            raise UnsafePath("The characters directory changed.")
    finally:
        os.close(fd)


@contextmanager
def _characters(root):
    pin = _pin_windows if WINDOWS else _pin_posix
    with pin(root) as base:
        child = os.path.join(base, "characters")
        try:
            os.mkdir(child)
        except OSError as error:
            if error.errno != errno.EEXIST:
                raise
        with pin(child) as directory:
            yield directory


def _existing_windows(path, payload):
    # Check attributes and bytes on one handle. Python 2.7 fills in the
    # Windows file index for fstat(), but leaves it zero for lstat().
    # GENERIC_READ, FILE_SHARE_READ only, and open the final component itself.
    handle = _create_file(path, 0x80000000, 1, None, _open_existing, _open_without_reparse, None)
    if handle in (None, _invalid_handle):
        error = ctypes.get_last_error()
        if error in (2, 3):  # ERROR_FILE_NOT_FOUND, ERROR_PATH_NOT_FOUND
            return None
        raise ctypes.WinError(error)

    try:
        info = _FileInformation()
        if not _get_file_information(handle, ctypes.byref(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        if info.attributes & (_directory | _reparse_point):
            return "name_conflict"
        if info.size_high or info.size_low != len(payload):
            return "name_conflict"

        buffer = ctypes.create_string_buffer(len(payload))
        count = wintypes.DWORD()
        if not _read_file(handle, buffer, len(payload), ctypes.byref(count), None):
            raise ctypes.WinError(ctypes.get_last_error())
        return "present" if count.value == len(payload) and buffer.raw == payload else "name_conflict"
    finally:
        _close_handle(handle)


def _existing(path, payload):
    """Return the disposition of an existing destination, or None if absent."""
    if WINDOWS:
        return _existing_windows(path, payload)

    try:
        info = os.lstat(path)
    except OSError as error:
        if error.errno == errno.ENOENT:
            return None
        raise

    if not stat.S_ISREG(info.st_mode) or info.st_size != len(payload):
        return "name_conflict"
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as handle:
        opened = os.fstat(handle.fileno())
        if not stat.S_ISREG(opened.st_mode) or (
            (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino)
        ):
            return "name_conflict"
        return "present" if handle.read(len(payload) + 1) == payload else "name_conflict"


def _publish_to(directory, filename, payload):
    target = os.path.join(directory, filename)
    existing = _existing(target, payload)
    if existing:
        return existing

    fd, staged = tempfile.mkstemp(prefix=".kttc-transcript-", dir=directory)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            if WINDOWS:
                # MOVEFILE_WRITE_THROUGH with no replacement flag.
                if not _move_file(staged, target, 0x8):
                    raise ctypes.WinError(ctypes.get_last_error())
            else:
                # A POSIX rename can replace a target. A hard link cannot.
                os.link(staged, target)
        except OSError:
            existing = _existing(target, payload)
            if existing is not None:
                return existing
            raise
        return "written"
    finally:
        try:
            os.unlink(staged)
        except OSError as error:
            if error.errno != errno.ENOENT:
                raise


def publish(basedir, filename, payload):
    if filename not in FILENAMES:
        return "blocked_path"

    try:
        with _characters(_root(basedir)) as directory:
            result = _publish_to(directory, filename, payload)
            if not WINDOWS and result in ("written", "present"):
                fd = os.open(directory, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
            return result
    except UnsafePath:
        return "blocked_path"
    except (IOError, OSError, UnicodeError, ValueError):
        return "io_error"
