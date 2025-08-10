"""
Gestion des entrées (boutons) de manière asynchrone.
Support du mode simulation.
"""
import asyncio
import logging
from typing import List, Callable, Optional
from config import get_settings

# Import conditionnel pour simulation
try:
    import RPi.GPIO as GPIO
    HAS_GPIO = True
except ImportError:
    HAS_GPIO = False
    print("RPi.GPIO non disponible - mode simulation activé")

logger = logging.getLogger(__name__)


class InputManager:
    """Gestionnaire des entrées (boutons) asynchrone"""
    
    def __init__(self):
        self.settings = get_settings()
        self.callbacks: dict = {}
        self.running = False
        self.simulation_mode = self.settings.is_simulation_mode() or not HAS_GPIO
        
        # État des boutons en simulation
        self.sim_button_states = [False] * len(self.settings.gpio.buttons)
        
        logger.info(f"InputManager initialisé - Mode simulation: {self.simulation_mode}")
    
    async def initialize(self):
        """Initialise les GPIO des boutons"""
        if not self.simulation_mode:
            GPIO.setmode(GPIO.BCM)
            for pin in self.settings.gpio.buttons:
                GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
                logger.info(f"Bouton configuré sur GPIO {pin}")
        
        self.running = True
        logger.info("InputManager initialisé")
    
    async def cleanup(self):
        """Nettoie les ressources GPIO"""
        self.running = False
        if not self.simulation_mode:
            for pin in self.settings.gpio.buttons:
                GPIO.cleanup(pin)
        logger.info("InputManager nettoyé")
    
    def register_callback(self, button_index: int, callback: Callable[[int, bool], None]):
        """
        Enregistre un callback pour un bouton.
        
        Args:
            button_index: Index du bouton (0-5)
            callback: Fonction appelée avec (button_index, pressed)
        """
        if 0 <= button_index < len(self.settings.gpio.buttons):
            self.callbacks[button_index] = callback
            logger.info(f"Callback enregistré pour bouton {button_index}")
    
    def unregister_callback(self, button_index: int):
        """Supprime le callback d'un bouton"""
        if button_index in self.callbacks:
            del self.callbacks[button_index]
            logger.info(f"Callback supprimé pour bouton {button_index}")
    
    async def read_button(self, button_index: int) -> bool:
        """
        Lit l'état d'un bouton.
        
        Args:
            button_index: Index du bouton (0-5)
            
        Returns:
            True si le bouton est pressé
        """
        if not (0 <= button_index < len(self.settings.gpio.buttons)):
            return False
        
        if self.simulation_mode:
            return self.sim_button_states[button_index]
        else:
            pin = self.settings.gpio.buttons[button_index]
            # Logique inversée : bouton pressé = GPIO LOW (pull-up)
            return GPIO.input(pin) == GPIO.LOW
    
    async def wait_for_button(self, button_index: int, timeout: Optional[float] = None) -> bool:
        """
        Attend qu'un bouton soit pressé.
        
        Args:
            button_index: Index du bouton
            timeout: Timeout en secondes (None = infini)
            
        Returns:
            True si le bouton a été pressé, False si timeout
        """
        start_time = asyncio.get_event_loop().time()
        
        while self.running:
            if await self.read_button(button_index):
                return True
            
            if timeout and (asyncio.get_event_loop().time() - start_time) > timeout:
                return False
            
            await asyncio.sleep(0.05)  # 50ms entre les lectures
        
        return False
    
    async def monitor_buttons(self):
        """
        Monitore tous les boutons et appelle les callbacks.
        À exécuter dans une tâche asyncio.
        """
        previous_states = [False] * len(self.settings.gpio.buttons)
        
        while self.running:
            for i in range(len(self.settings.gpio.buttons)):
                current_state = await self.read_button(i)
                
                # Détection front montant (bouton pressé)
                if current_state and not previous_states[i]:
                    logger.debug(f"Bouton {i} pressé")
                    if i in self.callbacks:
                        try:
                            self.callbacks[i](i, True)
                        except Exception as e:
                            logger.error(f"Erreur callback bouton {i}: {e}")
                
                # Détection front descendant (bouton relâché)
                elif not current_state and previous_states[i]:
                    logger.debug(f"Bouton {i} relâché")
                    if i in self.callbacks:
                        try:
                            self.callbacks[i](i, False)
                        except Exception as e:
                            logger.error(f"Erreur callback bouton {i}: {e}")
                
                previous_states[i] = current_state
            
            await asyncio.sleep(0.02)  # 20ms entre les scans
    
    # Méthodes pour simulation
    def simulate_button_press(self, button_index: int):
        """Simule l'appui sur un bouton"""
        if self.simulation_mode and 0 <= button_index < len(self.sim_button_states):
            self.sim_button_states[button_index] = True
            logger.debug(f"Simulation: bouton {button_index} pressé")
    
    def simulate_button_release(self, button_index: int):
        """Simule le relâchement d'un bouton"""
        if self.simulation_mode and 0 <= button_index < len(self.sim_button_states):
            self.sim_button_states[button_index] = False
            logger.debug(f"Simulation: bouton {button_index} relâché")
    
    def get_button_count(self) -> int:
        """Retourne le nombre de boutons configurés"""
        return len(self.settings.gpio.buttons)
