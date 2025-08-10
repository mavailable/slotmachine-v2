#!/usr/bin/env python3
"""
Tests pour la couche HAL (Hardware Abstraction Layer)
"""
import asyncio
import pytest
import os
import sys

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Forcer le mode simulation pour les tests
os.environ['SIMULATE'] = '1'

from hal.inputs import InputManager
from hal.leds_io import LEDManager
from hal.ledstrip_ws281x import LEDStripManager
from hal.rfid_mfrc522 import RFIDManager
from hal.lock_io import LockManager

class TestInputManager:
    """Tests pour la gestion des entrées"""
    
    @pytest.mark.asyncio
    async def test_input_manager_initialization(self):
        """Test d'initialisation du gestionnaire d'entrées"""
        manager = InputManager()
        await manager.initialize()
        assert manager.initialized
        await manager.cleanup()
    
    @pytest.mark.asyncio
    async def test_button_simulation(self):
        """Test de simulation des boutons"""
        manager = InputManager()
        await manager.initialize()
        
        # Test de simulation d'appui de bouton
        button_states = await manager.get_button_states()
        assert isinstance(button_states, dict)
        assert len(button_states) == 6  # 6 boutons configurés
        
        await manager.cleanup()

class TestLEDManager:
    """Tests pour la gestion des LEDs"""
    
    @pytest.mark.asyncio
    async def test_led_manager_initialization(self):
        """Test d'initialisation du gestionnaire LED"""
        manager = LEDManager()
        await manager.initialize()
        assert manager.initialized
        await manager.cleanup()
    
    @pytest.mark.asyncio
    async def test_led_control(self):
        """Test de contrôle des LEDs"""
        manager = LEDManager()
        await manager.initialize()
        
        # Test allumage/extinction
        await manager.set_led(0, True)
        await manager.set_led(0, False)
        
        # Test animation
        await manager.set_animation("idle")
        await asyncio.sleep(0.1)  # Courte pause pour l'animation
        
        await manager.cleanup()

class TestLEDStripManager:
    """Tests pour la gestion du ruban LED"""
    
    @pytest.mark.asyncio
    async def test_ledstrip_initialization(self):
        """Test d'initialisation du ruban LED"""
        manager = LEDStripManager()
        await manager.initialize()
        assert manager.initialized
        await manager.cleanup()
    
    @pytest.mark.asyncio
    async def test_ledstrip_animations(self):
        """Test des animations du ruban LED"""
        manager = LEDStripManager()
        await manager.initialize()
        
        # Test différentes animations
        animations = ["idle", "rolling", "win", "lose"]
        for animation in animations:
            await manager.set_animation(animation)
            await asyncio.sleep(0.1)
        
        await manager.cleanup()

class TestRFIDManager:
    """Tests pour la gestion RFID"""
    
    @pytest.mark.asyncio
    async def test_rfid_initialization(self):
        """Test d'initialisation du lecteur RFID"""
        manager = RFIDManager()
        await manager.initialize()
        assert manager.initialized
        await manager.cleanup()
    
    @pytest.mark.asyncio
    async def test_rfid_simulation(self):
        """Test de simulation RFID"""
        manager = RFIDManager()
        await manager.initialize()
        
        # En mode simulation, on peut simuler la lecture d'un tag
        # La lecture retourne None si aucun tag n'est présent
        tag_data = await manager.read_tag()
        # En simulation, devrait retourner None ou des données simulées
        assert tag_data is None or isinstance(tag_data, str)
        
        await manager.cleanup()

class TestLockManager:
    """Tests pour la gestion de la serrure"""
    
    @pytest.mark.asyncio
    async def test_lock_initialization(self):
        """Test d'initialisation de la serrure"""
        manager = LockManager()
        await manager.initialize()
        assert manager.initialized
        await manager.cleanup()
    
    @pytest.mark.asyncio
    async def test_lock_control(self):
        """Test de contrôle de la serrure"""
        manager = LockManager()
        await manager.initialize()
        
        # Test ouverture/fermeture
        await manager.open_lock()
        is_open = await manager.is_lock_open()
        # En simulation, devrait toujours répondre
        assert isinstance(is_open, bool)
        
        await manager.close_lock()
        is_open = await manager.is_lock_open()
        assert isinstance(is_open, bool)
        
        await manager.cleanup()

class TestHALIntegration:
    """Tests d'intégration HAL"""
    
    @pytest.mark.asyncio
    async def test_all_managers_initialization(self):
        """Test d'initialisation simultanée de tous les gestionnaires"""
        managers = [
            InputManager(),
            LEDManager(),
            LEDStripManager(),
            RFIDManager(),
            LockManager()
        ]
        
        # Initialisation
        for manager in managers:
            await manager.initialize()
            assert manager.initialized
        
        # Nettoyage
        for manager in managers:
            await manager.cleanup()
    
    @pytest.mark.asyncio
    async def test_hal_performance(self):
        """Test de performance de la HAL"""
        import time
        
        manager = LEDManager()
        await manager.initialize()
        
        # Test de rapidité des opérations
        start_time = time.time()
        for i in range(10):
            await manager.set_led(i % 6, True)
            await manager.set_led(i % 6, False)
        end_time = time.time()
        
        # Les opérations devraient être rapides (< 1 seconde pour 10 opérations)
        assert (end_time - start_time) < 1.0
        
        await manager.cleanup()

if __name__ == "__main__":
    # Exécution directe des tests
    pytest.main([__file__, "-v"])
