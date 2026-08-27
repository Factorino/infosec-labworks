from dishka import BaseScope, Provider, Scope, from_context
from dishka.dependency_source import CompositeDependencySource

from infosec.main.config.api import APIConfig
from infosec.main.config.auth import AuthConfig
from infosec.main.config.cli import CliConfig
from infosec.main.config.config import Config
from infosec.main.config.database import DatabaseConfig
from infosec.main.config.vault import VaultConfig


class ConfigProvider(Provider):
    scope: BaseScope | None = Scope.APP

    configs: CompositeDependencySource = (
        from_context(Config)
        + from_context(APIConfig)
        + from_context(AuthConfig)
        + from_context(CliConfig)
        + from_context(DatabaseConfig)
        + from_context(VaultConfig)
    )
