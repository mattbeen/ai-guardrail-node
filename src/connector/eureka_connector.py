"""
Eureka Client Manager for service registration and discovery.
Manages Eureka client lifecycle and provides a clean interface for Eureka operations.
"""
import os
import logging
from fastapi import FastAPI
from dotenv import load_dotenv, find_dotenv
from typing import Optional

load_dotenv(find_dotenv())

logger = logging.getLogger(__name__)


class EurekaClientManager:
    """
    Singleton class to manage Eureka client initialization and lifecycle.
    Handles both service registration and service discovery.
    """
    _instance: Optional['EurekaClientManager'] = None
    _initialized: bool = False

    def __new__(cls):
        """Singleton pattern implementation."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Initialize the manager with configuration from environment variables."""
        if not self._initialized:
            self.eureka_server = os.getenv('EUREKA_SERVER')
            self.app_name = os.getenv(
                'SERVICE_NAME', 'gc-term-sheet-adapter-service')
            self.rest_port = int(os.getenv('PORT', '13434'))
            self.eureka_enabled = os.getenv(
                'EUREKA_ENABLED', 'false').lower() in ('true', '1', 'yes', 'on')
            self._initialized = True

    def is_initialized(self) -> bool:
        """
        Check if Eureka client is already initialized.

        Returns:
            True if Eureka client is initialized, False otherwise
        """
        try:
            from py_eureka_client import eureka_client
            # Check if Eureka client has been initialized by checking internal state
            if hasattr(eureka_client, '_eureka_client') and eureka_client._eureka_client is not None:
                return True
            # Alternative check: try to access the eureka_server_url
            if hasattr(eureka_client, 'eureka_server_url') and eureka_client.eureka_server_url:
                return True
            return False
        except Exception:
            return False

    async def ensure_initialized(
        self,
        app: Optional[FastAPI] = None,
        eureka_server: Optional[str] = None,
        app_name: Optional[str] = None,
        instance_port: Optional[int] = None
    ) -> bool:
        """
        Unified method to ensure Eureka client is initialized.
        Automatically handles both discovery and registration based on configuration.

        - If EUREKA_ENABLED is true: Initializes with registration (which also enables discovery)
        - If EUREKA_ENABLED is false: Initializes for discovery only

        Args:
            app: FastAPI application instance (optional, for compatibility)
            eureka_server: Eureka server URL (defaults to EUREKA_SERVER env var)
            app_name: Application name (defaults to SERVICE_NAME env var)
            instance_port: Port number for registration (defaults to PORT env var, only used if registering)

        Returns:
            True if Eureka is initialized (or was already initialized), False otherwise
        """
        # Check if already initialized
        if self.is_initialized():
            logger.debug("Eureka client already initialized")
            return True

        # Get configuration
        server = eureka_server or self.eureka_server
        name = app_name or self.app_name
        port = instance_port or self.rest_port

        if not server:
            logger.warning(
                "EUREKA_SERVER not set, cannot initialize Eureka client")
            return False

        try:
            from py_eureka_client import eureka_client

            # If registration is enabled, initialize with registration (which also enables discovery)
            if self.eureka_enabled:
                await eureka_client.init_async(
                    eureka_server=server,
                    app_name=name,
                    instance_port=port,
                )
                logger.info(
                    f"Successfully initialized and registered service '{name}' with Eureka server at {server}")
            else:
                logger.info(
                    f"Eureka client does not have registration enabled")
            return True
        except ImportError:
            logger.error(
                "py-eureka-client is not installed. Please install it: pip install py-eureka-client")
            return False
        except Exception as e:
            error_msg = str(e).lower()
            # If already initialized, that's fine
            if "already" in error_msg or "initialized" in error_msg:
                logger.debug("Eureka client was already initialized")
                return True
            logger.error(f"Failed to initialize Eureka client: {e}")
            return False

    async def stop(self) -> bool:
        """
        Stop and deregister the service from Eureka server.

        Returns:
            True if stop was successful, False otherwise
        """
        if not self.eureka_enabled:
            return False

        try:
            from py_eureka_client import eureka_client
            await eureka_client.stop_async()
            logger.info("Successfully deregistered service from Eureka")
            return True
        except Exception as e:
            logger.error(f"Failed to deregister from Eureka: {e}")
            return False


# Global singleton instance
_eureka_manager = EurekaClientManager()


def get_eureka_manager() -> EurekaClientManager:
    """
    Get the singleton EurekaClientManager instance.

    Returns:
        The singleton EurekaClientManager instance
    """
    return _eureka_manager
