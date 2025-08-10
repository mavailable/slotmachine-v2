#!/usr/bin/env python3
"""
Mode simulation pour développement sans hardware.
Permet de tester l'interface et la logique de jeu.
"""
import os
import sys
import asyncio
import logging

# Forcer le mode simulation
os.environ['SIMULATE'] = '1'

# Ajouter le répertoire courant au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import get_settings, reload_settings
from game import GameEngine
from api.server import run_server


def setup_simulation_logging():
    """Configure le logging pour la simulation"""
    logging.basicConfig(
        level=logging.DEBUG,
        format='[SIM] %(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


async def run_simulation():
    """Lance la simulation complète"""
    print("🎲 Mode SIMULATION activé")
    print("=" * 50)
    
    # Recharger la config en mode simulation
    reload_settings()
    settings = get_settings()
    
    print(f"API: {settings.get_api_url()}")
    print(f"WebSocket: {settings.get_ws_url()}")
    print(f"Webapp: http://{settings.webapp.host}:{settings.webapp.port}")
    print()
    
    # Lancer l'API en simulation
    print("🚀 Démarrage API simulation...")
    run_server()


async def test_game_engine():
    """Test du moteur de jeu en simulation"""
    print("🧪 Test du moteur de jeu")
    print("=" * 30)
    
    engine = GameEngine()
    
    try:
        await engine.initialize()
        print("✅ Moteur initialisé")
        
        # Simuler une séquence de jeu
        print("\n📡 Simulation tag RFID...")
        engine.rfid_manager.simulate_tag_present("04A12345678901", "CREDITS:1000")
        await asyncio.sleep(2)
        
        print("🎯 Simulation bouton START...")
        engine.input_manager.simulate_button_press(0)
        await asyncio.sleep(0.1)
        engine.input_manager.simulate_button_release(0)
        await asyncio.sleep(5)
        
        print("🎯 Autre spin...")
        engine.input_manager.simulate_button_press(0)
        await asyncio.sleep(0.1)
        engine.input_manager.simulate_button_release(0)
        await asyncio.sleep(5)
        
        state = engine.get_state()
        print(f"\n📊 État final: {state['state']}")
        print(f"💰 Crédits: {state['data']['credits']}")
        print(f"🎰 Spins: {state['data']['total_spins']}")
        print(f"🏆 Victoires: {state['data']['total_wins']}")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
    finally:
        await engine.cleanup()
        print("🛑 Moteur arrêté")


def main():
    """Point d'entrée simulation"""
    setup_simulation_logging()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        # Test unitaire du moteur
        asyncio.run(test_game_engine())
    else:
        # Simulation complète avec API
        asyncio.run(run_simulation())


if __name__ == "__main__":
    main()
