"""
Moteur principal de la machine à sous.
Orchestration de la FSM, du hardware et de la logique de jeu.
"""
import asyncio
import logging
import time
from typing import Dict, Any, Optional, Callable, List
from config import get_settings

from .state import StateMachine, GameState
from .reels import ReelManager
from .paytable import PaytableManager
from hal import InputManager, LEDManager, LEDStripManager, RFIDManager, LockManager

logger = logging.getLogger(__name__)


class GameEngine:
    """Moteur principal de la machine à sous"""
    
    def __init__(self):
        self.settings = get_settings()
        
        # Composants principaux
        self.state_machine = StateMachine()
        self.reel_manager = ReelManager()
        self.paytable_manager = PaytableManager()
        
        # Gestionnaires hardware
        self.input_manager = InputManager()
        self.led_manager = LEDManager()
        self.ledstrip_manager = LEDStripManager()
        self.rfid_manager = RFIDManager()
        self.lock_manager = LockManager()
        
        # État du moteur
        self.running = False
        self.paused = False
        
        # Callbacks externes
        self.event_callbacks: Dict[str, List[Callable]] = {}
        
        # Tâches asynchrones
        self.tasks: List[asyncio.Task] = []
        
        logger.info("GameEngine initialisé")
    
    async def initialize(self):
        """Initialise tous les composants"""
        try:
            logger.info("Initialisation du moteur de jeu...")
            
            # Initialiser les gestionnaires hardware
            await self.input_manager.initialize()
            await self.led_manager.initialize()
            await self.ledstrip_manager.initialize()
            await self.rfid_manager.initialize()
            await self.lock_manager.initialize()
            
            # Configurer les callbacks hardware
            self._setup_hardware_callbacks()
            
            # Configurer les callbacks d'état
            self._setup_state_callbacks()
            
            # Démarrer les tâches de monitoring
            await self._start_monitoring_tasks()
            
            # Transition vers l'état initial
            self.state_machine.transition_to(GameState.WAIT_TAG, "Initialisation terminée")
            
            self.running = True
            logger.info("Moteur de jeu initialisé avec succès")
            
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation: {e}")
            self.state_machine.force_state(GameState.ERROR, f"Erreur init: {e}")
            raise
    
    async def cleanup(self):
        """Nettoie toutes les ressources"""
        logger.info("Nettoyage du moteur de jeu...")
        
        self.running = False
        
        # Arrêter toutes les tâches
        for task in self.tasks:
            task.cancel()
        
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)
        self.tasks.clear()
        
        # Nettoyer les gestionnaires hardware
        await self.input_manager.cleanup()
        await self.led_manager.cleanup()
        await self.ledstrip_manager.cleanup()
        await self.rfid_manager.cleanup()
        await self.lock_manager.cleanup()
        
        logger.info("Moteur de jeu nettoyé")
    
    def _setup_hardware_callbacks(self):
        """Configure les callbacks hardware"""
        # Boutons
        for i in range(self.input_manager.get_button_count()):
            self.input_manager.register_callback(i, self._on_button_event)
        
        # RFID
        self.rfid_manager.set_tag_callback(self._on_rfid_tag)
        
        # Serrure
        self.lock_manager.set_state_callback(self._on_lock_state_change)
    
    def _setup_state_callbacks(self):
        """Configure les callbacks d'état"""
        self.state_machine.register_callback(GameState.WAIT_TAG, self._on_state_wait_tag)
        self.state_machine.register_callback(GameState.WAIT_START, self._on_state_wait_start)
        self.state_machine.register_callback(GameState.SELECT_LOCKS, self._on_state_select_locks)
        self.state_machine.register_callback(GameState.ROLLING, self._on_state_rolling)
        self.state_machine.register_callback(GameState.EVAL, self._on_state_eval)
        self.state_machine.register_callback(GameState.WIN, self._on_state_win)
        self.state_machine.register_callback(GameState.LOSE, self._on_state_lose)
        self.state_machine.register_callback(GameState.ERROR, self._on_state_error)
    
    async def _start_monitoring_tasks(self):
        """Démarre les tâches de monitoring"""
        # Monitoring des boutons
        self.tasks.append(asyncio.create_task(self.input_manager.monitor_buttons()))
        
        # Monitoring RFID
        await self.rfid_manager.start_monitoring()
        
        # Monitoring serrure
        await self.lock_manager.start_monitoring()
        
        # Tâche principale du moteur
        self.tasks.append(asyncio.create_task(self._main_loop()))
    
    async def _main_loop(self):
        """Boucle principale du moteur"""
        try:
            while self.running:
                if not self.paused:
                    await self._update_hardware_state()
                await asyncio.sleep(0.1)  # 100ms
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Erreur dans la boucle principale: {e}")
    
    async def _update_hardware_state(self):
        """Met à jour l'état du hardware selon l'état du jeu"""
        current_state = self.state_machine.get_state()
        
        # Mettre à jour les couleurs du ruban LED selon l'état
        state_colors = {
            GameState.WAIT_TAG: 'idle',
            GameState.WAIT_START: 'wait_start',
            GameState.SELECT_LOCKS: 'locked',
            GameState.ROLLING: 'rolling',
            GameState.WIN: 'win',
            GameState.LOSE: 'lose',
            GameState.ERROR: 'lose'
        }
        
        if current_state in state_colors:
            await self.ledstrip_manager.set_state_color(state_colors[current_state])
    
    # Callbacks hardware
    def _on_button_event(self, button_index: int, pressed: bool):
        """Callback pour les événements de boutons"""
        if not pressed:  # On réagit au relâchement
            return
        
        current_state = self.state_machine.get_state()
        
        logger.info(f"Bouton {button_index} pressé dans l'état {current_state}")
        
        # Bouton START (bouton 0)
        if button_index == 0:
            asyncio.create_task(self._handle_start_button())
        
        # Boutons de verrous (boutons 1-5 pour les rouleaux 0-4)
        elif 1 <= button_index <= 5 and current_state == GameState.SELECT_LOCKS:
            reel_index = button_index - 1
            asyncio.create_task(self._handle_lock_button(reel_index))
        
        # Émettre l'événement
        self._emit_event('button_pressed', {'button': button_index, 'state': current_state.value})
    
    def _on_rfid_tag(self, uid: str, data: Optional[str]):
        """Callback pour les tags RFID"""
        logger.info(f"Tag RFID détecté: {uid}")
        asyncio.create_task(self._handle_rfid_tag(uid, data))
    
    def _on_lock_state_change(self, lock_state: bool, sensor_state: bool):
        """Callback pour les changements d'état de la serrure"""
        logger.info(f"Serrure: commande={lock_state}, capteur={sensor_state}")
        self._emit_event('lock_state_changed', {
            'lock_state': lock_state,
            'sensor_state': sensor_state
        })
    
    # Callbacks d'état
    async def _on_state_wait_tag(self, old_state, new_state, data):
        """État WAIT_TAG"""
        logger.info("En attente d'un tag RFID...")
        await self.led_manager.set_all(False)
        await self.led_manager.blink_led(0, 1.0, count=3)  # LED 0 clignote
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
    
    async def _on_state_wait_start(self, old_state, new_state, data):
        """État WAIT_START"""
        logger.info("En attente du bouton START...")
        await self.led_manager.set_led(0, True)  # LED START allumée
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
    
    async def _on_state_select_locks(self, old_state, new_state, data):
        """État SELECT_LOCKS"""
        logger.info("Sélection des verrous...")
        # Allumer les LEDs des rouleaux selon les verrous sélectionnés
        for i in range(5):
            if i < self.led_manager.get_led_count():
                await self.led_manager.set_led(i + 1, data.locks_selected[i])
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
    
    async def _on_state_rolling(self, old_state, new_state, data):
        """État ROLLING"""
        logger.info("Rouleaux en rotation...")
        await self.ledstrip_manager.start_animation('chase', color=(255, 255, 0), speed=0.1)
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
    
    async def _on_state_eval(self, old_state, new_state, data):
        """État EVAL"""
        logger.info("Évaluation du résultat...")
        await self.ledstrip_manager.stop_animation()
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
    
    async def _on_state_win(self, old_state, new_state, data):
        """État WIN"""
        logger.info(f"VICTOIRE! Gain: {data.last_win_amount} crédits")
        await self.led_manager.set_all(True)
        await self.ledstrip_manager.start_animation('rainbow', speed=0.05)
        await self.lock_manager.open_lock(duration=5.0)  # Ouvrir 5 secondes
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
        
        # Retourner à WAIT_START après 3 secondes
        await asyncio.sleep(3.0)
        if self.state_machine.get_state() == GameState.WIN:
            self.state_machine.transition_to(GameState.WAIT_START, "Fin de victoire")
    
    async def _on_state_lose(self, old_state, new_state, data):
        """État LOSE"""
        logger.info("Défaite...")
        await self.led_manager.set_all(False)
        await self.ledstrip_manager.set_state_color('lose')
        
        # Activer la possibilité d'utiliser les verrous
        data.can_use_locks = True
        
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
        
        # Retourner à WAIT_START après 2 secondes
        await asyncio.sleep(2.0)
        if self.state_machine.get_state() == GameState.LOSE:
            self.state_machine.transition_to(GameState.WAIT_START, "Fin de défaite")
    
    async def _on_state_error(self, old_state, new_state, data):
        """État ERROR"""
        logger.error(f"Erreur: {data.error_message}")
        await self.led_manager.blink_led(0, 0.2, count=10)  # Clignotement rapide
        await self.ledstrip_manager.set_state_color('lose')
        self._emit_event('state_changed', {'state': new_state.value, 'data': data.to_dict()})
    
    # Handlers d'événements
    async def _handle_start_button(self):
        """Gère l'appui sur le bouton START"""
        current_state = self.state_machine.get_state()
        data = self.state_machine.get_data()
        
        if current_state == GameState.WAIT_START:
            # Vérifier les crédits
            if not data.can_afford_spin():
                logger.warning("Crédits insuffisants")
                await self.led_manager.blink_led(0, 0.2, count=5)
                return
            
            # Déduire les crédits
            data.deduct_credits(data.spin_cost)
            
            # Aller à SELECT_LOCKS si possible, sinon ROLLING
            if data.can_use_locks:
                self.state_machine.transition_to(GameState.SELECT_LOCKS, "Verrous disponibles")
                # Timeout pour SELECT_LOCKS
                await asyncio.sleep(5.0)
                if self.state_machine.get_state() == GameState.SELECT_LOCKS:
                    await self._start_spin()
            else:
                await self._start_spin()
        
        elif current_state == GameState.SELECT_LOCKS:
            # Démarrer le spin avec les verrous sélectionnés
            await self._start_spin()
    
    async def _handle_lock_button(self, reel_index: int):
        """Gère l'appui sur un bouton de verrou"""
        data = self.state_machine.get_data()
        
        # Inverser l'état du verrou
        current_lock = data.locks_selected[reel_index]
        if data.set_lock(reel_index, not current_lock):
            logger.info(f"Verrou rouleau {reel_index}: {not current_lock}")
            await self.led_manager.set_led(reel_index + 1, not current_lock)
        else:
            logger.warning(f"Impossible de modifier le verrou {reel_index}")
            await self.led_manager.blink_led(reel_index + 1, 0.2, count=3)
    
    async def _handle_rfid_tag(self, uid: str, data_str: Optional[str]):
        """Gère la détection d'un tag RFID"""
        current_state = self.state_machine.get_state()
        
        if current_state != GameState.WAIT_TAG:
            logger.info("Tag RFID ignoré (état non approprié)")
            return
        
        # Parser les données du tag
        credits = self._parse_rfid_data(data_str)
        
        # Mettre à jour les données du joueur
        data = self.state_machine.get_data()
        data.player_uid = uid
        data.credits = credits
        data.can_use_locks = False
        data.clear_locks()
        
        logger.info(f"Joueur connecté: {uid}, crédits: {credits}")
        
        # Émettre l'événement RFID
        self._emit_event('rfid_tag_detected', {
            'uid': uid,
            'credits': credits,
            'data': data_str
        })
        
        # Transition vers WAIT_START
        self.state_machine.transition_to(GameState.WAIT_START, "Tag RFID détecté")
    
    async def _start_spin(self):
        """Démarre un spin"""
        self.state_machine.transition_to(GameState.ROLLING, "Début du spin")
        
        data = self.state_machine.get_data()
        
        # Générer le résultat
        result = self.reel_manager.generate_spin(
            data.locks_selected,
            data.current_reels
        )
        
        # Simuler l'animation
        animation_frames = self.reel_manager.simulate_spin_animation(
            result, 
            self.settings.game.spin_duration
        )
        
        # Émettre les frames d'animation
        for i, frame in enumerate(animation_frames):
            self._emit_event('spin_frame', {
                'frame': i,
                'total_frames': len(animation_frames),
                'reels': frame
            })
            await asyncio.sleep(self.settings.game.spin_duration / len(animation_frames))
        
        # Sauvegarder le résultat
        data.current_reels = result
        data.total_spins += 1
        
        # Transition vers évaluation
        self.state_machine.transition_to(GameState.EVAL, "Fin du spin")
        
        # Évaluer le résultat
        await self._evaluate_result(result)
    
    async def _evaluate_result(self, reels: List[str]):
        """Évalue le résultat d'un spin"""
        data = self.state_machine.get_data()
        
        # Calculer les gains
        win_amount, winning_combinations = self.paytable_manager.calculate_win(reels)
        
        # Sauvegarder le résultat
        data.last_win_amount = win_amount
        data.last_result = {
            'reels': reels,
            'win_amount': win_amount,
            'combinations': winning_combinations,
            'timestamp': time.time()
        }
        
        if win_amount > 0:
            # Victoire
            data.add_credits(win_amount)
            data.total_wins += 1
            data.total_winnings += win_amount
            data.can_use_locks = False  # Réinitialiser les verrous
            data.clear_locks()
            
            self.state_machine.transition_to(GameState.WIN, f"Gain: {win_amount}")
        else:
            # Défaite
            self.state_machine.transition_to(GameState.LOSE, "Aucun gain")
        
        # Émettre le résultat
        self._emit_event('spin_result', data.last_result)
    
    def _parse_rfid_data(self, data_str: Optional[str]) -> int:
        """Parse les données RFID pour extraire les crédits"""
        if not data_str:
            return self.settings.game.initial_credits
        
        try:
            # Format attendu: "CREDITS:1000"
            if data_str.startswith("CREDITS:"):
                credits_str = data_str.split(":", 1)[1]
                return int(credits_str)
        except (ValueError, IndexError):
            logger.warning(f"Format RFID invalide: {data_str}")
        
        return self.settings.game.initial_credits
    
    # API publique
    def register_event_callback(self, event_type: str, callback: Callable):
        """Enregistre un callback pour un type d'événement"""
        if event_type not in self.event_callbacks:
            self.event_callbacks[event_type] = []
        self.event_callbacks[event_type].append(callback)
    
    def _emit_event(self, event_type: str, data: Dict[str, Any]):
        """Émet un événement vers les callbacks enregistrés"""
        import inspect
        
        if event_type in self.event_callbacks:
            for callback in self.event_callbacks[event_type]:
                try:
                    if inspect.iscoroutinefunction(callback):
                        # Callback asynchrone - créer une tâche
                        asyncio.create_task(callback(event_type, data))
                    else:
                        # Callback synchrone - appel direct
                        callback(event_type, data)
                except Exception as e:
                    logger.error(f"Erreur callback {event_type}: {e}")
    
    def get_state(self) -> Dict[str, Any]:
        """Retourne l'état complet de la machine"""
        return self.state_machine.to_dict()
    
    def pause(self):
        """Met en pause le moteur"""
        self.paused = True
        logger.info("Moteur en pause")
    
    def resume(self):
        """Reprend le moteur"""
        self.paused = False
        logger.info("Moteur repris")
    
    def is_running(self) -> bool:
        """Vérifie si le moteur est en marche"""
        return self.running and not self.paused
