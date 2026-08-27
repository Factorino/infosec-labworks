import math
from typing import ClassVar

from pydantic import computed_field, field_validator

from infosec.application.common.dto.base import DTO
from infosec.domain.errors.base import ValidationError


class BasePagination(DTO):
    _PAGE_FIELD: ClassVar[str] = "page"
    _PAGE_SIZE_FIELD: ClassVar[str] = "page_size"

    _MIN_PAGE: ClassVar[int] = 1
    _MIN_PAGE_SIZE: ClassVar[int] = 1
    _MAX_PAGE_SIZE: ClassVar[int] = 100

    page: int
    page_size: int

    @field_validator("page")
    @classmethod
    def validate_page(cls, v: int) -> int:
        if v < cls._MIN_PAGE:
            raise ValidationError(
                field=cls._PAGE_FIELD,
                reason=f"must be greater or equal {cls._MIN_PAGE}",
            )
        return v

    @field_validator("page_size")
    @classmethod
    def validate_page_size(cls, v: int) -> int:
        if v < cls._MIN_PAGE_SIZE:
            raise ValidationError(
                field=cls._PAGE_SIZE_FIELD,
                reason=f"must be greater or equal {cls._MIN_PAGE_SIZE}",
            )
        if v > cls._MAX_PAGE_SIZE:
            raise ValidationError(
                field=cls._PAGE_SIZE_FIELD,
                reason=f"must be less or equal {cls._MAX_PAGE_SIZE}",
            )
        return v

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class Pagination(BasePagination):
    page: int = 1
    page_size: int = 25


class PageMeta(BasePagination):
    total: int

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total_pages(self) -> int:
        return math.ceil(self.total / self.page_size)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @computed_field  # type: ignore[prop-decorator]
    @property
    def has_prev(self) -> bool:
        return self.page > 1


class Page[DataT](DTO):
    data: list[DataT]
    meta: PageMeta


DEFAULT_PAGINATION = Pagination()
