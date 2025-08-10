#!/usr/bin/env python3
"""
Script de monitoring pour la machine à sous
Vérifie l'état du système et de l'API
"""
import asyncio
import aiohttp
import json
import time
import argparse
from datetime import datetime
from pathlib import Path

class SlotMachineMonitor:
    def __init__(self, api_url="http://localhost:8000"):
        self.api_url = api_url.rstrip('/')
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def check_api_health(self):
        """Vérifie la santé de l'API"""
        try:
            async with self.session.get(f"{self.api_url}/status", timeout=5) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        "status": "OK",
                        "response_time": response.headers.get('X-Process-Time', 'N/A'),
                        "data": data
                    }
                else:
                    return {
                        "status": "ERROR",
                        "code": response.status,
                        "message": await response.text()
                    }
        except Exception as e:
            return {
                "status": "ERROR",
                "message": str(e)
            }
    
    async def check_hardware_status(self):
        """Vérifie l'état du hardware"""
        try:
            async with self.session.get(f"{self.api_url}/hardware/status", timeout=5) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"error": f"HTTP {response.status}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def check_system_info(self):
        """Récupère les informations système"""
        try:
            async with self.session.get(f"{self.api_url}/info/system", timeout=5) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"error": f"HTTP {response.status}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def run_full_check(self):
        """Exécute une vérification complète"""
        timestamp = datetime.now().isoformat()
        
        print(f"\n🎰 Machine à Sous - Monitoring ({timestamp})")
        print("=" * 60)
        
        # Vérification API
        print("\n📡 État de l'API:")
        api_health = await self.check_api_health()
        if api_health["status"] == "OK":
            print(f"  ✅ API accessible")
            if "response_time" in api_health:
                print(f"  ⏱️  Temps de réponse: {api_health['response_time']}")
            
            # État du jeu
            game_data = api_health.get("data", {})
            if game_data:
                print(f"  🎮 État du jeu: {game_data.get('state', 'N/A')}")
                print(f"  💰 Crédits: {game_data.get('credits', 'N/A')}")
                print(f"  🎲 Derniers rouleaux: {game_data.get('reels', 'N/A')}")
        else:
            print(f"  ❌ API inaccessible: {api_health.get('message', 'Erreur inconnue')}")
            return False
        
        # Vérification hardware
        print("\n🔧 État du hardware:")
        hw_status = await self.check_hardware_status()
        if "error" not in hw_status:
            print(f"  🔌 GPIO disponible: {'✅' if hw_status.get('gpio_available') else '❌'}")
            print(f"  🎮 Mode simulation: {'✅' if hw_status.get('simulation_mode') else '❌'}")
            
            sensors = hw_status.get('sensors', {})
            for sensor, status in sensors.items():
                icon = "✅" if status else "❌"
                print(f"  📡 {sensor}: {icon}")
        else:
            print(f"  ❌ Erreur hardware: {hw_status['error']}")
        
        # Informations système
        print("\n💻 Informations système:")
        sys_info = await self.check_system_info()
        if "error" not in sys_info:
            print(f"  🐍 Python: {sys_info.get('python_version', 'N/A')}")
            print(f"  🖥️  Plateforme: {sys_info.get('platform', 'N/A')}")
            print(f"  📊 Uptime: {sys_info.get('uptime', 'N/A')}")
            print(f"  💾 Utilisation mémoire: {sys_info.get('memory_usage', 'N/A')}")
        else:
            print(f"  ❌ Erreur système: {sys_info['error']}")
        
        print("\n" + "=" * 60)
        return True
    
    async def monitor_continuous(self, interval=30):
        """Monitoring continu"""
        print(f"🔄 Monitoring continu démarré (intervalle: {interval}s)")
        print("Appuyez sur Ctrl+C pour arrêter")
        
        try:
            while True:
                success = await self.run_full_check()
                if not success:
                    print("⚠️  Vérification échouée, nouvelle tentative dans 10s...")
                    await asyncio.sleep(10)
                else:
                    await asyncio.sleep(interval)
        except KeyboardInterrupt:
            print("\n👋 Monitoring arrêté par l'utilisateur")

async def main():
    parser = argparse.ArgumentParser(description="Monitoring de la machine à sous")
    parser.add_argument("--api-url", default="http://localhost:8000", 
                       help="URL de l'API (défaut: http://localhost:8000)")
    parser.add_argument("--continuous", "-c", action="store_true",
                       help="Monitoring continu")
    parser.add_argument("--interval", "-i", type=int, default=30,
                       help="Intervalle en secondes pour le monitoring continu (défaut: 30)")
    parser.add_argument("--output", "-o", type=str,
                       help="Fichier de sortie pour les logs JSON")
    
    args = parser.parse_args()
    
    async with SlotMachineMonitor(args.api_url) as monitor:
        if args.continuous:
            await monitor.monitor_continuous(args.interval)
        else:
            await monitor.run_full_check()

if __name__ == "__main__":
    asyncio.run(main())
