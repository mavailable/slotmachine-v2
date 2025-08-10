#!/usr/bin/env python3
"""
Point d'entrée principal de la machine à sous.
Lance l'API ou la webapp selon les paramètres.
"""
import sys
import os
import asyncio
import argparse
import logging

# Ajouter le répertoire courant au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import get_settings


def setup_logging(level=logging.INFO):
    """Configure le logging"""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('/tmp/slotmachine.log')
        ]
    )


def run_api_sync():
    """Lance le serveur API (version synchrone pour multiprocessing)"""
    from api.server import run_server
    
    settings = get_settings()
    print(f"🚀 Démarrage API sur {settings.api.host}:{settings.api.port}")
    print(f"🔗 WebSocket sur {settings.api.ws_path}")
    
    if settings.is_simulation_mode():
        print("⚠️  Mode SIMULATION activé")
    
    run_server()

async def run_api():
    """Lance le serveur API (version async)"""
    run_api_sync()


async def run_webapp():
    """Lance le serveur web pour l'interface"""
    import http.server
    import socketserver
    import os
    
    settings = get_settings()
    
    # Changer vers le répertoire web
    web_dir = os.path.join(os.path.dirname(__file__), 'ui', 'web')
    os.chdir(web_dir)
    
    # Créer le serveur HTTP
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer((settings.webapp.host, settings.webapp.port), Handler) as httpd:
        print(f"🌐 Webapp démarrée sur http://{settings.webapp.host}:{settings.webapp.port}")
        print(f"📡 API cible: {settings.webapp.api_base_url}")
        print("Ctrl+C pour arrêter")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n👋 Webapp arrêtée")


async def run_game_only():
    """Lance uniquement le moteur de jeu (sans API)"""
    from game import GameEngine
    
    settings = get_settings()
    print("🎮 Démarrage moteur de jeu seul")
    
    if settings.is_simulation_mode():
        print("⚠️  Mode SIMULATION activé")
    
    engine = GameEngine()
    
    try:
        await engine.initialize()
        print("✅ Moteur initialisé. Ctrl+C pour arrêter")
        
        # Boucle principale
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du moteur...")
    finally:
        await engine.cleanup()
        print("👋 Moteur arrêté")


def main():
    """Point d'entrée principal"""
    parser = argparse.ArgumentParser(description='Machine à sous 5 rouleaux')
    parser.add_argument('mode', 
                       choices=['api', 'webapp', 'game', 'both'],
                       help='Mode de lancement')
    parser.add_argument('--debug', action='store_true',
                       help='Activer le mode debug')
    parser.add_argument('--simulate', action='store_true',
                       help='Forcer le mode simulation')
    
    args = parser.parse_args()
    
    # Configuration du logging
    log_level = logging.DEBUG if args.debug else logging.INFO
    setup_logging(log_level)
    
    # Forcer le mode simulation si demandé
    if args.simulate:
        os.environ['SIMULATE'] = '1'
    
    # Lancement selon le mode
    if args.mode == 'api':
        asyncio.run(run_api())
    elif args.mode == 'webapp':
        asyncio.run(run_webapp())
    elif args.mode == 'game':
        asyncio.run(run_game_only())
    elif args.mode == 'both':
        # Lancer API et webapp en parallèle
        import multiprocessing
        
        def start_api():
            run_api_sync()
        
        def start_webapp():
            asyncio.run(run_webapp())
        
        print("🚀 Démarrage API + Webapp")
        
        api_process = multiprocessing.Process(target=start_api)
        webapp_process = multiprocessing.Process(target=start_webapp)
        
        try:
            api_process.start()
            webapp_process.start()
            
            # Attendre les processus
            api_process.join()
            webapp_process.join()
            
        except KeyboardInterrupt:
            print("\n🛑 Arrêt des services...")
            api_process.terminate()
            webapp_process.terminate()
            api_process.join()
            webapp_process.join()
            print("👋 Services arrêtés")


if __name__ == "__main__":
    main()
