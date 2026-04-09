from __future__ import annotations

import logging

from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from app.core.settings import get_settings

_logger = logging.getLogger(__name__)
_configured = False


def configure_telemetry_for_app(app, service_name: str = "ai-email-api") -> bool:
    global _configured

    settings = get_settings()
    connection_string = settings.applicationinsights_connection_string

    if not connection_string:
        _logger.warning("Application Insights telemetry disabled: missing connection string.")
        return False

    if not _configured:
        configure_azure_monitor(
            connection_string=connection_string,
        )
        _configured = True
        _logger.info("Azure Monitor configured for service=%s", service_name)

    FastAPIInstrumentor.instrument_app(app)
    _logger.info("FastAPI instrumentation enabled for service=%s", service_name)
    return True


def get_tracer(name: str = "ai-email-workflow"):
    return trace.get_tracer(name)
