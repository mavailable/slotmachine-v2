"""
Gestion du lecteur RFID MFRC522.
Support du mode simulation.
"""
import asyncio
import logging
from typing import Optional, Callable
from config import get_settings

# Import conditionnel pour simulation
try:
    from mfrc522 import SimpleMFRC522
    import RPi.GPIO as GPIO
    HAS_RFID = True
except ImportError:
    HAS_RFID = False
    print("mfrc522 non disponible - mode simulation activé")

logger = logging.getLogger(__name__)


class RFIDManager:
    """Gestionnaire RFID MFRC522 asynchrone"""
    
    def __init__(self):
        self.settings = get_settings()
        self.simulation_mode = self.settings.is_simulation_mode() or not HAS_RFID
        
        # Lecteur RFID
        self.reader: Optional[SimpleMFRC522] = None
        
        # Callbacks
        self.tag_callback: Optional[Callable[[str, Optional[str]], None]] = None
        
        # État pour simulation
        self.sim_tag_present = False
        self.sim_tag_uid = self.settings.simulation.mock_rfid_uid
        self.sim_tag_data = "CREDITS:1000"
        
        # Monitoring
        self.monitoring = False
        self.monitor_task: Optional[asyncio.Task] = None
        
        logger.info(f"RFIDManager initialisé - Mode simulation: {self.simulation_mode}")
    
    async def initialize(self):
        """Initialise le lecteur RFID"""
        if not self.simulation_mode:
            try:
                GPIO.setmode(GPIO.BCM)
                self.reader = SimpleMFRC522()
                logger.info("Lecteur RFID MFRC522 initialisé")
            except Exception as e:
                logger.error(f"Erreur initialisation RFID: {e}")
                self.simulation_mode = True
        
        logger.info("RFIDManager initialisé")
    
    async def cleanup(self):
        """Nettoie les ressources"""
        await self.stop_monitoring()
        
        if not self.simulation_mode and self.reader:
            try:
                GPIO.cleanup()
            except:
                pass
        
        logger.info("RFIDManager nettoyé")
    
    def set_tag_callback(self, callback: Callable[[str, Optional[str]], None]):
        """
        Définit le callback appelé lors de la détection d'un tag.
        
        Args:
            callback: Fonction appelée avec (uid, data)
        """
        self.tag_callback = callback
        logger.info("Callback RFID enregistré")
    
    async def read_tag(self, timeout: float = 1.0) -> tuple[Optional[str], Optional[str]]:
        """
        Lit un tag RFID (lecture unique).
        
        Args:
            timeout: Timeout en secondes
            
        Returns:
            Tuple (uid, data) ou (None, None) si pas de tag
        """
        if self.simulation_mode:
            if self.sim_tag_present:
                logger.debug(f"Simulation: tag lu {self.sim_tag_uid}")
                return self.sim_tag_uid, self.sim_tag_data
            return None, None
        
        if not self.reader:
            return None, None
        
        try:
            # Lecture non-bloquante avec timeout
            start_time = asyncio.get_event_loop().time()
            
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                try:
                    # Tentative de lecture rapide
                    uid, data = self.reader.read_no_block()
                    if uid:
                        uid_str = f"{uid:012X}"
                        logger.debug(f"Tag RFID lu: {uid_str}")
                        return uid_str, data.strip() if data else None
                except Exception:
                    # Pas de tag présent
                    pass
                
                await asyncio.sleep(0.1)  # 100ms entre les tentatives
            
            return None, None
            
        except Exception as e:
            logger.error(f"Erreur lecture RFID: {e}")
            return None, None
    
    async def write_tag(self, data: str, timeout: float = 5.0) -> bool:
        """
        Écrit des données sur un tag RFID.
        
        Args:
            data: Données à écrire
            timeout: Timeout en secondes
            
        Returns:
            True si l'écriture a réussi
        """
        if self.simulation_mode:
            if self.sim_tag_present:
                self.sim_tag_data = data
                logger.debug(f"Simulation: tag écrit avec '{data}'")
                return True
            return False
        
        if not self.reader:
            return False
        
        try:
            # Attendre qu'un tag soit présent et écrire
            start_time = asyncio.get_event_loop().time()
            
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                try:
                    self.reader.write_no_block(data)
                    logger.info(f"Données écrites sur tag: {data}")
                    return True
                except Exception:
                    # Pas de tag présent ou erreur d'écriture
                    pass
                
                await asyncio.sleep(0.2)  # 200ms entre les tentatives
            
            logger.warning("Timeout écriture RFID")
            return False
            
        except Exception as e:
            logger.error(f"Erreur écriture RFID: {e}")
            return False
    
    async def start_monitoring(self):
        """Démarre le monitoring des tags RFID"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_task = asyncio.create_task(self._monitor_tags())
        logger.info("Monitoring RFID démarré")
    
    async def stop_monitoring(self):
        """Arrête le monitoring des tags RFID"""
        self.monitoring = False
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
            self.monitor_task = None
        logger.info("Monitoring RFID arrêté")
    
    async def _monitor_tags(self):
        """Monitore les tags RFID (interne)"""
        last_uid = None
        
        try:
            while self.monitoring:
                uid, data = await self.read_tag(timeout=0.5)
                
                # Nouveau tag détecté
                if uid and uid != last_uid:
                    logger.info(f"Nouveau tag détecté: {uid}")
                    if self.tag_callback:
                        try:
                            self.tag_callback(uid, data)
                        except Exception as e:
                            logger.error(f"Erreur callback RFID: {e}")
                
                # Tag retiré
                elif not uid and last_uid:
                    logger.info(f"Tag retiré: {last_uid}")
                
                last_uid = uid
                await asyncio.sleep(0.5)  # 500ms entre les lectures
                
        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.error(f"Erreur monitoring RFID: {e}")
    
    # Méthodes pour simulation
    def simulate_tag_present(self, uid: str = None, data: str = None):
        """Simule la présence d'un tag"""
        if self.simulation_mode:
            self.sim_tag_present = True
            if uid:
                self.sim_tag_uid = uid
            if data:
                self.sim_tag_data = data
            logger.debug(f"Simulation: tag présent {self.sim_tag_uid}")
    
    def simulate_tag_absent(self):
        """Simule l'absence de tag"""
        if self.simulation_mode:
            self.sim_tag_present = False
            logger.debug("Simulation: tag absent")
    
    def is_monitoring(self) -> bool:
        """Vérifie si le monitoring est actif"""
        return self.monitoring
