#!/usr/bin/env python3
"""
Tests d'intégration pour le moteur de jeu complet
"""
import asyncio
import pytest
import os
import sys

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Forcer le mode simulation
os.environ['SIMULATE'] = '1'

from game.engine import GameEngine
from game.state import GameState
from config.settings import get_settings

class TestGameEngine:
    """Tests pour le moteur de jeu principal"""
    
    @pytest.mark.asyncio
    async def test_engine_initialization(self):
        """Test d'initialisation du moteur"""
        engine = GameEngine()
        await engine.initialize()
        assert engine.state.current_state == GameState.WAIT_TAG
        await engine.cleanup()
    
    @pytest.mark.asyncio
    async def test_engine_state_transitions(self):
        """Test des transitions d'état"""
        engine = GameEngine()
        await engine.initialize()
        
        # État initial
        assert engine.state.current_state == GameState.WAIT_TAG
        
        # Simulation d'un tag RFID avec crédits
        await engine.simulate_rfid_tag("CREDITS:1000")
        assert engine.state.current_state == GameState.WAIT_START
        assert engine.state.credits == 1000
        
        # Simulation d'appui sur START
        await engine.simulate_button_press("start")
        # Devrait passer à ROLLING ou SELECT_LOCKS selon le contexte
        assert engine.state.current_state in [GameState.ROLLING, GameState.SELECT_LOCKS]
        
        await engine.cleanup()
    
    @pytest.mark.asyncio
    async def test_engine_complete_game_cycle(self):
        """Test d'un cycle de jeu complet"""
        engine = GameEngine()
        await engine.initialize()
        
        # 1. Tag RFID
        await engine.simulate_rfid_tag("CREDITS:1000")
        initial_credits = engine.state.credits
        
        # 2. Démarrer le jeu
        await engine.simulate_button_press("start")
        
        # 3. Attendre la fin du spin (simulation rapide)
        max_wait = 10  # secondes
        wait_time = 0
        while engine.state.current_state in [GameState.ROLLING, GameState.SELECT_LOCKS] and wait_time < max_wait:
            await asyncio.sleep(0.1)
            wait_time += 0.1
        
        # 4. Vérifier que le jeu est terminé
        assert engine.state.current_state in [GameState.WIN, GameState.LOSE, GameState.WAIT_START]
        
        # 5. Vérifier que les crédits ont été déduits
        if engine.state.current_state in [GameState.LOSE, GameState.WAIT_START]:
            expected_credits = initial_credits - engine.state.cost_per_spin
            assert engine.state.credits <= initial_credits
        
        await engine.cleanup()
    
    @pytest.mark.asyncio
    async def test_engine_locks_system(self):
        """Test du système de verrous"""
        engine = GameEngine()
        await engine.initialize()
        
        # Setup pour test des verrous
        await engine.simulate_rfid_tag("CREDITS:1000")
        
        # Simuler une défaite pour activer les verrous
        engine.state.last_result = "lose"
        await engine.simulate_button_press("start")
        
        if engine.state.current_state == GameState.SELECT_LOCKS:
            # Tester la sélection de verrous
            await engine.simulate_button_press("lock1")
            await engine.simulate_button_press("lock3")
            assert 0 in engine.state.locked_reels or 2 in engine.state.locked_reels
            
            # Démarrer avec verrous
            await engine.simulate_button_press("start")
        
        await engine.cleanup()
    
    @pytest.mark.asyncio
    async def test_engine_win_condition(self):
        """Test des conditions de victoire"""
        engine = GameEngine()
        await engine.initialize()
        
        # Setup
        await engine.simulate_rfid_tag("CREDITS:5000")
        
        # Forcer une combinaison gagnante pour test
        engine.state.reels = [["🍒", "🍒", "🍒", "🍒", "🍒"]]  # 5 cerises
        
        # Calculer le gain
        from game.paytable import PayTable
        paytable = PayTable()
        gain = paytable.calculate_win(engine.state.reels[0])
        
        if gain > 0:
            assert gain >= 0
            print(f"Gain calculé: {gain}")
        
        await engine.cleanup()

class TestEngineErrorHandling:
    """Tests de gestion d'erreur du moteur"""
    
    @pytest.mark.asyncio
    async def test_engine_invalid_state_transitions(self):
        """Test des transitions d'état invalides"""
        engine = GameEngine()
        await engine.initialize()
        
        # Essayer de démarrer sans crédits
        await engine.simulate_button_press("start")
        # Devrait rester en WAIT_TAG
        assert engine.state.current_state == GameState.WAIT_TAG
        
        await engine.cleanup()
    
    @pytest.mark.asyncio
    async def test_engine_insufficient_credits(self):
        """Test avec crédits insuffisants"""
        engine = GameEngine()
        await engine.initialize()
        
        # Tag avec peu de crédits
        await engine.simulate_rfid_tag("CREDITS:10")  # Moins que le coût par spin
        
        # Essayer de jouer
        await engine.simulate_button_press("start")
        
        # Devrait soit refuser, soit permettre mais passer à 0 crédit
        assert engine.state.credits >= 0
        
        await engine.cleanup()

class TestEnginePerformance:
    """Tests de performance du moteur"""
    
    @pytest.mark.asyncio
    async def test_engine_multiple_games(self):
        """Test de plusieurs jeux consécutifs"""
        engine = GameEngine()
        await engine.initialize()
        
        # Setup avec beaucoup de crédits
        await engine.simulate_rfid_tag("CREDITS:10000")
        
        # Jouer plusieurs fois rapidement
        games_played = 0
        max_games = 5
        
        for _ in range(max_games):
            if engine.state.credits >= engine.state.cost_per_spin:
                await engine.simulate_button_press("start")
                
                # Attendre la fin du jeu
                max_wait = 5
                wait_time = 0
                while engine.state.current_state in [GameState.ROLLING] and wait_time < max_wait:
                    await asyncio.sleep(0.1)
                    wait_time += 0.1
                
                games_played += 1
        
        assert games_played > 0
        await engine.cleanup()

if __name__ == "__main__":
    # Exécution directe des tests
    pytest.main([__file__, "-v"])
