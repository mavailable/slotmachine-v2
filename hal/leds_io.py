"""
Gestion des LEDs de manière asynchrone.
Support du mode simulation.
"""
import asyncio
import logging
from typing import List, Optional
from config import get_settings

# Import conditionnel pour simulation
try:
    import RPi.GPIO as GPIO
    HAS_GPIO = True
except ImportError:
    HAS_GPIO = False
    print("RPi.GPIO non disponible - mode simulation activé")

logger = logging.getLogger(__name__)


class LEDManager:
    """Gestionnaire des LEDs asynchrone"""
    
    def __init__(self):
        self.settings = get_settings()
        self.simulation_mode = self.settings.is_simulation_mode() or not HAS_GPIO
        
        # État des LEDs
        self.led_states = [False] * len(self.settings.gpio.leds)
        
        # Tâches d'animation en cours
        self.animation_tasks: dict = {}
        
        logger.info(f"LEDManager initialisé - Mode simulation: {self.simulation_mode}")
    
    async def initialize(self):
        """Initialise les GPIO des LEDs"""
        if not self.simulation_mode:
            GPIO.setmode(GPIO.BCM)
            for pin in self.settings.gpio.leds:
                GPIO.setup(pin, GPIO.OUT)
                GPIO.output(pin, GPIO.LOW)
                logger.info(f"LED configurée sur GPIO {pin}")
        
        # Éteindre toutes les LEDs
        await self.set_all(False)
        logger.info("LEDManager initialisé")
    
    async def cleanup(self):
        """Nettoie les ressources GPIO"""
        # Arrêter toutes les animations
        for task in self.animation_tasks.values():
            task.cancel()
        self.animation_tasks.clear()
        
        # Éteindre toutes les LEDs
        await self.set_all(False)
        
        if not self.simulation_mode:
            for pin in self.settings.gpio.leds:
                GPIO.cleanup(pin)
        
        logger.info("LEDManager nettoyé")
    
    async def set_led(self, led_index: int, state: bool):
        """
        Allume ou éteint une LED.
        
        Args:
            led_index: Index de la LED (0-5)
            state: True pour allumer, False pour éteindre
        """
        if not (0 <= led_index < len(self.settings.gpio.leds)):
            return
        
        self.led_states[led_index] = state
        
        if not self.simulation_mode:
            pin = self.settings.gpio.leds[led_index]
            GPIO.output(pin, GPIO.HIGH if state else GPIO.LOW)
        
        logger.debug(f"LED {led_index} {'allumée' if state else 'éteinte'}")
    
    async def get_led(self, led_index: int) -> bool:
        """
        Récupère l'état d'une LED.
        
        Args:
            led_index: Index de la LED (0-5)
            
        Returns:
            True si la LED est allumée
        """
        if 0 <= led_index < len(self.led_states):
            return self.led_states[led_index]
        return False
    
    async def set_all(self, state: bool):
        """Allume ou éteint toutes les LEDs"""
        for i in range(len(self.settings.gpio.leds)):
            await self.set_led(i, state)
        logger.debug(f"Toutes les LEDs {'allumées' if state else 'éteintes'}")
    
    async def set_pattern(self, pattern: List[bool]):
        """
        Applique un motif aux LEDs.
        
        Args:
            pattern: Liste des états des LEDs
        """
        for i, state in enumerate(pattern):
            if i < len(self.settings.gpio.leds):
                await self.set_led(i, state)
    
    async def blink_led(self, led_index: int, duration: float = 0.5, count: int = 1):
        """
        Fait clignoter une LED.
        
        Args:
            led_index: Index de la LED
            duration: Durée d'un cycle (on + off)
            count: Nombre de clignotements
        """
        for _ in range(count):
            await self.set_led(led_index, True)
            await asyncio.sleep(duration / 2)
            await self.set_led(led_index, False)
            await asyncio.sleep(duration / 2)
    
    async def animate_sequence(self, sequence: List[List[bool]], duration: float = 0.2):
        """
        Anime une séquence de motifs.
        
        Args:
            sequence: Liste de motifs à afficher
            duration: Durée d'affichage de chaque motif
        """
        for pattern in sequence:
            await self.set_pattern(pattern)
            await asyncio.sleep(duration)
    
    async def start_animation(self, animation_name: str, led_indices: List[int], 
                             duration: float = 1.0, repeat: bool = True):
        """
        Démarre une animation sur des LEDs spécifiques.
        
        Args:
            animation_name: Nom unique de l'animation
            led_indices: Liste des indices des LEDs à animer
            duration: Durée d'un cycle d'animation
            repeat: True pour répéter l'animation
        """
        # Arrêter l'animation précédente si elle existe
        await self.stop_animation(animation_name)
        
        # Créer la tâche d'animation
        task = asyncio.create_task(
            self._run_animation(animation_name, led_indices, duration, repeat)
        )
        self.animation_tasks[animation_name] = task
        
        logger.info(f"Animation '{animation_name}' démarrée")
    
    async def stop_animation(self, animation_name: str):
        """Arrête une animation"""
        if animation_name in self.animation_tasks:
            self.animation_tasks[animation_name].cancel()
            del self.animation_tasks[animation_name]
            logger.info(f"Animation '{animation_name}' arrêtée")
    
    async def _run_animation(self, animation_name: str, led_indices: List[int], 
                           duration: float, repeat: bool):
        """Exécute une animation (interne)"""
        try:
            while True:
                # Animation de type "Knight Rider"
                for i in led_indices:
                    await self.set_led(i, True)
                    await asyncio.sleep(duration / len(led_indices))
                    await self.set_led(i, False)
                
                # Animation inverse
                for i in reversed(led_indices):
                    await self.set_led(i, True)
                    await asyncio.sleep(duration / len(led_indices))
                    await self.set_led(i, False)
                
                if not repeat:
                    break
                    
        except asyncio.CancelledError:
            # Éteindre les LEDs de l'animation
            for i in led_indices:
                await self.set_led(i, False)
            raise
    
    def get_led_count(self) -> int:
        """Retourne le nombre de LEDs configurées"""
        return len(self.settings.gpio.leds)
    
    def get_all_states(self) -> List[bool]:
        """Retourne l'état de toutes les LEDs"""
        return self.led_states.copy()
