from enum import Enum

from core.connectivity import ConnectivityDetector
from providers.base import AIProvider


class RoutingMode(str, Enum):
    AUTO = "auto"
    LOCAL = "local"
    CLOUD = "cloud"
    OFFLINE = "offline"


class NoProviderAvailableError(RuntimeError):
    def __init__(
        self,
        *,
        local_available: bool,
        cloud_available: bool,
        online: bool,
    ) -> None:
        self.local_available = local_available
        self.cloud_available = cloud_available
        self.online = online

        super().__init__(
            "No AI providers are currently available. "
            f"local_available={local_available}, "
            f"cloud_available={cloud_available}, "
            f"online={online}"
        )


class AIRouter:
    def __init__(
        self,
        cloud_provider: AIProvider,
        local_provider: AIProvider,
        connectivity: ConnectivityDetector | None = None,
    ) -> None:
        self.cloud_provider = cloud_provider
        self.local_provider = local_provider
        self.connectivity = connectivity or ConnectivityDetector()

    async def get_provider(
        self,
        mode: RoutingMode = RoutingMode.AUTO,
    ) -> AIProvider:
        local_available = await self.local_provider.is_available()

        # LOCAL:
        # Use the local AI provider.
        # Other parts of DAVE may still access the internet.
        if mode == RoutingMode.LOCAL:
            if local_available:
                return self.local_provider

            raise RuntimeError("Local AI provider is not available.")

        # OFFLINE:
        # AI must remain local.
        # A future system-wide policy will also block internet tools.
        if mode == RoutingMode.OFFLINE:
            if local_available:
                return self.local_provider

            raise RuntimeError(
                "Offline mode requires a local AI provider, "
                "but no local provider is available."
            )

        # Check whether the internet/cloud endpoint is reachable.
        online = await self.connectivity.is_online()

        cloud_available = (
            online
            and await self.cloud_provider.is_available()
        )

        # CLOUD:
        # Prefer cloud AI.
        # If cloud is unavailable, fall back to local AI.
        if mode == RoutingMode.CLOUD:
            if cloud_available:
                return self.cloud_provider

            if local_available:
                return self.local_provider

            raise NoProviderAvailableError(
                local_available=local_available,
                cloud_available=cloud_available,
                online=online,
            )

        # AUTO:
        # Version 1 policy:
        # Prefer local AI to minimize cloud cost.
        #
        # Later versions will consider:
        # - task complexity
        # - privacy
        # - required capabilities
        # - cost
        # - latency
        # - provider health
        # - context size
        # - tool requirements
        # - local hardware load
        # - user preferences
        if local_available:
            return self.local_provider

        if cloud_available:
            return self.cloud_provider

        # Neither provider is available.
        # Raise a structured diagnostic error rather than
        # failing with an unexplained generic exception.
        raise NoProviderAvailableError(
            local_available=local_available,
            cloud_available=cloud_available,
            online=online,
        )