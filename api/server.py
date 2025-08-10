"""
Serveur API FastAPI pour la machine à sous.
REST + WebSocket pour communication avec la webapp.
"""
import asyncio
import json
import logging
import time
from contextlib import asynccontextmanager
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from game import GameEngine, GameState
from .schemas import *

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instance globale du moteur de jeu
game_engine: Optional[GameEngine] = None

# Gestionnaire de connexions WebSocket
class WebSocketManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connecté. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket déconnecté. Total: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Erreur envoi message personnel: {e}")
    
    async def broadcast(self, message: dict):
        if not self.active_connections:
            return
        
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Erreur broadcast: {e}")
                disconnected.append(connection)
        
        # Nettoyer les connexions fermées
        for connection in disconnected:
            self.disconnect(connection)

ws_manager = WebSocketManager()

# Gestion du cycle de vie de l'application
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application"""
    global game_engine
    
    try:
        # Démarrage
        logger.info("Démarrage de l'API machine à sous")
        game_engine = GameEngine()
        
        # Enregistrer les callbacks pour WebSocket
        game_engine.register_event_callback('state_changed', on_state_changed)
        game_engine.register_event_callback('rfid_tag_detected', on_rfid_tag)
        game_engine.register_event_callback('button_pressed', on_button_pressed)
        game_engine.register_event_callback('spin_frame', on_spin_frame)
        game_engine.register_event_callback('spin_result', on_spin_result)
        game_engine.register_event_callback('lock_state_changed', on_lock_state_changed)
        
        await game_engine.initialize()
        
        yield
        
    finally:
        # Arrêt
        logger.info("Arrêt de l'API machine à sous")
        if game_engine:
            await game_engine.cleanup()

# Création de l'application FastAPI
settings = get_settings()

app = FastAPI(
    title="Machine à Sous API",
    description="API pour machine à sous 5 rouleaux sur Raspberry Pi",
    version="1.0.0",
    lifespan=lifespan
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.webapp.api_base_url.replace(':8000', ':3000')],  # Permettre la webapp
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sécurité par token (optionnel)
security = HTTPBearer(auto_error=False)

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Vérifie le token d'authentification"""
    if not settings.api.token:
        return True  # Pas de token configuré
    
    if not credentials or credentials.credentials != settings.api.token:
        raise HTTPException(status_code=401, detail="Token invalide")
    
    return True

# Callbacks pour les événements du moteur de jeu
async def on_state_changed(event_type: str, data: Dict[str, Any]):
    """Callback changement d'état"""
    message = {"t": "state", "state": data["state"], "data": data["data"]}
    await ws_manager.broadcast(message)

async def on_rfid_tag(event_type: str, data: Dict[str, Any]):
    """Callback tag RFID"""
    message = {"t": "rfid", **data}
    await ws_manager.broadcast(message)

async def on_button_pressed(event_type: str, data: Dict[str, Any]):
    """Callback bouton pressé"""
    message = {"t": "button", **data}
    await ws_manager.broadcast(message)

async def on_spin_frame(event_type: str, data: Dict[str, Any]):
    """Callback frame de spin"""
    message = {"t": "spin_frame", **data}
    await ws_manager.broadcast(message)

async def on_spin_result(event_type: str, data: Dict[str, Any]):
    """Callback résultat de spin"""
    message = {"t": "spin_result", **data}
    await ws_manager.broadcast(message)

async def on_lock_state_changed(event_type: str, data: Dict[str, Any]):
    """Callback état serrure"""
    message = {"t": "lock", **data}
    await ws_manager.broadcast(message)

# Routes WebSocket
@app.websocket(settings.api.ws_path)
async def websocket_endpoint(websocket: WebSocket):
    """Point d'entrée WebSocket"""
    await ws_manager.connect(websocket)
    
    try:
        # Envoyer l'état initial
        if game_engine:
            initial_state = game_engine.get_state()
            await ws_manager.send_personal_message({
                "t": "state",
                "state": initial_state["state"],
                "data": initial_state["data"]
            }, websocket)
        
        # Boucle de réception (pour les commandes WebSocket si nécessaire)
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                logger.debug(f"Message WebSocket reçu: {message}")
                # Traiter les commandes WebSocket ici si nécessaire
            except json.JSONDecodeError:
                logger.error(f"Message WebSocket invalide: {data}")
                
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

# Routes REST
@app.get("/", response_model=SuccessResponse)
async def root():
    """Route racine"""
    return SuccessResponse(message="API Machine à Sous v1.0.0")

@app.get("/status", response_model=GameStatus)
async def get_status(authenticated: bool = Depends(verify_token)):
    """Récupère l'état complet de la machine"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    state_data = game_engine.get_state()
    
    return GameStatus(
        state=GameStateEnum(state_data["state"]),
        data=PlayerData(**state_data["data"]),
        timestamp=state_data["timestamp"]
    )

@app.post("/game/start", response_model=SuccessResponse)
async def start_spin(
    request: StartSpinRequest = StartSpinRequest(),
    authenticated: bool = Depends(verify_token)
):
    """Démarre un spin"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    current_state = game_engine.state_machine.get_state()
    
    if current_state not in [GameState.WAIT_START, GameState.SELECT_LOCKS]:
        raise HTTPException(
            status_code=400, 
            detail=f"Impossible de démarrer un spin dans l'état {current_state.value}"
        )
    
    # Simuler l'appui sur le bouton START
    game_engine.input_manager.simulate_button_press(0)
    await asyncio.sleep(0.1)
    game_engine.input_manager.simulate_button_release(0)
    
    return SuccessResponse(message="Spin démarré")

@app.post("/game/locks/set", response_model=SuccessResponse)
async def set_locks(
    request: SetLocksRequest,
    authenticated: bool = Depends(verify_token)
):
    """Définit les verrous des rouleaux"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    current_state = game_engine.state_machine.get_state()
    
    if current_state != GameState.SELECT_LOCKS:
        raise HTTPException(
            status_code=400,
            detail=f"Impossible de définir les verrous dans l'état {current_state.value}"
        )
    
    data = game_engine.state_machine.get_data()
    
    # Vérifier le nombre maximum de verrous
    if sum(request.locks) > 3:
        raise HTTPException(status_code=400, detail="Maximum 3 verrous autorisés")
    
    # Appliquer les verrous
    for i, locked in enumerate(request.locks):
        data.set_lock(i, locked)
    
    return SuccessResponse(message="Verrous définis")

@app.post("/game/locks/clear", response_model=SuccessResponse)
async def clear_locks(authenticated: bool = Depends(verify_token)):
    """Supprime tous les verrous"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    data = game_engine.state_machine.get_data()
    data.clear_locks()
    
    return SuccessResponse(message="Verrous supprimés")

@app.post("/lock/open", response_model=SuccessResponse)
async def open_lock(
    duration: Optional[float] = None,
    authenticated: bool = Depends(verify_token)
):
    """Ouvre la serrure"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    await game_engine.lock_manager.open_lock(duration)
    
    return SuccessResponse(message=f"Serrure ouverte{f' pour {duration}s' if duration else ''}")

@app.post("/lock/close", response_model=SuccessResponse)
async def close_lock(authenticated: bool = Depends(verify_token)):
    """Ferme la serrure"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    await game_engine.lock_manager.close_lock()
    
    return SuccessResponse(message="Serrure fermée")

@app.get("/hardware/status", response_model=HardwareStatus)
async def get_hardware_status(authenticated: bool = Depends(verify_token)):
    """Récupère l'état du hardware"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    # Lire l'état des boutons
    button_states = []
    for i in range(game_engine.input_manager.get_button_count()):
        state = await game_engine.input_manager.read_button(i)
        button_states.append(state)
    
    return HardwareStatus(
        buttons=button_states,
        leds=game_engine.led_manager.get_all_states(),
        lock_state=game_engine.lock_manager.get_lock_state(),
        lock_sensor=game_engine.lock_manager.get_sensor_state(),
        rfid_monitoring=game_engine.rfid_manager.is_monitoring()
    )

@app.get("/info/system", response_model=SystemInfo)
async def get_system_info():
    """Récupère les informations système"""
    uptime = time.time() - (game_engine.state_machine.data.last_state_change if game_engine else time.time())
    
    return SystemInfo(
        simulation_mode=settings.is_simulation_mode(),
        uptime=uptime,
        total_spins=game_engine.state_machine.data.total_spins if game_engine else 0,
        total_wins=game_engine.state_machine.data.total_wins if game_engine else 0
    )

@app.get("/info/paytable", response_model=PaytableInfo)
async def get_paytable_info():
    """Récupère les informations de la table des gains"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    info = game_engine.paytable_manager.get_paytable_info()
    
    return PaytableInfo(**info)

@app.get("/info/reels", response_model=ReelStats)
async def get_reel_stats():
    """Récupère les statistiques des rouleaux"""
    if not game_engine:
        raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
    
    stats = game_engine.reel_manager.get_reel_statistics()
    
    # Convertir les symboles
    symbols = []
    for symbol_data in stats['symbols']:
        symbols.append(SymbolInfo(**symbol_data))
    
    return ReelStats(
        total_symbols=stats['total_symbols'],
        total_weight=stats['total_weight'],
        symbols=symbols
    )

# Routes de simulation (mode développement)
if settings.is_simulation_mode():
    @app.post("/sim/button/{button_index}", response_model=SuccessResponse)
    async def simulate_button(button_index: int):
        """Simule l'appui sur un bouton (mode simulation)"""
        if not game_engine:
            raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
        
        if not (0 <= button_index < game_engine.input_manager.get_button_count()):
            raise HTTPException(status_code=400, detail="Index de bouton invalide")
        
        game_engine.input_manager.simulate_button_press(button_index)
        await asyncio.sleep(0.1)
        game_engine.input_manager.simulate_button_release(button_index)
        
        return SuccessResponse(message=f"Bouton {button_index} simulé")
    
    @app.post("/sim/rfid", response_model=SuccessResponse)
    async def simulate_rfid(uid: str = "04A12345678901", credits: int = 1000):
        """Simule un tag RFID (mode simulation)"""
        if not game_engine:
            raise HTTPException(status_code=503, detail="Moteur de jeu non initialisé")
        
        data_str = f"CREDITS:{credits}"
        game_engine.rfid_manager.simulate_tag_present(uid, data_str)
        
        return SuccessResponse(message=f"Tag RFID simulé: {uid}")

# Gestionnaire d'erreurs
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Gestionnaire global d'erreurs"""
    logger.error(f"Erreur non gérée: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Erreur interne", "message": str(exc)}
    )

# Point d'entrée pour démarrer le serveur
def run_server():
    """Démarre le serveur API"""
    import uvicorn
    
    uvicorn.run(
        "api.server:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=settings.is_simulation_mode(),
        log_level="info"
    )

if __name__ == "__main__":
    run_server()
