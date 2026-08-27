from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Any, ClassVar, Final
from uuid import UUID

from sqlalchemy import (
    UUID as SAUUID,
    ColumnElement,
    Result,
    Select,
    UnaryExpression,
    asc,
    desc,
    func,
    select,
)
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute
from sqlalchemy.sql import operators
from sqlalchemy.sql.operators import OperatorType
from sqlalchemy.types import TypeEngine

from infosec.application.common.dto.query.filter import (
    Filter,
    OperatorList,
    OperatorNull,
    OperatorScalar,
    OperatorStr,
)
from infosec.application.common.dto.query.pagination import (
    DEFAULT_PAGINATION,
    Page,
    PageMeta,
    Pagination,
)
from infosec.application.common.dto.query.sort import Sort, SortDirection
from infosec.infrastructure.database.common.exception_handler import handle_sqlalchemy_error
from infosec.infrastructure.database.models.base import BaseORM


_OPERATORS_MAP: Final[Mapping[StrEnum, OperatorType]] = MappingProxyType(
    {
        OperatorScalar.EQ: operators.eq,
        OperatorScalar.NE: operators.ne,
        OperatorScalar.GT: operators.gt,
        OperatorScalar.GE: operators.ge,
        OperatorScalar.LT: operators.lt,
        OperatorScalar.LE: operators.le,
        OperatorStr.LIKE: operators.like_op,
        OperatorStr.ILIKE: operators.ilike_op,
        OperatorList.IN: operators.in_op,
        OperatorList.NOT_IN: operators.not_in_op,
        OperatorNull.IS_NULL: operators.is_,
        OperatorNull.IS_NOT_NULL: operators.is_not,
    }
)


_SORT_DIRECTION_MAP: Final[Mapping[StrEnum, Callable[[Any], UnaryExpression[Any]]]] = (
    MappingProxyType(
        {
            SortDirection.ASC: asc,
            SortDirection.DESC: desc,
        }
    )
)


def _normalize_value(value: Any, column_type: TypeEngine[Any]) -> Any:
    if isinstance(column_type, SAUUID) and isinstance(value, str):
        return UUID(value)
    return value


class SAAbstractReader[DomainT, ORMT: BaseORM](ABC):
    _model: ClassVar[type[BaseORM]]

    _filter_map: ClassVar[Mapping[StrEnum, InstrumentedAttribute[Any]]]
    _sort_map: ClassVar[Mapping[StrEnum, InstrumentedAttribute[Any]]]

    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @abstractmethod
    def _to_domain(self, orm_obj: ORMT) -> DomainT:
        raise NotImplementedError

    async def _execute[T](self, query: Select[tuple[T]]) -> Result[tuple[T]]:
        try:
            return await self._session.execute(query)
        except SQLAlchemyError as e:
            handle_sqlalchemy_error(e)

    async def _find(
        self,
        *whereclause: ColumnElement[bool],
        base_query: Select[tuple[ORMT]] | None = None,
    ) -> DomainT | None:
        query: Select[tuple[ORMT]] | None = base_query
        if query is None:
            query = select(self._model)

        if whereclause:
            query = query.where(*whereclause)

        result: Result[tuple[ORMT]] = await self._execute(query)
        orm_obj: ORMT | None = result.scalars().first()

        if orm_obj is None:
            return None

        return self._to_domain(orm_obj)

    async def _search(
        self,
        filter: Filter[Any] | None = None,
        sort: Sort[Any] | None = None,
        pagination: Pagination | None = DEFAULT_PAGINATION,
        *,
        base_query: Select[tuple[ORMT]] | None = None,
    ) -> Page[DomainT]:
        query: Select[tuple[ORMT]] | None = base_query
        if query is None:
            query = select(self._model)

        query = self._apply_filter(query, filter)
        query = self._apply_sort(query, sort)

        total: int = await self._count(query)

        query = self._apply_pagination(query, pagination)

        result: Result[tuple[ORMT]] = await self._execute(query)
        items: list[DomainT] = [self._to_domain(row) for row in result.scalars().unique().all()]

        meta = PageMeta(
            page=pagination.page if pagination else 1,
            page_size=pagination.page_size if pagination else max(total, 1),
            total=total,
        )
        return Page(data=items, meta=meta)

    async def _count(self, query: Select[tuple[ORMT]]) -> int:
        count_query: Select[tuple[int]] = select(func.count()).select_from(query.subquery())
        result: Result[tuple[int]] = await self._execute(count_query)
        return result.scalar_one()

    def _apply_filter(
        self,
        query: Select[tuple[ORMT]],
        filter: Filter[Any] | None,
    ) -> Select[tuple[ORMT]]:
        if filter is None or not filter.params:
            return query

        for param in filter.params:
            operator: OperatorType = _OPERATORS_MAP[param.operator]
            column: InstrumentedAttribute[Any] = self._filter_map[param.field]
            value: Any = _normalize_value(param.value, column.type)
            query = query.where(operator(column, value))

        return query

    def _apply_sort(
        self,
        query: Select[tuple[ORMT]],
        sort: Sort[Any] | None,
    ) -> Select[tuple[ORMT]]:
        if sort is None or not sort.params:
            return query

        for param in sort.params:
            direction: Callable[[Any], UnaryExpression[Any]] = _SORT_DIRECTION_MAP[param.direction]
            column: InstrumentedAttribute[Any] = self._sort_map[param.field]
            query = query.order_by(direction(column))

        return query

    def _apply_pagination(
        self,
        query: Select[tuple[ORMT]],
        pagination: Pagination | None,
    ) -> Select[tuple[ORMT]]:
        if pagination is None:
            return query

        return query.offset(pagination.offset).limit(pagination.limit)
