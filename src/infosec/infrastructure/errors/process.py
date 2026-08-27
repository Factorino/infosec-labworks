from dataclasses import field
from typing import ClassVar

from infosec.domain.errors.base import error
from infosec.infrastructure.errors.base import InfrastructureError
from infosec.infrastructure.errors.status_code import StatusCode


@error
class ProcessError(InfrastructureError):
    code: ClassVar[str] = StatusCode.PROCESS_ERROR
    msg: str = "A process error occurred"


@error
class ApiAlreadyRunningError(ProcessError):
    code: ClassVar[str] = StatusCode.API_ALREADY_RUNNING_ERROR
    msg: str = "API is already running (pid={pid})"

    pid: int = field(kw_only=True)


@error
class ApiNotRunningError(ProcessError):
    code: ClassVar[str] = StatusCode.API_NOT_RUNNING_ERROR
    msg: str = "API is not running"


@error
class ApiStartFailedError(ProcessError):
    code: ClassVar[str] = StatusCode.API_START_FAILED_ERROR
    msg: str = "Failed to start the API: {reason}"

    reason: str = field(default="the process exited immediately", kw_only=True)


@error
class ApiStopFailedError(ProcessError):
    code: ClassVar[str] = StatusCode.API_STOP_FAILED_ERROR
    msg: str = "Failed to stop the API (pid={pid}): {reason}"

    pid: int = field(kw_only=True)
    reason: str = field(default="the process did not terminate", kw_only=True)
