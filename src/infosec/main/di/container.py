from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from infosec.main.config.api import APIConfig
from infosec.main.config.auth import AuthConfig
from infosec.main.config.cli import CliConfig
from infosec.main.config.config import Config
from infosec.main.config.database import DatabaseConfig
from infosec.main.config.vault import VaultConfig
from infosec.main.di.providers.auth import ApiAuthProvider, AuthProvider
from infosec.main.di.providers.cli import CliProvider
from infosec.main.di.providers.config import ConfigProvider
from infosec.main.di.providers.crypto import CryptoProvider
from infosec.main.di.providers.database import DatabaseProvider
from infosec.main.di.providers.domain import DomainProvider
from infosec.main.di.providers.interactors import InteractorsProvider
from infosec.main.di.providers.readers import ReadersProvider
from infosec.main.di.providers.repositories import RepositoriesProvider
from infosec.main.di.providers.vault import ApiVaultProvider, VaultProvider
from infosec.presentation.cli.options import CliOutputOptions


def create_container(config: Config) -> AsyncContainer:
    providers: list[Provider] = [
        FastapiProvider(),
        ApiAuthProvider(),
        AuthProvider(),
        ConfigProvider(),
        CryptoProvider(),
        DatabaseProvider(),
        DomainProvider(),
        InteractorsProvider(),
        ReadersProvider(),
        RepositoriesProvider(),
        ApiVaultProvider(),
        VaultProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        AuthConfig: config.auth,
        CliConfig: config.cli,
        DatabaseConfig: config.database,
        VaultConfig: config.vault,
    }

    return make_async_container(*providers, context=context)


def create_cli_container(config: Config, options: CliOutputOptions) -> AsyncContainer:
    providers: list[Provider] = [
        AuthProvider(),
        CliProvider(),
        ConfigProvider(),
        CryptoProvider(),
        DatabaseProvider(),
        DomainProvider(),
        InteractorsProvider(),
        ReadersProvider(),
        RepositoriesProvider(),
        VaultProvider(),
    ]

    context: dict[type, object] = {
        Config: config,
        APIConfig: config.api,
        AuthConfig: config.auth,
        CliConfig: config.cli,
        DatabaseConfig: config.database,
        VaultConfig: config.vault,
        CliOutputOptions: options,
    }

    return make_async_container(*providers, context=context)
