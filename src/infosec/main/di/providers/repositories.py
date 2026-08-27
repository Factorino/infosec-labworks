from dishka import BaseScope, Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.infrastructure.database.repositories.user import SAUserRepository


class RepositoriesProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def user_repository(self, session: AsyncSession) -> IUserRepository:
        return SAUserRepository(session)
