"""ASGI entry point: `uvicorn creditrisk.main:app`."""

from creditrisk.adapters.api.app import create_app

app = create_app()
