"""
Package HAL (Hardware Abstraction Layer) pour la machine à sous.
Gestionnaires GPIO asynchrones avec support de simulation.
"""

from .inputs import InputManager
from .leds_io import LEDManager
from .ledstrip_ws281x import LEDStripManager
from .rfid_mfrc522 import RFIDManager
from .lock_io import LockManager
from .gpio_pins import *

__all__ = [
    'InputManager',
    'LEDManager', 
    'LEDStripManager',
    'RFIDManager',
    'LockManager',
    'BUTTON_PINS',
    'LED_PINS',
    'LEDSTRIP_PIN',
    'LOCK_PIN',
    'LOCK_SENSOR_PIN',
    'get_pin'
]
