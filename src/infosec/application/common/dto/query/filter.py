from enum import StrEnum

from pydantic import Field

from infosec.application.common.dto.base import DTO


class OperatorScalar(StrEnum):
    EQ = "eq"
    NE = "ne"
    GT = "gt"
    GE = "ge"
    LT = "lt"
    LE = "le"


class OperatorStr(StrEnum):
    LIKE = "like"
    ILIKE = "ilike"


class OperatorList(StrEnum):
    IN = "in"
    NOT_IN = "not_in"


class OperatorNull(StrEnum):
    IS_NULL = "is_null"
    IS_NOT_NULL = "is_not_null"


class FilterScalar[FieldT: StrEnum](DTO):
    field: FieldT
    operator: OperatorScalar
    value: int | float | str | bool


class FilterStr[FieldT: StrEnum](DTO):
    field: FieldT
    operator: OperatorStr
    value: str


class FilterList[FieldT: StrEnum](DTO):
    field: FieldT
    operator: OperatorList
    value: list[int | float | str | bool]


class FilterNull[FieldT: StrEnum](DTO):
    field: FieldT
    operator: OperatorNull
    value: None = None


type AnyFilter[FieldT: StrEnum] = (
    FilterScalar[FieldT] | FilterStr[FieldT] | FilterList[FieldT] | FilterNull[FieldT]
)


class Filter[FieldT: StrEnum](DTO):
    params: list[AnyFilter[FieldT]] = Field(default_factory=list)
