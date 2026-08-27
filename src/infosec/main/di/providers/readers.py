from dishka import BaseScope, Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from infosec.application.interfaces.readers.user import IUserReader
from infosec.infrastructure.database.readers.user import SAUserReader


class ReadersProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def user_reader(self, session: AsyncSession) -> IUserReader:
        return SAUserReader(session)
