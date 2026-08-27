from dishka import BaseScope, Provider, Scope, provide

from infosec.domain.services.password_policy_service import PasswordPolicyService


class DomainProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def password_policy_service(self) -> PasswordPolicyService:
        return PasswordPolicyService()
