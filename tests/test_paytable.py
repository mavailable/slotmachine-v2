"""
Tests pour la table des gains.
"""
import pytest
from game.paytable import PaytableManager


class TestPaytableManager:
    
    def test_initialization(self):
        """Test de l'initialisation"""
        manager = PaytableManager()
        
        assert len(manager.paytable) > 0
        
        # Vérifier que les combinaisons par défaut sont chargées
        assert "🍒🍒🍒🍒🍒" in manager.paytable
        assert "💎💎💎💎💎" in manager.paytable
        assert "🍒🍒🍒" in manager.paytable
    
    def test_calculate_win_losing_combination(self):
        """Test de calcul de gain pour combinaison perdante"""
        manager = PaytableManager()
        
        # Combinaison sans gain
        losing_combo = ["🍒", "🍋", "🍊", "🍇", "🔔"]
        win_amount, combinations = manager.calculate_win(losing_combo)
        
        assert win_amount == 0
        assert len(combinations) == 0
    
    def test_calculate_win_three_of_kind(self):
        """Test de calcul de gain pour 3 identiques"""
        manager = PaytableManager()
        
        # 3 cerises
        three_cherries = ["🍒", "🍒", "🍒", "🍋", "🍊"]
        win_amount, combinations = manager.calculate_win(three_cherries)
        
        assert win_amount > 0
        assert len(combinations) == 1
        assert combinations[0]['pattern'] == "🍒🍒🍒"
        assert combinations[0]['count'] == 3
        assert combinations[0]['type'] == 'three_of_a_kind'
    
    def test_calculate_win_four_of_kind(self):
        """Test de calcul de gain pour 4 identiques"""
        manager = PaytableManager()
        
        # 4 cerises
        four_cherries = ["🍒", "🍒", "🍒", "🍒", "🍋"]
        win_amount, combinations = manager.calculate_win(four_cherries)
        
        assert win_amount > 0
        assert len(combinations) == 1
        assert combinations[0]['pattern'] == "🍒🍒🍒🍒"
        assert combinations[0]['count'] == 4
        assert combinations[0]['type'] == 'four_of_a_kind'
    
    def test_calculate_win_five_of_kind(self):
        """Test de calcul de gain pour 5 identiques"""
        manager = PaytableManager()
        
        # 5 cerises
        five_cherries = ["🍒", "🍒", "🍒", "🍒", "🍒"]
        win_amount, combinations = manager.calculate_win(five_cherries)
        
        assert win_amount > 0
        assert len(combinations) == 1
        assert combinations[0]['pattern'] == "🍒🍒🍒🍒🍒"
        assert combinations[0]['count'] == 5
        assert combinations[0]['type'] == 'five_of_a_kind'
    
    def test_calculate_win_jackpot(self):
        """Test de calcul de gain pour jackpot"""
        manager = PaytableManager()
        
        # 5 diamants (plus haute valeur)
        jackpot = ["💎", "💎", "💎", "💎", "💎"]
        win_amount, combinations = manager.calculate_win(jackpot)
        
        assert win_amount > 0
        assert len(combinations) == 1
        
        # Vérifier que c'est le plus gros gain
        max_pattern, max_amount = manager.get_max_win()
        if max_pattern == "💎💎💎💎💎":
            assert win_amount == max_amount
    
    def test_get_win_for_combination(self):
        """Test de récupération de gain pour combinaison spécifique"""
        manager = PaytableManager()
        
        # Test avec combinaison existante
        win_amount = manager.get_win_for_combination("🍒🍒🍒")
        assert win_amount > 0
        
        # Test avec combinaison inexistante
        no_win = manager.get_win_for_combination("❓❓❓")
        assert no_win == 0
    
    def test_get_all_combinations(self):
        """Test de récupération de toutes les combinaisons"""
        manager = PaytableManager()
        
        all_combos = manager.get_all_combinations()
        
        assert isinstance(all_combos, dict)
        assert len(all_combos) > 0
        
        # Vérifier que c'est une copie (pas la référence originale)
        all_combos["TEST"] = 999
        assert "TEST" not in manager.paytable
    
    def test_get_max_min_win(self):
        """Test de récupération des gains min/max"""
        manager = PaytableManager()
        
        max_pattern, max_amount = manager.get_max_win()
        min_pattern, min_amount = manager.get_min_win()
        
        assert max_amount > 0
        assert min_amount > 0
        assert max_amount >= min_amount
        
        assert max_pattern in manager.paytable
        assert min_pattern in manager.paytable
        
        assert manager.paytable[max_pattern] == max_amount
        assert manager.paytable[min_pattern] == min_amount
    
    def test_get_combinations_by_symbol(self):
        """Test de récupération par symbole"""
        manager = PaytableManager()
        
        # Test avec cerise
        cherry_combos = manager.get_combinations_by_symbol("🍒")
        
        assert len(cherry_combos) > 0
        
        # Vérifier que toutes contiennent des cerises
        for pattern, amount in cherry_combos:
            assert "🍒" in pattern
            assert amount > 0
        
        # Vérifier l'ordre décroissant
        amounts = [amount for pattern, amount in cherry_combos]
        assert amounts == sorted(amounts, reverse=True)
        
        # Test avec symbole inexistant
        invalid_combos = manager.get_combinations_by_symbol("❓")
        assert len(invalid_combos) == 0
    
    def test_get_paytable_info(self):
        """Test de récupération des informations de paytable"""
        manager = PaytableManager()
        
        info = manager.get_paytable_info()
        
        assert 'total_combinations' in info
        assert 'max_win' in info
        assert 'min_win' in info
        assert 'by_count' in info
        assert 'total_payout' in info
        
        assert info['total_combinations'] == len(manager.paytable)
        assert info['total_payout'] == sum(manager.paytable.values())
        
        # Vérifier la structure max_win
        assert 'pattern' in info['max_win']
        assert 'amount' in info['max_win']
        
        # Vérifier la structure by_count
        assert '3' in info['by_count']
        assert '4' in info['by_count']
        assert '5' in info['by_count']
    
    def test_find_winning_combinations(self):
        """Test de détection des combinaisons gagnantes"""
        manager = PaytableManager()
        
        # Test avec combinaison multiple (ne devrait pas arriver normalement)
        # Mais testons la robustesse
        test_combo = ["🍒", "🍒", "🍒", "🍒", "🍒"]
        combinations = manager._find_winning_combinations(test_combo)
        
        assert len(combinations) == 1  # Seule la meilleure combinaison
        assert combinations[0]['count'] == 5
        assert combinations[0]['symbol'] == "🍒"
    
    def test_invalid_input(self):
        """Test avec entrées invalides"""
        manager = PaytableManager()
        
        # Combinaison trop courte
        short_combo = ["🍒", "🍒", "🍒"]
        win_amount, combinations = manager.calculate_win(short_combo)
        assert win_amount == 0
        assert len(combinations) == 0
        
        # Combinaison trop longue
        long_combo = ["🍒", "🍒", "🍒", "🍒", "🍒", "🍒"]
        win_amount, combinations = manager.calculate_win(long_combo)
        assert win_amount == 0
        assert len(combinations) == 0
        
        # Combinaison vide
        empty_combo = []
        win_amount, combinations = manager.calculate_win(empty_combo)
        assert win_amount == 0
        assert len(combinations) == 0
    
    def test_priority_order(self):
        """Test de l'ordre de priorité des combinaisons"""
        manager = PaytableManager()
        
        # Dans le cas improbable où on aurait plusieurs combinaisons
        # (ce qui ne devrait pas arriver avec 5 rouleaux)
        # Vérifier que 5 > 4 > 3 en priorité
        
        test_combo = ["🍒", "🍒", "🍒", "🍒", "🍒"]
        combinations = manager._find_winning_combinations(test_combo)
        
        # Doit retourner seulement le 5 of a kind
        assert len(combinations) == 1
        assert combinations[0]['count'] == 5
