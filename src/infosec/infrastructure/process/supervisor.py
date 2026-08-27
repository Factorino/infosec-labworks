import asyncio
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
import os
from pathlib import Path
import signal
import subprocess
import time
from typing import IO, ClassVar, Final, override

from infosec.infrastructure.errors.process import (
    ApiAlreadyRunningError,
    ApiNotRunningError,
    ApiStartFailedError,
    ApiStopFailedError,
)
from infosec.infrastructure.interfaces.process.supervisor import (
    FollowHandle,
    IProcessSupervisor,
    ProcessInfo,
)


_DIR_MODE: Final[int] = 0o700
_FILE_MODE: Final[int] = 0o600
_POLL_SECONDS: Final[float] = 0.1
_STARTUP_GRACE_SECONDS: Final[float] = 0.5


class LogFollower(FollowHandle):
    _IDLE_SECONDS: ClassVar[float] = 0.25

    def __init__(self, handle: IO[str]) -> None:
        self._handle: IO[str] = handle

    @override
    def __iter__(self) -> "LogFollower":
        return self

    @override
    def __next__(self) -> str:
        while True:
            line: str = self._handle.readline()
            if line:
                return line.rstrip("\n")
            time.sleep(self._IDLE_SECONDS)

    @override
    def close(self) -> None:
        self._handle.close()


class SubprocessSupervisor(IProcessSupervisor):
    def __init__(self, pid_file: Path, log_file: Path) -> None:
        self._pid_file: Path = pid_file
        self._log_file: Path = log_file

    @property
    @override
    def log_file(self) -> Path:
        return self._log_file

    @override
    async def status(self) -> ProcessInfo | None:
        return await asyncio.to_thread(self._status)

    @override
    async def spawn(self, command: Sequence[str], env: dict[str, str]) -> ProcessInfo:
        return await asyncio.to_thread(self._spawn, command, env)

    @override
    async def terminate(self, timeout_seconds: int) -> int:
        return await asyncio.to_thread(self._terminate, timeout_seconds)

    @override
    def tail(self, lines: int) -> list[str]:
        if not self._log_file.is_file():
            return []

        content: list[str] = self._log_file.read_text(
            encoding="utf-8",
            errors="replace",
        ).splitlines()
        return content[-lines:] if lines > 0 else content

    @override
    def follow(self, lines: int) -> FollowHandle:
        self._prepare_files()
        handle: IO[str] = self._log_file.open("r", encoding="utf-8", errors="replace")
        handle.seek(0, os.SEEK_END)
        return LogFollower(handle)

    def _status(self) -> ProcessInfo | None:
        pid: int | None = self._read_pid()
        if pid is None:
            return None

        if not _is_alive(pid):
            self._pid_file.unlink(missing_ok=True)
            return None

        return ProcessInfo(pid=pid, started_at=_started_at(pid))

    def _spawn(self, command: Sequence[str], env: dict[str, str]) -> ProcessInfo:
        running: ProcessInfo | None = self._status()
        if running is not None:
            raise ApiAlreadyRunningError(pid=running.pid)

        self._prepare_files()
        with self._log_file.open("ab") as log:
            process = subprocess.Popen(  # noqa: S603 — argv built by us, never shell-parsed
                list(command),
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )

        # Without this a process that dies instantly still looks started.
        time.sleep(_STARTUP_GRACE_SECONDS)
        if process.poll() is not None:
            raise ApiStartFailedError(
                reason=f"the process exited immediately with status {process.returncode}"
            )

        self._write_pid(process.pid)
        return ProcessInfo(pid=process.pid, started_at=datetime.now(tz=UTC))

    def _terminate(self, timeout_seconds: int) -> int:
        running: ProcessInfo | None = self._status()
        if running is None:
            raise ApiNotRunningError

        pid: int = running.pid
        os.kill(pid, signal.SIGTERM)

        if self._wait_for_exit(pid, timeout_seconds):
            self._pid_file.unlink(missing_ok=True)
            return pid

        # It never re-encrypted anything — the caller has to recover.
        os.kill(pid, signal.SIGKILL)
        if not self._wait_for_exit(pid, timeout_seconds):
            raise ApiStopFailedError(pid=pid, reason="it survived SIGKILL")

        self._pid_file.unlink(missing_ok=True)
        raise ApiStopFailedError(
            pid=pid,
            reason=f"it ignored SIGTERM for {timeout_seconds}s and had to be killed",
        )

    def _wait_for_exit(self, pid: int, timeout_seconds: int) -> bool:
        deadline: float = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            if not _is_alive(pid):
                return True
            time.sleep(_POLL_SECONDS)
        return not _is_alive(pid)

    def _read_pid(self) -> int | None:
        if not self._pid_file.is_file():
            return None
        try:
            return int(self._pid_file.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return None

    def _write_pid(self, pid: int) -> None:
        self._pid_file.write_text(str(pid), encoding="utf-8")
        self._pid_file.chmod(_FILE_MODE)

    def _prepare_files(self) -> None:
        self._pid_file.parent.mkdir(mode=_DIR_MODE, parents=True, exist_ok=True)
        self._log_file.parent.mkdir(mode=_DIR_MODE, parents=True, exist_ok=True)
        if not self._log_file.exists():
            self._log_file.touch()
            self._log_file.chmod(_FILE_MODE)


def _is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _started_at(pid: int) -> datetime | None:
    try:
        stat: str = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
        uptime: float = float(Path("/proc/uptime").read_text(encoding="utf-8").split()[0])
    except (OSError, ValueError, IndexError):
        return None

    # Field 22 is starttime in ticks; comm before it can contain spaces.
    fields: list[str] = stat.rpartition(")")[2].split()
    try:
        ticks: float = float(fields[19])
    except (IndexError, ValueError):
        return None

    hertz: int = os.sysconf("SC_CLK_TCK")
    seconds_since_start: float = uptime - ticks / hertz
    return datetime.now(tz=UTC) - timedelta(seconds=seconds_since_start)
