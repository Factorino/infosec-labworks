from typing import override

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.infrastructure.database.common.exception_handler import handle_sqlalchemy_error


class SATransactionManager(AbstractTransactionManager):
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @override
    async def commit(self) -> None:
        try:
            await self._session.commit()
        except SQLAlchemyError as e:
            handle_sqlalchemy_error(e)

    @override
    async def rollback(self) -> None:
        await self._session.rollback()
