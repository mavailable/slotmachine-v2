"""
Configuration centralisée pour la machine à sous.
Lecture du fichier YAML + surcharge par variables d'environnement.
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, List
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class APISettings(BaseSettings):
    """Configuration API"""
    host: str = "0.0.0.0"
    port: int = 8000
    ws_path: str = "/ws"
    token: str = ""
    
    model_config = ConfigDict(env_prefix="API_")


class WebappSettings(BaseSettings):
    """Configuration Webapp"""
    host: str = "0.0.0.0"
    port: int = 3000
    api_base_url: str = "http://localhost:8000"
    ws_base_url: str = "ws://localhost:8000/ws"
    
    model_config = ConfigDict(env_prefix="WEBAPP_")


class GPIOSettings(BaseSettings):
    """Configuration GPIO"""
    buttons: List[int] = [5, 6, 22, 23, 17, 16]
    leds: List[int] = [27, 21, 4, 19, 20, 12]
    ledstrip: int = 18
    lock: int = 13
    lock_sensor: int = 26
    
    model_config = ConfigDict(env_prefix="GPIO_")


class RFIDSettings(BaseSettings):
    """Configuration RFID"""
    sclk: int = 11
    mosi: int = 10
    miso: int = 9
    cs: int = 8
    rst: int = 25
    
    model_config = ConfigDict(env_prefix="RFID_")


class GameSettings(BaseSettings):
    """Configuration du jeu"""
    initial_credits: int = 1000
    spin_cost: int = 50
    spin_duration: float = 3.0
    max_locks: int = 3
    symbols: List[Dict[str, Any]] = []
    paytable: Dict[str, int] = {}
    
    model_config = ConfigDict(env_prefix="GAME_")


class LEDStripSettings(BaseSettings):
    """Configuration LED Strip"""
    num_leds: int = 60
    brightness: int = 128
    colors: Dict[str, List[int]] = {}
    
    model_config = ConfigDict(env_prefix="LEDSTRIP_")


class SimulationSettings(BaseSettings):
    """Configuration simulation"""
    enabled: bool = False
    mock_rfid_uid: str = "04A12345678901"
    auto_buttons: bool = False
    
    model_config = ConfigDict(env_prefix="SIMULATION_")


class Settings:
    """Configuration globale"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path or self._get_default_config_path()
        self._load_config()
    
    def _get_default_config_path(self) -> str:
        """Chemin par défaut du fichier de config"""
        current_dir = Path(__file__).parent
        return str(current_dir / "config.yml")
    
    def _load_config(self):
        """Charge la configuration depuis YAML + env vars"""
        # Charger le fichier YAML
        config_data = {}
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f) or {}
        
        # Initialiser les sous-configurations
        self.api = APISettings(**config_data.get('api', {}))
        self.webapp = WebappSettings(**config_data.get('webapp', {}))
        
        # GPIO et hardware
        gpio_data = config_data.get('gpio', {})
        # Séparer les données RFID des données GPIO
        rfid_data = gpio_data.pop('rfid', {})
        self.gpio = GPIOSettings(**gpio_data)
        self.rfid = RFIDSettings(**rfid_data)
        
        # Jeu
        self.game = GameSettings(**config_data.get('game', {}))
        self.ledstrip = LEDStripSettings(**config_data.get('ledstrip', {}))
        
        # Simulation
        self.simulation = SimulationSettings(**config_data.get('simulation', {}))
        
        # Données brutes pour accès direct
        self.symbols = config_data.get('game', {}).get('symbols', [])
        self.paytable = config_data.get('game', {}).get('paytable', {})
        self.colors = config_data.get('ledstrip', {}).get('colors', {})
    
    def is_simulation_mode(self) -> bool:
        """Vérifie si on est en mode simulation"""
        return self.simulation.enabled or os.getenv('SIMULATE', '0') == '1'
    
    def get_api_url(self) -> str:
        """URL complète de l'API"""
        return f"http://{self.api.host}:{self.api.port}"
    
    def get_ws_url(self) -> str:
        """URL complète WebSocket"""
        return f"ws://{self.api.host}:{self.api.port}{self.api.ws_path}"


# Instance globale
settings = Settings()


def get_settings() -> Settings:
    """Récupère l'instance de configuration"""
    return settings


def reload_settings(config_path: str = None):
    """Recharge la configuration"""
    global settings
    settings = Settings(config_path)
    return settings
