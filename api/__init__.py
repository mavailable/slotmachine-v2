"""
Package API pour la machine à sous.
Serveur FastAPI avec REST et WebSocket.
"""

from .server import app, run_server
from .schemas import *

__all__ = ['app', 'run_server']
