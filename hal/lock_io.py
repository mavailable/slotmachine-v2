"""
Gestion de la serrure électromagnétique via MOSFET.
Support du mode simulation.
"""
import asyncio
import logging
from typing import Optional, Callable
from config import get_settings

# Import conditionnel pour simulation
try:
    import RPi.GPIO as GPIO
    HAS_GPIO = True
except ImportError:
    HAS_GPIO = False
    print("RPi.GPIO non disponible - mode simulation activé")

logger = logging.getLogger(__name__)


class LockManager:
    """Gestionnaire de serrure électromagnétique asynchrone"""
    
    def __init__(self):
        self.settings = get_settings()
        self.simulation_mode = self.settings.is_simulation_mode() or not HAS_GPIO
        
        # État de la serrure
        self.lock_state = False  # False = fermée, True = ouverte
        self.sensor_state = False  # État du capteur de serrure
        
        # Callback pour changement d'état
        self.state_callback: Optional[Callable[[bool, bool], None]] = None
        
        # Monitoring du capteur
        self.monitoring = False
        self.monitor_task: Optional[asyncio.Task] = None
        
        # Auto-fermeture
        self.auto_close_task: Optional[asyncio.Task] = None
        
        logger.info(f"LockManager initialisé - Mode simulation: {self.simulation_mode}")
    
    async def initialize(self):
        """Initialise les GPIO de la serrure"""
        if not self.simulation_mode:
            GPIO.setmode(GPIO.BCM)
            
            # Sortie pour la serrure (MOSFET)
            GPIO.setup(self.settings.gpio.lock, GPIO.OUT)
            GPIO.output(self.settings.gpio.lock, GPIO.LOW)  # Serrure fermée
            
            # Entrée pour le capteur de serrure
            GPIO.setup(self.settings.gpio.lock_sensor, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            
            logger.info(f"Serrure configurée sur GPIO {self.settings.gpio.lock}")
            logger.info(f"Capteur serrure configuré sur GPIO {self.settings.gpio.lock_sensor}")
        
        # État initial
        self.lock_state = False
        self.sensor_state = await self.read_sensor()
        
        logger.info("LockManager initialisé")
    
    async def cleanup(self):
        """Nettoie les ressources GPIO"""
        # Arrêter le monitoring
        await self.stop_monitoring()
        
        # Annuler l'auto-fermeture
        if self.auto_close_task:
            self.auto_close_task.cancel()
        
        # Fermer la serrure
        await self.close_lock()
        
        if not self.simulation_mode:
            GPIO.cleanup(self.settings.gpio.lock)
            GPIO.cleanup(self.settings.gpio.lock_sensor)
        
        logger.info("LockManager nettoyé")
    
    async def open_lock(self, duration: Optional[float] = None):
        """
        Ouvre la serrure.
        
        Args:
            duration: Durée d'ouverture en secondes (None = indéfini)
        """
        if not self.simulation_mode:
            GPIO.output(self.settings.gpio.lock, GPIO.HIGH)
        
        self.lock_state = True
        logger.info(f"Serrure ouverte{f' pour {duration}s' if duration else ''}")
        
        # Notifier le changement d'état
        if self.state_callback:
            try:
                self.state_callback(self.lock_state, self.sensor_state)
            except Exception as e:
                logger.error(f"Erreur callback serrure: {e}")
        
        # Programmer la fermeture automatique
        if duration:
            if self.auto_close_task:
                self.auto_close_task.cancel()
            self.auto_close_task = asyncio.create_task(
                self._auto_close(duration)
            )
    
    async def close_lock(self):
        """Ferme la serrure"""
        if not self.simulation_mode:
            GPIO.output(self.settings.gpio.lock, GPIO.LOW)
        
        self.lock_state = False
        logger.info("Serrure fermée")
        
        # Annuler l'auto-fermeture
        if self.auto_close_task:
            self.auto_close_task.cancel()
            self.auto_close_task = None
        
        # Notifier le changement d'état
        if self.state_callback:
            try:
                self.state_callback(self.lock_state, self.sensor_state)
            except Exception as e:
                logger.error(f"Erreur callback serrure: {e}")
    
    async def toggle_lock(self):
        """Inverse l'état de la serrure"""
        if self.lock_state:
            await self.close_lock()
        else:
            await self.open_lock()
    
    async def read_sensor(self) -> bool:
        """
        Lit l'état du capteur de serrure.
        
        Returns:
            True si la serrure est physiquement ouverte
        """
        if self.simulation_mode:
            # En simulation, le capteur suit l'état de la serrure
            return self.lock_state
        else:
            # Lecture du GPIO (logique peut être inversée selon le capteur)
            return GPIO.input(self.settings.gpio.lock_sensor) == GPIO.LOW
    
    def get_lock_state(self) -> bool:
        """Retourne l'état de la serrure (commande)"""
        return self.lock_state
    
    def get_sensor_state(self) -> bool:
        """Retourne l'état du capteur (physique)"""
        return self.sensor_state
    
    def set_state_callback(self, callback: Callable[[bool, bool], None]):
        """
        Définit le callback appelé lors du changement d'état.
        
        Args:
            callback: Fonction appelée avec (lock_state, sensor_state)
        """
        self.state_callback = callback
        logger.info("Callback serrure enregistré")
    
    async def start_monitoring(self):
        """Démarre le monitoring du capteur de serrure"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_task = asyncio.create_task(self._monitor_sensor())
        logger.info("Monitoring capteur serrure démarré")
    
    async def stop_monitoring(self):
        """Arrête le monitoring du capteur de serrure"""
        self.monitoring = False
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
            self.monitor_task = None
        logger.info("Monitoring capteur serrure arrêté")
    
    async def _monitor_sensor(self):
        """Monitore le capteur de serrure (interne)"""
        previous_state = self.sensor_state
        
        try:
            while self.monitoring:
                current_state = await self.read_sensor()
                
                # Changement d'état détecté
                if current_state != previous_state:
                    self.sensor_state = current_state
                    logger.info(f"Capteur serrure: {'ouverte' if current_state else 'fermée'}")
                    
                    # Notifier le changement
                    if self.state_callback:
                        try:
                            self.state_callback(self.lock_state, self.sensor_state)
                        except Exception as e:
                            logger.error(f"Erreur callback capteur: {e}")
                    
                    previous_state = current_state
                
                await asyncio.sleep(0.1)  # 100ms entre les lectures
                
        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.error(f"Erreur monitoring capteur: {e}")
    
    async def _auto_close(self, duration: float):
        """Fermeture automatique après délai"""
        try:
            await asyncio.sleep(duration)
            await self.close_lock()
            logger.info(f"Fermeture automatique après {duration}s")
        except asyncio.CancelledError:
            pass
    
    def is_monitoring(self) -> bool:
        """Vérifie si le monitoring est actif"""
        return self.monitoring
    
    # Méthodes pour simulation
    def simulate_sensor_state(self, state: bool):
        """Simule l'état du capteur en mode simulation"""
        if self.simulation_mode:
            old_state = self.sensor_state
            self.sensor_state = state
            
            if state != old_state and self.state_callback:
                try:
                    self.state_callback(self.lock_state, self.sensor_state)
                except Exception as e:
                    logger.error(f"Erreur callback simulation: {e}")
            
            logger.debug(f"Simulation capteur: {'ouvert' if state else 'fermé'}")
