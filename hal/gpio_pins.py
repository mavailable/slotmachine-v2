"""
Définition des broches GPIO pour la machine à sous.
Mapping identique au repo mavailable/escape-game-machine.
"""

# Boutons (6)
BUTTON_PINS = [5, 6, 22, 23, 17, 16]

# LEDs (6) 
LED_PINS = [27, 21, 4, 19, 20, 12]

# LED Strip WS2815
LEDSTRIP_PIN = 18

# Serrure (MOSFET)
LOCK_PIN = 13

# Capteur serrure
LOCK_SENSOR_PIN = 26

# RFID MFRC522 (SPI)
RFID_SCLK = 11
RFID_MOSI = 10
RFID_MISO = 9
RFID_CS = 8
RFID_RST = 25

# Mapping par nom
PIN_NAMES = {
    # Boutons
    'BUTTON_1': 5,
    'BUTTON_2': 6,
    'BUTTON_3': 22,
    'BUTTON_4': 23,
    'BUTTON_5': 17,
    'BUTTON_6': 16,
    
    # LEDs
    'LED_1': 27,
    'LED_2': 21,
    'LED_3': 4,
    'LED_4': 19,
    'LED_5': 20,
    'LED_6': 12,
    
    # Autres
    'LEDSTRIP': 18,
    'LOCK': 13,
    'LOCK_SENSOR': 26,
    
    # RFID
    'RFID_SCLK': 11,
    'RFID_MOSI': 10,
    'RFID_MISO': 9,
    'RFID_CS': 8,
    'RFID_RST': 25,
}

def get_pin(name: str) -> int:
    """Récupère un numéro de broche par son nom"""
    return PIN_NAMES.get(name, -1)
