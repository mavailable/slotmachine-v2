"""
Gestion des rouleaux de la machine à sous.
Génération des symboles avec probabilités configurables.
"""
import random
import logging
from typing import List, Dict, Tuple
from config import get_settings

logger = logging.getLogger(__name__)


class Symbol:
    """Représente un symbole de rouleau"""
    
    def __init__(self, symbol: str, weight: int, value: int):
        self.symbol = symbol
        self.weight = weight  # Poids pour la génération aléatoire
        self.value = value    # Valeur du symbole
    
    def __str__(self):
        return self.symbol
    
    def __repr__(self):
        return f"Symbol('{self.symbol}', weight={self.weight}, value={self.value})"


class ReelManager:
    """Gestionnaire des rouleaux de la machine à sous"""
    
    def __init__(self):
        self.settings = get_settings()
        self.symbols: List[Symbol] = []
        self.weighted_symbols: List[str] = []
        self._load_symbols()
    
    def _load_symbols(self):
        """Charge les symboles depuis la configuration"""
        self.symbols.clear()
        self.weighted_symbols.clear()
        
        symbols_config = self.settings.symbols
        if not symbols_config:
            # Symboles par défaut
            symbols_config = [
                {"symbol": "🍒", "weight": 20, "value": 1},
                {"symbol": "🍋", "weight": 15, "value": 2},
                {"symbol": "🍊", "weight": 12, "value": 3},
                {"symbol": "🍇", "weight": 10, "value": 5},
                {"symbol": "🔔", "weight": 8, "value": 10},
                {"symbol": "⭐", "weight": 5, "value": 20},
                {"symbol": "💎", "weight": 2, "value": 50},
                {"symbol": "🎰", "weight": 1, "value": 100}
            ]
        
        # Créer les objets Symbol
        for symbol_config in symbols_config:
            symbol = Symbol(
                symbol_config["symbol"],
                symbol_config["weight"],
                symbol_config["value"]
            )
            self.symbols.append(symbol)
            
            # Ajouter à la liste pondérée
            for _ in range(symbol.weight):
                self.weighted_symbols.append(symbol.symbol)
        
        logger.info(f"{len(self.symbols)} symboles chargés")
        logger.debug(f"Symboles: {[s.symbol for s in self.symbols]}")
    
    def get_symbol_by_name(self, symbol_name: str) -> Symbol:
        """Récupère un symbole par son nom"""
        for symbol in self.symbols:
            if symbol.symbol == symbol_name:
                return symbol
        return None
    
    def get_all_symbols(self) -> List[Symbol]:
        """Retourne tous les symboles disponibles"""
        return self.symbols.copy()
    
    def generate_symbol(self) -> str:
        """
        Génère un symbole aléatoire basé sur les poids.
        
        Returns:
            Symbole généré
        """
        if not self.weighted_symbols:
            return "❓"  # Symbole d'erreur
        
        return random.choice(self.weighted_symbols)
    
    def generate_reel(self) -> str:
        """
        Génère le résultat d'un rouleau.
        
        Returns:
            Symbole du rouleau
        """
        return self.generate_symbol()
    
    def generate_spin(self, locked_reels: List[bool] = None, 
                     current_reels: List[str] = None) -> List[str]:
        """
        Génère le résultat d'un spin complet (5 rouleaux).
        
        Args:
            locked_reels: Liste des rouleaux verrouillés
            current_reels: Symboles actuels des rouleaux
            
        Returns:
            Liste des 5 symboles
        """
        if locked_reels is None:
            locked_reels = [False] * 5
        
        if current_reels is None:
            current_reels = [""] * 5
        
        result = []
        for i in range(5):
            if locked_reels[i] and current_reels[i]:
                # Rouleau verrouillé, garder le symbole actuel
                result.append(current_reels[i])
                logger.debug(f"Rouleau {i} verrouillé: {current_reels[i]}")
            else:
                # Générer un nouveau symbole
                symbol = self.generate_reel()
                result.append(symbol)
                logger.debug(f"Rouleau {i} généré: {symbol}")
        
        return result
    
    def simulate_spin_animation(self, final_result: List[str], 
                               duration: float = 3.0) -> List[List[str]]:
        """
        Simule l'animation des rouleaux avec des symboles intermédiaires.
        
        Args:
            final_result: Résultat final des rouleaux
            duration: Durée de l'animation en secondes
            
        Returns:
            Liste des états intermédiaires
        """
        frames = []
        steps_per_reel = max(10, int(duration * 10))  # 10 FPS minimum
        
        # Générer l'animation pour chaque rouleau
        for step in range(steps_per_reel):
            frame = []
            for reel_index in range(5):
                if step < steps_per_reel - (reel_index + 1) * 2:
                    # Rouleau encore en rotation
                    frame.append(self.generate_symbol())
                else:
                    # Rouleau arrêté sur le résultat final
                    frame.append(final_result[reel_index])
            frames.append(frame)
        
        return frames
    
    def get_symbol_probability(self, symbol_name: str) -> float:
        """
        Calcule la probabilité d'apparition d'un symbole.
        
        Args:
            symbol_name: Nom du symbole
            
        Returns:
            Probabilité (0.0 à 1.0)
        """
        symbol = self.get_symbol_by_name(symbol_name)
        if not symbol:
            return 0.0
        
        total_weight = sum(s.weight for s in self.symbols)
        return symbol.weight / total_weight if total_weight > 0 else 0.0
    
    def analyze_combination(self, reels: List[str]) -> Dict[str, int]:
        """
        Analyse une combinaison de rouleaux.
        
        Args:
            reels: Liste des 5 symboles
            
        Returns:
            Dictionnaire avec les statistiques de la combinaison
        """
        if len(reels) != 5:
            return {}
        
        # Compter les occurrences de chaque symbole
        symbol_counts = {}
        for symbol in reels:
            symbol_counts[symbol] = symbol_counts.get(symbol, 0) + 1
        
        # Trouver la meilleure combinaison
        max_count = max(symbol_counts.values()) if symbol_counts else 0
        best_symbol = None
        if max_count > 1:
            # Trouver le symbole avec la plus haute valeur parmi ceux avec le max d'occurrences
            candidates = [s for s, count in symbol_counts.items() if count == max_count]
            best_symbol = max(candidates, key=lambda s: self.get_symbol_by_name(s).value if self.get_symbol_by_name(s) else 0)
        
        return {
            'symbol_counts': symbol_counts,
            'max_count': max_count,
            'best_symbol': best_symbol,
            'is_winning': max_count >= 3,  # Au moins 3 symboles identiques
            'total_symbols': len(set(reels)),
            'sequence': reels
        }
    
    def get_reel_statistics(self) -> Dict[str, any]:
        """Retourne les statistiques des rouleaux"""
        total_weight = sum(s.weight for s in self.symbols)
        
        stats = {
            'total_symbols': len(self.symbols),
            'total_weight': total_weight,
            'symbols': []
        }
        
        for symbol in self.symbols:
            symbol_stats = {
                'symbol': symbol.symbol,
                'weight': symbol.weight,
                'value': symbol.value,
                'probability': symbol.weight / total_weight if total_weight > 0 else 0
            }
            stats['symbols'].append(symbol_stats)
        
        return stats
    
    def reload_symbols(self):
        """Recharge les symboles depuis la configuration"""
        self._load_symbols()
        logger.info("Symboles rechargés")
