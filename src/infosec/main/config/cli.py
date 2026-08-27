from typing import ClassVar, Self

from pydantic import model_validator

from infosec.main.config.base import BaseConfig


class CliConfig(BaseConfig):
    _MIN_STOP_TIMEOUT: ClassVar[int] = 1
    _MIN_LOG_TAIL_LINES: ClassVar[int] = 1

    pid_file_name: str = "api.pid"
    log_file_name: str = "api.log"
    stop_timeout_seconds: int = 10
    log_tail_lines: int = 50

    @model_validator(mode="after")
    def _validate_bounds(self) -> Self:
        if self.stop_timeout_seconds < self._MIN_STOP_TIMEOUT:
            raise ValueError(
                f"CliConfig.stop_timeout_seconds must be at least {self._MIN_STOP_TIMEOUT}, "
                f"got {self.stop_timeout_seconds}"
            )
        if self.log_tail_lines < self._MIN_LOG_TAIL_LINES:
            raise ValueError(
                f"CliConfig.log_tail_lines must be at least {self._MIN_LOG_TAIL_LINES}, "
                f"got {self.log_tail_lines}"
            )
        return self
