"""
Table des gains de la machine à sous.
Calcul des gains basé sur les combinaisons de symboles.
"""
import logging
from typing import Dict, List, Optional, Tuple
from config import get_settings

logger = logging.getLogger(__name__)


class PaytableManager:
    """Gestionnaire de la table des gains"""
    
    def __init__(self):
        self.settings = get_settings()
        self.paytable: Dict[str, int] = {}
        self._load_paytable()
    
    def _load_paytable(self):
        """Charge la table des gains depuis la configuration"""
        self.paytable.clear()
        
        paytable_config = self.settings.paytable
        if not paytable_config:
            # Table des gains par défaut
            paytable_config = {
                # 5 identiques
                "🍒🍒🍒🍒🍒": 500,
                "🍋🍋🍋🍋🍋": 800,
                "🍊🍊🍊🍊🍊": 1200,
                "🍇🍇🍇🍇🍇": 2000,
                "🔔🔔🔔🔔🔔": 5000,
                "⭐⭐⭐⭐⭐": 10000,
                "💎💎💎💎💎": 25000,
                "🎰🎰🎰🎰🎰": 50000,
                
                # 4 identiques
                "🍒🍒🍒🍒": 100,
                "🍋🍋🍋🍋": 200,
                "🍊🍊🍊🍊": 300,
                "🍇🍇🍇🍇": 500,
                "🔔🔔🔔🔔": 1000,
                "⭐⭐⭐⭐": 2000,
                "💎💎💎💎": 5000,
                "🎰🎰🎰🎰": 10000,
                
                # 3 identiques
                "🍒🍒🍒": 20,
                "🍋🍋🍋": 40,
                "🍊🍊🍊": 60,
                "🍇🍇🍇": 100,
                "🔔🔔🔔": 200,
                "⭐⭐⭐": 500,
                "💎💎💎": 1000,
                "🎰🎰🎰": 2000
            }
        
        self.paytable = paytable_config.copy()
        logger.info(f"Table des gains chargée: {len(self.paytable)} combinaisons")
    
    def calculate_win(self, reels: List[str]) -> Tuple[int, List[Dict]]:
        """
        Calcule les gains pour une combinaison de rouleaux.
        
        Args:
            reels: Liste des 5 symboles des rouleaux
            
        Returns:
            Tuple (montant_total, détails_des_gains)
        """
        if len(reels) != 5:
            return 0, []
        
        total_win = 0
        winning_combinations = []
        
        # Analyser les combinaisons possibles
        combinations = self._find_winning_combinations(reels)
        
        for combination in combinations:
            pattern = combination['pattern']
            if pattern in self.paytable:
                win_amount = self.paytable[pattern]
                total_win += win_amount
                
                combination['win_amount'] = win_amount
                winning_combinations.append(combination)
                
                logger.debug(f"Combinaison gagnante: {pattern} = {win_amount} crédits")
        
        if total_win > 0:
            logger.info(f"Gain total: {total_win} crédits pour {reels}")
        
        return total_win, winning_combinations
    
    def _find_winning_combinations(self, reels: List[str]) -> List[Dict]:
        """
        Trouve toutes les combinaisons gagnantes dans les rouleaux.
        
        Args:
            reels: Liste des 5 symboles
            
        Returns:
            Liste des combinaisons trouvées
        """
        combinations = []
        
        # Compter les occurrences de chaque symbole
        symbol_positions = {}
        for i, symbol in enumerate(reels):
            if symbol not in symbol_positions:
                symbol_positions[symbol] = []
            symbol_positions[symbol].append(i)
        
        # Vérifier les combinaisons de 3, 4 et 5 symboles identiques
        for symbol, positions in symbol_positions.items():
            count = len(positions)
            
            if count >= 3:  # Au moins 3 symboles identiques
                # Vérifier 5 identiques
                if count == 5:
                    pattern = symbol * 5
                    combinations.append({
                        'symbol': symbol,
                        'count': 5,
                        'positions': positions,
                        'pattern': pattern,
                        'type': 'five_of_a_kind'
                    })
                
                # Vérifier 4 identiques
                elif count == 4:
                    pattern = symbol * 4
                    combinations.append({
                        'symbol': symbol,
                        'count': 4,
                        'positions': positions,
                        'pattern': pattern,
                        'type': 'four_of_a_kind'
                    })
                
                # Vérifier 3 identiques
                elif count == 3:
                    pattern = symbol * 3
                    combinations.append({
                        'symbol': symbol,
                        'count': 3,
                        'positions': positions,
                        'pattern': pattern,
                        'type': 'three_of_a_kind'
                    })
        
        # Trier par priorité (5 avant 4 avant 3)
        combinations.sort(key=lambda x: x['count'], reverse=True)
        
        return combinations
    
    def get_win_for_combination(self, pattern: str) -> int:
        """
        Retourne le gain pour une combinaison spécifique.
        
        Args:
            pattern: Pattern de la combinaison (ex: "🍒🍒🍒")
            
        Returns:
            Montant du gain (0 si pas de gain)
        """
        return self.paytable.get(pattern, 0)
    
    def get_all_combinations(self) -> Dict[str, int]:
        """Retourne toutes les combinaisons gagnantes"""
        return self.paytable.copy()
    
    def get_max_win(self) -> Tuple[str, int]:
        """
        Retourne la combinaison avec le plus gros gain.
        
        Returns:
            Tuple (pattern, montant)
        """
        if not self.paytable:
            return "", 0
        
        max_pattern = max(self.paytable.keys(), key=lambda k: self.paytable[k])
        return max_pattern, self.paytable[max_pattern]
    
    def get_min_win(self) -> Tuple[str, int]:
        """
        Retourne la combinaison avec le plus petit gain.
        
        Returns:
            Tuple (pattern, montant)
        """
        if not self.paytable:
            return "", 0
        
        min_pattern = min(self.paytable.keys(), key=lambda k: self.paytable[k])
        return min_pattern, self.paytable[min_pattern]
    
    def get_combinations_by_symbol(self, symbol: str) -> List[Tuple[str, int]]:
        """
        Retourne toutes les combinaisons pour un symbole donné.
        
        Args:
            symbol: Symbole à rechercher
            
        Returns:
            Liste de tuples (pattern, montant)
        """
        combinations = []
        for pattern, amount in self.paytable.items():
            if symbol in pattern:
                combinations.append((pattern, amount))
        
        # Trier par montant décroissant
        combinations.sort(key=lambda x: x[1], reverse=True)
        return combinations
    
    def simulate_win_probability(self, trials: int = 100000) -> Dict[str, float]:
        """
        Simule la probabilité de gain (pour analyse).
        
        Args:
            trials: Nombre de simulations
            
        Returns:
            Dictionnaire des probabilités
        """
        from .reels import ReelManager
        
        reel_manager = ReelManager()
        wins = {}
        total_wins = 0
        total_amount = 0
        
        for _ in range(trials):
            reels = reel_manager.generate_spin()
            win_amount, combinations = self.calculate_win(reels)
            
            if win_amount > 0:
                total_wins += 1
                total_amount += win_amount
                
                for combo in combinations:
                    pattern = combo['pattern']
                    wins[pattern] = wins.get(pattern, 0) + 1
        
        # Calculer les probabilités
        probabilities = {}
        for pattern, count in wins.items():
            probabilities[pattern] = count / trials
        
        probabilities['total_win_rate'] = total_wins / trials
        probabilities['average_win'] = total_amount / total_wins if total_wins > 0 else 0
        probabilities['rtp'] = total_amount / (trials * 50)  # RTP approximatif (coût 50)
        
        return probabilities
    
    def get_paytable_info(self) -> Dict[str, any]:
        """Retourne les informations de la table des gains"""
        if not self.paytable:
            return {}
        
        max_pattern, max_amount = self.get_max_win()
        min_pattern, min_amount = self.get_min_win()
        
        # Grouper par type de combinaison
        by_count = {'3': [], '4': [], '5': []}
        for pattern, amount in self.paytable.items():
            count = len(pattern.replace(' ', '')) // len(pattern.split()[0]) if ' ' in pattern else len(pattern)
            if pattern.count(pattern[0]) == len(pattern):  # Vérifier si tous identiques
                count_key = str(len(pattern))
                if count_key in by_count:
                    by_count[count_key].append((pattern, amount))
        
        return {
            'total_combinations': len(self.paytable),
            'max_win': {'pattern': max_pattern, 'amount': max_amount},
            'min_win': {'pattern': min_pattern, 'amount': min_amount},
            'by_count': by_count,
            'total_payout': sum(self.paytable.values())
        }
    
    def reload_paytable(self):
        """Recharge la table des gains depuis la configuration"""
        self._load_paytable()
        logger.info("Table des gains rechargée")
