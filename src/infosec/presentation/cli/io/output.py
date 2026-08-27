from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, ClassVar

from rich.console import RenderableType

from infosec.presentation.cli.console import ErrConsole, OutConsole
from infosec.presentation.cli.options import CliOutputOptions


if TYPE_CHECKING:
    from rich.status import Status


class ConsoleWriter:
    _SUCCESS: ClassVar[str] = "✔"
    _FAILURE: ClassVar[str] = "✘"
    _WARNING: ClassVar[str] = "!"
    _INFO: ClassVar[str] = "·"
    _STEP: ClassVar[str] = "→"

    def __init__(
        self,
        out_console: OutConsole,
        err_console: ErrConsole,
        options: CliOutputOptions,
    ) -> None:
        self._out: OutConsole = out_console
        self._err: ErrConsole = err_console
        self._quiet: bool = options.quiet

    def payload(self, renderable: RenderableType) -> None:
        self._out.print(renderable)

    def line(self, text: str) -> None:
        self._out.print(text, markup=False, highlight=False, soft_wrap=True)

    def success(self, message: str) -> None:
        self._notify(self._SUCCESS, message, "success")

    def warning(self, message: str) -> None:
        self._notify(self._WARNING, message, "warning")

    def failure(self, message: str) -> None:
        # Errors ignore --quiet, otherwise the exit code has no explanation.
        self._err.print(f"[failure]{self._FAILURE}[/failure] {message}", highlight=False)

    def info(self, message: str) -> None:
        self._notify(self._INFO, message, "info")

    def step(self, message: str) -> None:
        self._notify(self._STEP, message, "step")

    def hint(self, message: str) -> None:
        if self._quiet:
            return
        self._err.print(f"  [hint]{message}[/hint]", highlight=False)

    @contextmanager
    def working(self, message: str) -> Iterator[None]:
        if self._quiet or not self._err.is_terminal:
            yield
            return

        status: Status = self._err.status(f"[step]{message}[/step]", spinner="dots")
        with status:
            yield

    def _notify(self, marker: str, message: str, style: str) -> None:
        if self._quiet:
            return
        self._err.print(f"[{style}]{marker}[/{style}] {message}", highlight=False)
