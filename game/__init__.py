"""
Package Game pour la machine à sous.
Moteur de jeu, états, rouleaux et table des gains.
"""

from .state import StateMachine, GameState, StateData
from .reels import ReelManager, Symbol
from .paytable import PaytableManager
from .engine import GameEngine

__all__ = [
    'StateMachine',
    'GameState', 
    'StateData',
    'ReelManager',
    'Symbol',
    'PaytableManager',
    'GameEngine'
]
