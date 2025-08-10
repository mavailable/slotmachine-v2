"""
Tests pour la FSM et les états de jeu.
"""
import pytest
from game.state import StateMachine, GameState, StateData


class TestStateMachine:
    
    def test_initial_state(self):
        """Test de l'état initial"""
        sm = StateMachine()
        assert sm.get_state() == GameState.INIT
        assert isinstance(sm.get_data(), StateData)
    
    def test_valid_transitions(self):
        """Test des transitions valides"""
        sm = StateMachine()
        
        # INIT → WAIT_TAG
        assert sm.transition_to(GameState.WAIT_TAG, "Test")
        assert sm.get_state() == GameState.WAIT_TAG
        
        # WAIT_TAG → WAIT_START
        assert sm.transition_to(GameState.WAIT_START, "Test")
        assert sm.get_state() == GameState.WAIT_START
        
        # WAIT_START → ROLLING
        assert sm.transition_to(GameState.ROLLING, "Test")
        assert sm.get_state() == GameState.ROLLING
    
    def test_invalid_transitions(self):
        """Test des transitions invalides"""
        sm = StateMachine()
        
        # INIT → WIN (invalide)
        assert not sm.transition_to(GameState.WIN, "Test")
        assert sm.get_state() == GameState.INIT
        
        # INIT → ROLLING (invalide)
        assert not sm.transition_to(GameState.ROLLING, "Test")
        assert sm.get_state() == GameState.INIT
    
    def test_force_state(self):
        """Test du forçage d'état"""
        sm = StateMachine()
        
        # Forcer un état invalide
        sm.force_state(GameState.WIN, "Force test")
        assert sm.get_state() == GameState.WIN
    
    def test_state_data(self):
        """Test des données d'état"""
        sm = StateMachine()
        data = sm.get_data()
        
        # État initial
        assert data.credits == 0
        assert data.player_uid is None
        assert data.can_use_locks == False
        assert len(data.locks_selected) == 5
        assert all(not lock for lock in data.locks_selected)
    
    def test_to_dict(self):
        """Test de la sérialisation"""
        sm = StateMachine()
        sm.transition_to(GameState.WAIT_TAG, "Test")
        
        data = sm.to_dict()
        assert 'state' in data
        assert 'data' in data
        assert 'timestamp' in data
        assert data['state'] == 'WAIT_TAG'


class TestStateData:
    
    def test_credits_management(self):
        """Test de la gestion des crédits"""
        data = StateData()
        
        # Ajouter des crédits
        data.add_credits(1000)
        assert data.credits == 1000
        
        # Déduire des crédits (valide)
        assert data.deduct_credits(50)
        assert data.credits == 950
        
        # Déduire des crédits (invalide)
        assert not data.deduct_credits(1000)
        assert data.credits == 950
    
    def test_can_afford_spin(self):
        """Test de vérification des crédits"""
        data = StateData()
        data.spin_cost = 50
        
        # Pas assez de crédits
        assert not data.can_afford_spin()
        
        # Assez de crédits
        data.add_credits(100)
        assert data.can_afford_spin()
        
        # Exactement le bon montant
        data.credits = 50
        assert data.can_afford_spin()
    
    def test_locks_management(self):
        """Test de la gestion des verrous"""
        data = StateData()
        data.can_use_locks = True
        
        # Activer un verrou
        assert data.set_lock(0, True)
        assert data.locks_selected[0] == True
        assert data.get_lock_count() == 1
        
        # Activer plus de verrous
        assert data.set_lock(1, True)
        assert data.set_lock(2, True)
        assert data.get_lock_count() == 3
        
        # Essayer d'activer un 4ème verrou (max 3)
        assert not data.set_lock(3, True)
        assert data.get_lock_count() == 3
        
        # Désactiver un verrou
        assert data.set_lock(0, False)
        assert data.get_lock_count() == 2
        
        # Maintenant on peut en activer un nouveau
        assert data.set_lock(3, True)
        assert data.get_lock_count() == 3
    
    def test_locks_without_permission(self):
        """Test des verrous sans permission"""
        data = StateData()
        data.can_use_locks = False
        
        # Ne peut pas activer de verrous
        assert not data.set_lock(0, True)
        assert data.get_lock_count() == 0
    
    def test_clear_locks(self):
        """Test du nettoyage des verrous"""
        data = StateData()
        data.can_use_locks = True
        
        # Activer quelques verrous
        data.set_lock(0, True)
        data.set_lock(2, True)
        assert data.get_lock_count() == 2
        
        # Nettoyer
        data.clear_locks()
        assert data.get_lock_count() == 0
        assert all(not lock for lock in data.locks_selected)
    
    def test_reset_player(self):
        """Test de la réinitialisation du joueur"""
        data = StateData()
        
        # Configurer quelques données
        data.player_uid = "test123"
        data.credits = 1000
        data.total_spins = 10
        data.can_use_locks = True
        data.set_lock(0, True)
        
        # Réinitialiser
        data.reset_player()
        
        # Vérifier
        assert data.player_uid is None
        assert data.credits == 0
        assert data.total_spins == 0
        assert data.can_use_locks == False
        assert data.get_lock_count() == 0
    
    def test_to_dict(self):
        """Test de la sérialisation des données"""
        data = StateData()
        data.player_uid = "test123"
        data.credits = 1000
        
        result = data.to_dict()
        
        assert isinstance(result, dict)
        assert result['player_uid'] == "test123"
        assert result['credits'] == 1000
        assert 'locks_selected' in result
        assert 'current_reels' in result
