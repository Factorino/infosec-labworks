from typing import Any, Self

from pydantic import BaseModel, ConfigDict


class DTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    def __new__(cls, *_args: Any, **_kwargs: Any) -> Self:
        if cls is DTO:
            raise TypeError("Base DTO cannot be instantiated directly")
        return super().__new__(cls)
