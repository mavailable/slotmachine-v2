"""
Schémas Pydantic pour l'API de la machine à sous.
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum


class GameStateEnum(str, Enum):
    """États de jeu pour l'API"""
    INIT = "INIT"
    WAIT_TAG = "WAIT_TAG"
    WAIT_START = "WAIT_START"
    SELECT_LOCKS = "SELECT_LOCKS"
    ROLLING = "ROLLING"
    EVAL = "EVAL"
    WIN = "WIN"
    LOSE = "LOSE"
    ERROR = "ERROR"
    MAINTENANCE = "MAINTENANCE"


class PlayerData(BaseModel):
    """Données du joueur"""
    player_uid: Optional[str] = None
    credits: int = 0
    spin_cost: int = 50
    can_use_locks: bool = False
    locks_selected: List[bool] = Field(default_factory=lambda: [False] * 5)
    
    current_reels: List[str] = Field(default_factory=lambda: [""] * 5)
    last_win_amount: int = 0
    
    total_spins: int = 0
    total_wins: int = 0
    total_winnings: int = 0
    
    error_message: Optional[str] = None


class SpinResult(BaseModel):
    """Résultat d'un spin"""
    reels: List[str]
    win_amount: int
    combinations: List[Dict[str, Any]]
    timestamp: float


class GameStatus(BaseModel):
    """État complet de la machine"""
    state: GameStateEnum
    data: PlayerData
    timestamp: float


class StartSpinRequest(BaseModel):
    """Requête pour démarrer un spin"""
    use_locks: bool = False


class SetLocksRequest(BaseModel):
    """Requête pour définir les verrous"""
    locks: List[bool] = Field(..., min_items=5, max_items=5)


class WebSocketMessage(BaseModel):
    """Message WebSocket générique"""
    type: str = Field(..., alias="t")
    data: Dict[str, Any] = Field(default_factory=dict)


class RFIDTagEvent(BaseModel):
    """Événement tag RFID"""
    uid: str
    credits: int
    data: Optional[str] = None


class ButtonEvent(BaseModel):
    """Événement bouton"""
    button: int
    state: str


class SpinFrameEvent(BaseModel):
    """Frame d'animation de spin"""
    frame: int
    total_frames: int
    reels: List[str]


class StateChangeEvent(BaseModel):
    """Changement d'état"""
    state: str
    data: Dict[str, Any]


class LockStateEvent(BaseModel):
    """État de la serrure"""
    lock_state: bool
    sensor_state: bool


class ErrorResponse(BaseModel):
    """Réponse d'erreur"""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


class SuccessResponse(BaseModel):
    """Réponse de succès"""
    success: bool = True
    message: str = ""
    data: Optional[Dict[str, Any]] = None


class HardwareStatus(BaseModel):
    """État du hardware"""
    buttons: List[bool]
    leds: List[bool]
    lock_state: bool
    lock_sensor: bool
    rfid_monitoring: bool


class SystemInfo(BaseModel):
    """Informations système"""
    version: str = "1.0.0"
    simulation_mode: bool
    uptime: float
    total_spins: int = 0
    total_wins: int = 0


class PaytableInfo(BaseModel):
    """Informations sur la table des gains"""
    total_combinations: int
    max_win: Dict[str, Any]
    min_win: Dict[str, Any]
    total_payout: int


class SymbolInfo(BaseModel):
    """Information sur un symbole"""
    symbol: str
    weight: int
    value: int
    probability: float


class ReelStats(BaseModel):
    """Statistiques des rouleaux"""
    total_symbols: int
    total_weight: int
    symbols: List[SymbolInfo]
