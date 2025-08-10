"""
Tests pour les rouleaux et la génération de symboles.
"""
import pytest
from game.reels import ReelManager, Symbol


class TestSymbol:
    
    def test_symbol_creation(self):
        """Test de création d'un symbole"""
        symbol = Symbol("🍒", 20, 1)
        
        assert symbol.symbol == "🍒"
        assert symbol.weight == 20
        assert symbol.value == 1
        assert str(symbol) == "🍒"
    
    def test_symbol_repr(self):
        """Test de la représentation d'un symbole"""
        symbol = Symbol("💎", 2, 50)
        expected = "Symbol('💎', weight=2, value=50)"
        assert repr(symbol) == expected


class TestReelManager:
    
    def test_initialization(self):
        """Test de l'initialisation"""
        manager = ReelManager()
        
        assert len(manager.symbols) > 0
        assert len(manager.weighted_symbols) > 0
        
        # Vérifier que les symboles par défaut sont chargés
        symbol_names = [s.symbol for s in manager.symbols]
        assert "🍒" in symbol_names
        assert "💎" in symbol_names
    
    def test_get_symbol_by_name(self):
        """Test de récupération d'un symbole par nom"""
        manager = ReelManager()
        
        cherry = manager.get_symbol_by_name("🍒")
        assert cherry is not None
        assert cherry.symbol == "🍒"
        
        invalid = manager.get_symbol_by_name("❓")
        assert invalid is None
    
    def test_generate_symbol(self):
        """Test de génération de symbole"""
        manager = ReelManager()
        
        # Générer plusieurs symboles
        symbols = [manager.generate_symbol() for _ in range(100)]
        
        # Vérifier qu'ils sont tous valides
        valid_symbols = [s.symbol for s in manager.symbols]
        for symbol in symbols:
            assert symbol in valid_symbols
    
    def test_generate_reel(self):
        """Test de génération d'un rouleau"""
        manager = ReelManager()
        
        reel = manager.generate_reel()
        valid_symbols = [s.symbol for s in manager.symbols]
        assert reel in valid_symbols
    
    def test_generate_spin(self):
        """Test de génération d'un spin complet"""
        manager = ReelManager()
        
        # Spin normal (pas de verrous)
        spin = manager.generate_spin()
        assert len(spin) == 5
        
        valid_symbols = [s.symbol for s in manager.symbols]
        for symbol in spin:
            assert symbol in valid_symbols
    
    def test_generate_spin_with_locks(self):
        """Test de génération avec verrous"""
        manager = ReelManager()
        
        # Spin précédent
        current_reels = ["🍒", "🍋", "🍊", "🍇", "🔔"]
        locks = [True, False, True, False, False]
        
        # Nouveau spin avec verrous
        new_spin = manager.generate_spin(locks, current_reels)
        
        assert len(new_spin) == 5
        assert new_spin[0] == "🍒"  # Verrou activé
        assert new_spin[2] == "🍊"  # Verrou activé
        # Les autres rouleaux peuvent avoir changé
    
    def test_simulate_spin_animation(self):
        """Test de simulation d'animation"""
        manager = ReelManager()
        
        final_result = ["🍒", "🍒", "🍒", "🍒", "🍒"]
        frames = manager.simulate_spin_animation(final_result, duration=1.0)
        
        assert len(frames) >= 10  # Au moins 10 frames
        
        # La dernière frame doit correspondre au résultat final
        last_frame = frames[-1]
        assert last_frame == final_result
        
        # Vérifier que chaque frame a 5 symboles
        for frame in frames:
            assert len(frame) == 5
    
    def test_get_symbol_probability(self):
        """Test de calcul de probabilité"""
        manager = ReelManager()
        
        # Test avec un symbole existant
        prob_cherry = manager.get_symbol_probability("🍒")
        assert 0 < prob_cherry <= 1
        
        # Test avec un symbole inexistant
        prob_invalid = manager.get_symbol_probability("❓")
        assert prob_invalid == 0.0
        
        # Vérifier que la somme des probabilités = 1
        total_prob = sum(
            manager.get_symbol_probability(s.symbol) 
            for s in manager.symbols
        )
        assert abs(total_prob - 1.0) < 0.001  # Tolérance float
    
    def test_analyze_combination(self):
        """Test d'analyse de combinaison"""
        manager = ReelManager()
        
        # Combinaison gagnante
        winning_combo = ["🍒", "🍒", "🍒", "🍋", "🍊"]
        analysis = manager.analyze_combination(winning_combo)
        
        assert analysis['max_count'] == 3
        assert analysis['best_symbol'] == "🍒"
        assert analysis['is_winning'] == True
        assert analysis['total_symbols'] == 3
        
        # Combinaison perdante
        losing_combo = ["🍒", "🍋", "🍊", "🍇", "🔔"]
        analysis = manager.analyze_combination(losing_combo)
        
        assert analysis['max_count'] == 1
        assert analysis['is_winning'] == False
        assert analysis['total_symbols'] == 5
        
        # Combinaison parfaite
        perfect_combo = ["💎", "💎", "💎", "💎", "💎"]
        analysis = manager.analyze_combination(perfect_combo)
        
        assert analysis['max_count'] == 5
        assert analysis['best_symbol'] == "💎"
        assert analysis['is_winning'] == True
        assert analysis['total_symbols'] == 1
    
    def test_get_reel_statistics(self):
        """Test de récupération des statistiques"""
        manager = ReelManager()
        
        stats = manager.get_reel_statistics()
        
        assert 'total_symbols' in stats
        assert 'total_weight' in stats
        assert 'symbols' in stats
        
        assert stats['total_symbols'] == len(manager.symbols)
        assert len(stats['symbols']) == len(manager.symbols)
        
        # Vérifier qu'each symbol has required fields
        for symbol_stat in stats['symbols']:
            assert 'symbol' in symbol_stat
            assert 'weight' in symbol_stat
            assert 'value' in symbol_stat
            assert 'probability' in symbol_stat
    
    def test_empty_combination(self):
        """Test avec combinaison vide ou invalide"""
        manager = ReelManager()
        
        # Combinaison trop courte
        short_combo = ["🍒", "🍋", "🍊"]
        analysis = manager.analyze_combination(short_combo)
        assert analysis == {}
        
        # Combinaison vide
        empty_combo = []
        analysis = manager.analyze_combination(empty_combo)
        assert analysis == {}
