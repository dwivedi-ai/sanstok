"""The HTTP interface: JSON under /api/v1, for the frontend on this computer and for nobody else."""

from .app import BASE, create_app

__all__ = ["BASE", "create_app"]
