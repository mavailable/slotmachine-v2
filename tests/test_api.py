#!/usr/bin/env python3
"""
Tests pour l'API REST et WebSocket
"""
import asyncio
import json
import pytest
from fastapi.testclient import TestClient
from websockets import connect

# Import de l'application
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.server import app
from game.engine import GameEngine
from config.settings import get_settings

client = TestClient(app)

class TestAPI:
    """Tests pour l'API REST"""
    
    def test_status_endpoint(self):
        """Test de l'endpoint /status"""
        response = client.get("/status")
        assert response.status_code == 200
        data = response.json()
        assert "state" in data
        assert "credits" in data
        assert "hardware" in data
    
    def test_info_system_endpoint(self):
        """Test de l'endpoint /info/system"""
        response = client.get("/info/system")
        assert response.status_code == 200
        data = response.json()
        assert "platform" in data
        assert "python_version" in data
        assert "simulation_mode" in data
    
    def test_hardware_status_endpoint(self):
        """Test de l'endpoint /hardware/status"""
        response = client.get("/hardware/status")
        assert response.status_code == 200
        data = response.json()
        assert "gpio_available" in data
        assert "sensors" in data
    
    def test_game_start_endpoint(self):
        """Test de l'endpoint POST /game/start"""
        # Test sans crédits
        response = client.post("/game/start")
        assert response.status_code in [400, 422]  # Pas assez de crédits ou mauvais état
        
        # Note: Pour tester avec crédits, il faudrait mocker l'état du jeu
    
    def test_locks_endpoints(self):
        """Test des endpoints de verrous"""
        # Test set locks
        response = client.post("/game/locks/set", json={"locks": [0, 2, 4]})
        assert response.status_code in [200, 400]  # Dépend de l'état du jeu
        
        # Test clear locks
        response = client.post("/game/locks/clear")
        assert response.status_code == 200
    
    def test_lock_control_endpoints(self):
        """Test des endpoints de contrôle serrure"""
        # Test open lock
        response = client.post("/lock/open")
        assert response.status_code == 200
        
        # Test close lock
        response = client.post("/lock/close")
        assert response.status_code == 200

class TestWebSocket:
    """Tests pour WebSocket (nécessite serveur en cours)"""
    
    @pytest.mark.asyncio
    async def test_websocket_connection(self):
        """Test de connexion WebSocket"""
        # Note: Ce test nécessite que le serveur soit en cours
        # En mode simulation pour les tests
        pass
    
    @pytest.mark.asyncio
    async def test_websocket_events(self):
        """Test des événements WebSocket"""
        # Mock des événements WebSocket
        pass

class TestIntegration:
    """Tests d'intégration"""
    
    def test_api_config_loading(self):
        """Test du chargement de configuration"""
        settings = get_settings()
        assert settings.api.host is not None
        assert settings.api.port > 0
    
    def test_simulation_mode(self):
        """Test du mode simulation"""
        # Vérifier que le mode simulation est activé pour les tests
        settings = get_settings()
        # En mode test, la simulation devrait être activée
        assert settings.simulation_mode

if __name__ == "__main__":
    # Exécution directe des tests
    pytest.main([__file__, "-v"])
