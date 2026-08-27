from enum import StrEnum

from pydantic import Field

from infosec.application.common.dto.base import DTO


class SortDirection(StrEnum):
    ASC = "asc"
    DESC = "desc"


class SortParam[FieldT: StrEnum](DTO):
    field: FieldT
    direction: SortDirection = SortDirection.ASC


class Sort[FieldT: StrEnum](DTO):
    params: list[SortParam[FieldT]] = Field(default_factory=list)
