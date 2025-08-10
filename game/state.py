"""
États de la machine à sous et gestion de la FSM (Finite State Machine).
"""
from enum import Enum
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class GameState(Enum):
    """États possibles de la machine à sous"""
    INIT = "INIT"                   # Initialisation
    WAIT_TAG = "WAIT_TAG"          # Attente d'un tag RFID
    WAIT_START = "WAIT_START"      # Attente du bouton START
    SELECT_LOCKS = "SELECT_LOCKS"  # Sélection des verrous (optionnel)
    ROLLING = "ROLLING"            # Rouleaux en rotation
    EVAL = "EVAL"                  # Évaluation du résultat
    WIN = "WIN"                    # Victoire
    LOSE = "LOSE"                  # Défaite
    ERROR = "ERROR"                # Erreur
    MAINTENANCE = "MAINTENANCE"    # Maintenance


class StateData:
    """Données associées à un état"""
    
    def __init__(self):
        # Informations du joueur
        self.player_uid: Optional[str] = None
        self.credits: int = 0
        
        # Paramètres du jeu
        self.spin_cost: int = 50
        self.can_use_locks: bool = False
        self.locks_selected: list[bool] = [False] * 5  # 5 rouleaux
        
        # Résultat du spin
        self.current_reels: list[str] = [""] * 5
        self.last_result: Optional[Dict[str, Any]] = None
        self.last_win_amount: int = 0
        
        # Statistiques
        self.total_spins: int = 0
        self.total_wins: int = 0
        self.total_winnings: int = 0
        
        # Métadonnées
        self.last_state_change: float = 0
        self.error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertit les données en dictionnaire"""
        return {
            'player_uid': self.player_uid,
            'credits': self.credits,
            'spin_cost': self.spin_cost,
            'can_use_locks': self.can_use_locks,
            'locks_selected': self.locks_selected,
            'current_reels': self.current_reels,
            'last_result': self.last_result,
            'last_win_amount': self.last_win_amount,
            'total_spins': self.total_spins,
            'total_wins': self.total_wins,
            'total_winnings': self.total_winnings,
            'error_message': self.error_message
        }
    
    def reset_player(self):
        """Remet à zéro les données du joueur"""
        self.player_uid = None
        self.credits = 0
        self.can_use_locks = False
        self.locks_selected = [False] * 5
        self.current_reels = [""] * 5
        self.last_result = None
        self.last_win_amount = 0
        self.total_spins = 0
        self.total_wins = 0
        self.total_winnings = 0
        self.error_message = None
    
    def can_afford_spin(self) -> bool:
        """Vérifie si le joueur a assez de crédits"""
        return self.credits >= self.spin_cost
    
    def deduct_credits(self, amount: int) -> bool:
        """
        Déduit des crédits.
        
        Args:
            amount: Montant à déduire
            
        Returns:
            True si la déduction a réussi
        """
        if self.credits >= amount:
            self.credits -= amount
            return True
        return False
    
    def add_credits(self, amount: int):
        """Ajoute des crédits"""
        self.credits += amount
    
    def get_lock_count(self) -> int:
        """Retourne le nombre de verrous sélectionnés"""
        return sum(self.locks_selected)
    
    def set_lock(self, reel_index: int, locked: bool) -> bool:
        """
        Active/désactive un verrou.
        
        Args:
            reel_index: Index du rouleau (0-4)
            locked: True pour verrouiller
            
        Returns:
            True si l'opération a réussi
        """
        if not (0 <= reel_index < 5):
            return False
        
        if not self.can_use_locks:
            return False
        
        # Vérifier la limite de verrous
        if locked and self.get_lock_count() >= 3:  # Max 3 verrous
            return False
        
        self.locks_selected[reel_index] = locked
        return True
    
    def clear_locks(self):
        """Supprime tous les verrous"""
        self.locks_selected = [False] * 5


class StateMachine:
    """Machine à états pour la logique de jeu"""
    
    def __init__(self):
        self.current_state = GameState.INIT
        self.data = StateData()
        self.state_callbacks: Dict[GameState, list] = {}
        
        # Transitions autorisées
        self.transitions = {
            GameState.INIT: [GameState.WAIT_TAG, GameState.ERROR],
            GameState.WAIT_TAG: [GameState.WAIT_START, GameState.ERROR, GameState.MAINTENANCE],
            GameState.WAIT_START: [GameState.SELECT_LOCKS, GameState.ROLLING, GameState.WAIT_TAG, GameState.ERROR],
            GameState.SELECT_LOCKS: [GameState.ROLLING, GameState.WAIT_START, GameState.ERROR],
            GameState.ROLLING: [GameState.EVAL, GameState.ERROR],
            GameState.EVAL: [GameState.WIN, GameState.LOSE, GameState.ERROR],
            GameState.WIN: [GameState.WAIT_START, GameState.WAIT_TAG, GameState.ERROR],
            GameState.LOSE: [GameState.WAIT_START, GameState.SELECT_LOCKS, GameState.WAIT_TAG, GameState.ERROR],
            GameState.ERROR: [GameState.INIT, GameState.MAINTENANCE],
            GameState.MAINTENANCE: [GameState.INIT]
        }
    
    def can_transition_to(self, new_state: GameState) -> bool:
        """Vérifie si une transition est autorisée"""
        return new_state in self.transitions.get(self.current_state, [])
    
    def transition_to(self, new_state: GameState, reason: str = "") -> bool:
        """
        Effectue une transition d'état.
        
        Args:
            new_state: Nouvel état
            reason: Raison de la transition
            
        Returns:
            True si la transition a réussi
        """
        if not self.can_transition_to(new_state):
            logger.warning(f"Transition interdite: {self.current_state} -> {new_state}")
            return False
        
        old_state = self.current_state
        self.current_state = new_state
        
        # Mettre à jour le timestamp
        import time
        self.data.last_state_change = time.time()
        
        logger.info(f"Transition: {old_state} -> {new_state} ({reason})")
        
        # Appeler les callbacks
        self._notify_state_change(old_state, new_state)
        
        return True
    
    def force_state(self, new_state: GameState, reason: str = "Force"):
        """Force un changement d'état (sans vérification)"""
        old_state = self.current_state
        self.current_state = new_state
        
        import time
        self.data.last_state_change = time.time()
        
        logger.warning(f"État forcé: {old_state} -> {new_state} ({reason})")
        self._notify_state_change(old_state, new_state)
    
    def get_state(self) -> GameState:
        """Retourne l'état actuel"""
        return self.current_state
    
    def get_data(self) -> StateData:
        """Retourne les données d'état"""
        return self.data
    
    def register_callback(self, state: GameState, callback):
        """Enregistre un callback pour un état"""
        if state not in self.state_callbacks:
            self.state_callbacks[state] = []
        self.state_callbacks[state].append(callback)
    
    def _notify_state_change(self, old_state: GameState, new_state: GameState):
        """Notifie les callbacks du changement d'état"""
        import asyncio
        import inspect
        
        # Callbacks pour le nouvel état
        if new_state in self.state_callbacks:
            for callback in self.state_callbacks[new_state]:
                try:
                    if inspect.iscoroutinefunction(callback):
                        # Callback asynchrone - créer une tâche
                        asyncio.create_task(callback(old_state, new_state, self.data))
                    else:
                        # Callback synchrone - appel direct
                        callback(old_state, new_state, self.data)
                except Exception as e:
                    logger.error(f"Erreur callback état {new_state}: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertit l'état complet en dictionnaire"""
        return {
            'state': self.current_state.value,
            'data': self.data.to_dict(),
            'timestamp': self.data.last_state_change
        }
