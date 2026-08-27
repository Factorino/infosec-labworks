from abc import abstractmethod
from pathlib import Path
from typing import Protocol


class IFileShredder(Protocol):
    @abstractmethod
    def overwrite(self, path: Path) -> None: ...

    @abstractmethod
    def shred(self, path: Path) -> None: ...
