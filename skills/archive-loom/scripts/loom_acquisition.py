"""Shared pacing for remote acquisition. Importing performs no I/O or requests."""
from contextlib import contextmanager
import getpass
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
import time
import uuid

ACQUISITION_GAP_SECONDS = 15.0


def _lane_directory():
    identity = hashlib.sha256(getpass.getuser().encode()).hexdigest()[:12]
    return Path(tempfile.gettempdir()) / ('archive-loom-acquisition-' + identity)


def _try_lock(stream):
    stream.seek(0)
    if os.name == 'nt':
        import msvcrt
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError as exc:
            if exc.errno not in (11, 13, 36): raise
            return False
    import fcntl
    try:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


def _unlock(stream):
    stream.seek(0)
    if os.name == 'nt':
        import msvcrt
        msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(stream, fcntl.LOCK_UN)


def _write_state(path, state):
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        temporary.write_text(json.dumps(state, allow_nan=False) + '\n', encoding='utf-8')
        os.replace(temporary, path)
    finally:
        if temporary.exists(): temporary.unlink()


@contextmanager
def acquisition_lane():
    """One remote operation at a time, with a gap after the previous finishes.

    The OS releases the lock if its process dies. An interrupted operation
    leaves an active marker, requiring a full gap before another may start.
    Keep the context around the complete fetch/read, never around local work
    or another engine command that already enters the lane.
    """
    directory = _lane_directory()
    directory.mkdir(parents=True, exist_ok=True)
    state_path = directory / 'pace.json'
    with (directory / 'lane.lock').open('a+b') as stream:
        if stream.seek(0, os.SEEK_END) == 0:
            stream.write(b'0'); stream.flush()
        while not _try_lock(stream): time.sleep(0.25)
        try:
            delay = 0.0
            if state_path.exists():
                if state_path.stat().st_size > 4096: raise RuntimeError('ACQUISITION_PACE_STATE_INVALID')
                state = json.loads(state_path.read_text(encoding='utf-8'))
                finished = state.get('finished_at')
                if not isinstance(finished, (int, float)) or not math.isfinite(finished):
                    raise RuntimeError('ACQUISITION_PACE_STATE_INVALID')
                delay = ACQUISITION_GAP_SECONDS if state.get('active') else max(
                    0.0, min(ACQUISITION_GAP_SECONDS, finished + ACQUISITION_GAP_SECONDS - time.time()))
            if delay: time.sleep(delay)
            _write_state(state_path, {'active': True, 'finished_at': time.time()})
            try:
                yield
            finally:
                _write_state(state_path, {'active': False, 'finished_at': time.time()})
        finally:
            _unlock(stream)
