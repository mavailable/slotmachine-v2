/**
 * Application JavaScript pour l'interface web de la machine à sous
 * Gestion WebSocket + REST API
 */

class SlotMachineApp {
    constructor() {
        // Configuration - sera chargée dynamiquement
        this.config = {
            apiBaseUrl: 'http://192.168.1.30:8080',
            wsBaseUrl: 'ws://192.168.1.30:8080/ws'
        };
        
        // État de l'application
        this.ws = null;
        this.connected = false;
        this.gameState = 'INIT';
        this.playerData = {};
        this.isSpinning = false;
        this.locks = [false, false, false, false, false];
        
        // Éléments DOM
        this.elements = {};
        
        this.init();
    }
    
    async init() {
        this.log('Initialisation de l\'application...', 'info');
        
        // Charger la configuration depuis l'URL actuelle
        this.loadConfig();
        
        // Initialiser les éléments DOM
        this.initElements();
        
        // Connecter au WebSocket
        await this.connectWebSocket();
        
        // Charger l'état initial
        await this.loadInitialState();
        
        // Détecter le mode simulation
        this.checkSimulationMode();
        
        this.log('Application initialisée', 'success');
    }
    
    loadConfig() {
        // Adapter la config selon l'URL actuelle
        const currentHost = window.location.hostname;
        const currentPort = window.location.port;
        
        // Si on accède via localhost ou 127.0.0.1, adapter les URLs
        if (currentHost === 'localhost' || currentHost === '127.0.0.1') {
            this.config.apiBaseUrl = `http://localhost:8080`;
            this.config.wsBaseUrl = `ws://localhost:8080/ws`;
        } else {
            // Utiliser l'IP de configuration par défaut ou celle actuelle
            const apiHost = currentHost;
            this.config.apiBaseUrl = `http://${apiHost}:8080`;
            this.config.wsBaseUrl = `ws://${apiHost}:8080/ws`;
        }
        
        this.log(`Configuration: API=${this.config.apiBaseUrl}`, 'info');
    }
    
    initElements() {
        // Récupérer toutes les références DOM avec vérification
        this.elements = {
            connectionStatus: document.getElementById('connectionStatus'),
            gameState: document.getElementById('gameState'),
            statusMessage: document.getElementById('statusMessage'),
            credits: document.getElementById('credits'),
            playerUID: document.getElementById('playerUID'),
            spinCost: document.getElementById('spinCost'),
            totalSpins: document.getElementById('totalSpins'),
            totalWins: document.getElementById('totalWins'),
            totalWinnings: document.getElementById('totalWinnings'),
            winRate: document.getElementById('winRate'),
            startBtn: document.getElementById('startBtn'),
            lockBtn: document.getElementById('lockBtn'),
            lockControls: document.getElementById('lockControls'),
            simControls: document.getElementById('simControls'),
            logContainer: document.getElementById('logContainer'),
            reels: [
                document.getElementById('reel0'),
                document.getElementById('reel1'),
                document.getElementById('reel2'),
                document.getElementById('reel3'),
                document.getElementById('reel4')
            ],
            lockBtns: [
                document.getElementById('lock0'),
                document.getElementById('lock1'),
                document.getElementById('lock2'),
                document.getElementById('lock3'),
                document.getElementById('lock4')
            ]
        };
        
        // Vérifier que les éléments critiques existent
        const criticalElements = ['logContainer', 'gameState', 'connectionStatus'];
        for (const elementName of criticalElements) {
            if (!this.elements[elementName]) {
                console.error(`Élément DOM manquant: ${elementName}`);
                throw new Error(`Élément DOM requis manquant: ${elementName}`);
            }
        }
    }
    
    async connectWebSocket() {
        try {
            this.log('Connexion WebSocket...', 'info');
            
            this.ws = new WebSocket(this.config.wsBaseUrl);
            
            this.ws.onopen = () => {
                this.connected = true;
                this.updateConnectionStatus();
                this.log('WebSocket connecté', 'success');
            };
            
            this.ws.onmessage = (event) => {
                try {
                    const message = JSON.parse(event.data);
                    this.handleWebSocketMessage(message);
                } catch (error) {
                    this.log(`Erreur parsing WebSocket: ${error.message}`, 'error');
                }
            };
            
            this.ws.onclose = () => {
                this.connected = false;
                this.updateConnectionStatus();
                this.log('WebSocket déconnecté', 'warning');
                
                // Tentative de reconnexion après 3 secondes
                setTimeout(() => {
                    if (!this.connected) {
                        this.connectWebSocket();
                    }
                }, 3000);
            };
            
            this.ws.onerror = (error) => {
                this.log(`Erreur WebSocket: ${error}`, 'error');
            };
            
        } catch (error) {
            this.log(`Impossible de se connecter: ${error.message}`, 'error');
        }
    }
    
    updateConnectionStatus() {
        const status = this.elements.connectionStatus;
        if (this.connected) {
            status.textContent = 'Connecté';
            status.className = 'connection-status connected';
        } else {
            status.textContent = 'Déconnecté';
            status.className = 'connection-status disconnected';
        }
    }
    
    handleWebSocketMessage(message) {
        this.log(`WebSocket: ${message.t}`, 'info');
        
        switch (message.t) {
            case 'state':
                this.handleStateChange(message);
                break;
            case 'rfid':
                this.handleRFIDEvent(message);
                break;
            case 'button':
                this.handleButtonEvent(message);
                break;
            case 'spin_frame':
                this.handleSpinFrame(message);
                break;
            case 'spin_result':
                this.handleSpinResult(message);
                break;
            case 'lock':
                this.handleLockEvent(message);
                break;
            default:
                this.log(`Message WebSocket non géré: ${message.t}`, 'warning');
        }
    }
    
    handleStateChange(message) {
        this.gameState = message.state;
        this.playerData = message.data;
        
        this.updateUI();
        this.log(`État: ${this.gameState}`, 'info');
    }
    
    handleRFIDEvent(message) {
        this.log(`RFID détecté: ${message.uid} (${message.credits} crédits)`, 'success');
        this.showWinAnimation(`Tag RFID\n${message.uid}`);
    }
    
    handleButtonEvent(message) {
        this.log(`Bouton ${message.button} pressé`, 'info');
    }
    
    handleSpinFrame(message) {
        // Animer les rouleaux avec les frames
        for (let i = 0; i < 5; i++) {
            if (message.reels[i]) {
                this.elements.reels[i].textContent = message.reels[i];
            }
        }
        
        // Ajouter l'effet de rotation
        if (!this.isSpinning) {
            this.isSpinning = true;
            this.elements.reels.forEach(reel => {
                if (!reel.classList.contains('locked')) {
                    reel.classList.add('spinning');
                }
            });
        }
    }
    
    handleSpinResult(message) {
        this.log(`Résultat: ${message.reels.join(' ')} = ${message.win_amount} crédits`, 
                 message.win_amount > 0 ? 'success' : 'info');
        
        // Arrêter l'animation
        this.isSpinning = false;
        this.elements.reels.forEach(reel => {
            reel.classList.remove('spinning');
        });
        
        // Afficher le résultat final
        for (let i = 0; i < 5; i++) {
            this.elements.reels[i].textContent = message.reels[i];
        }
        
        // Animation de victoire
        if (message.win_amount > 0) {
            this.showWinAnimation(`VICTOIRE!\n${message.win_amount} crédits`);
        }
    }
    
    handleLockEvent(message) {
        this.log(`Serrure: ${message.lock_state ? 'ouverte' : 'fermée'}`, 'info');
    }
    
    updateUI() {
        // État du jeu
        this.elements.gameState.textContent = this.gameState;
        this.elements.statusMessage.textContent = this.getStatusMessage();
        
        // Données du joueur
        this.elements.credits.textContent = this.playerData.credits || 0;
        this.elements.playerUID.textContent = this.playerData.player_uid || 'Non connecté';
        this.elements.spinCost.textContent = this.playerData.spin_cost || 50;
        
        // Statistiques
        this.elements.totalSpins.textContent = this.playerData.total_spins || 0;
        this.elements.totalWins.textContent = this.playerData.total_wins || 0;
        this.elements.totalWinnings.textContent = this.playerData.total_winnings || 0;
        
        const winRate = this.playerData.total_spins > 0 
            ? Math.round((this.playerData.total_wins / this.playerData.total_spins) * 100)
            : 0;
        this.elements.winRate.textContent = `${winRate}%`;
        
        // Rouleaux actuels
        if (this.playerData.current_reels) {
            for (let i = 0; i < 5; i++) {
                if (this.playerData.current_reels[i]) {
                    this.elements.reels[i].textContent = this.playerData.current_reels[i];
                }
            }
        }
        
        // Verrous
        if (this.playerData.locks_selected) {
            this.locks = this.playerData.locks_selected;
            this.updateLockDisplay();
        }
        
        // Contrôles
        this.updateControls();
    }
    
    getStatusMessage() {
        switch (this.gameState) {
            case 'WAIT_TAG':
                return 'Présentez votre tag RFID';
            case 'WAIT_START':
                return 'Appuyez sur DÉMARRER pour jouer';
            case 'SELECT_LOCKS':
                return 'Sélectionnez vos verrous (max 3)';
            case 'ROLLING':
                return 'Rouleaux en rotation...';
            case 'EVAL':
                return 'Évaluation du résultat...';
            case 'WIN':
                return `Félicitations! Vous avez gagné ${this.playerData.last_win_amount || 0} crédits!`;
            case 'LOSE':
                return 'Dommage... Tentez votre chance!';
            case 'ERROR':
                return 'Erreur système';
            default:
                return 'Initialisation...';
        }
    }
    
    updateControls() {
        const canStart = ['WAIT_START', 'SELECT_LOCKS'].includes(this.gameState) 
                        && (this.playerData.credits || 0) >= (this.playerData.spin_cost || 50);
        
        this.elements.startBtn.disabled = !canStart;
        
        // Afficher les contrôles de verrous
        if (this.gameState === 'SELECT_LOCKS' && this.playerData.can_use_locks) {
            this.elements.lockControls.classList.add('visible');
            this.elements.lockBtn.style.display = 'inline-block';
        } else {
            this.elements.lockControls.classList.remove('visible');
            this.elements.lockBtn.style.display = 'none';
        }
    }
    
    updateLockDisplay() {
        for (let i = 0; i < 5; i++) {
            const reel = this.elements.reels[i];
            const btn = this.elements.lockBtns[i];
            
            if (this.locks[i]) {
                reel.classList.add('locked');
                btn.classList.add('active');
            } else {
                reel.classList.remove('locked');
                btn.classList.remove('active');
            }
        }
    }
    
    async loadInitialState() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/status`);
            if (response.ok) {
                const status = await response.json();
                this.gameState = status.state;
                this.playerData = status.data;
                this.updateUI();
                this.log('État initial chargé', 'success');
            }
        } catch (error) {
            this.log(`Erreur chargement état: ${error.message}`, 'error');
        }
    }
    
    async checkSimulationMode() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/info/system`);
            if (response.ok) {
                const info = await response.json();
                if (info.simulation_mode) {
                    this.elements.simControls.style.display = 'flex';
                    this.log('Mode simulation activé', 'info');
                }
            }
        } catch (error) {
            this.log(`Erreur vérification simulation: ${error.message}`, 'warning');
        }
    }
    
    // Actions utilisateur
    async startSpin() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/game/start`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ use_locks: this.gameState === 'SELECT_LOCKS' })
            });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.message || 'Erreur démarrage spin');
            }
            
            this.log('Spin démarré', 'success');
            
        } catch (error) {
            this.log(`Erreur spin: ${error.message}`, 'error');
        }
    }
    
    async setLocks() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/game/locks/set`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ locks: this.locks })
            });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.message || 'Erreur définition verrous');
            }
            
            this.log('Verrous définis', 'success');
            
        } catch (error) {
            this.log(`Erreur verrous: ${error.message}`, 'error');
        }
    }
    
    async clearLocks() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/game/locks/clear`, {
                method: 'POST'
            });
            
            if (response.ok) {
                this.locks = [false, false, false, false, false];
                this.updateLockDisplay();
                this.log('Verrous effacés', 'success');
            }
            
        } catch (error) {
            this.log(`Erreur effacement verrous: ${error.message}`, 'error');
        }
    }
    
    toggleLock(index) {
        if (this.gameState !== 'SELECT_LOCKS') return;
        
        const currentLocks = this.locks.filter(l => l).length;
        
        // Vérifier la limite de 3 verrous
        if (!this.locks[index] && currentLocks >= 3) {
            this.log('Maximum 3 verrous autorisés', 'warning');
            return;
        }
        
        this.locks[index] = !this.locks[index];
        this.updateLockDisplay();
        
        this.log(`Verrou ${index + 1}: ${this.locks[index] ? 'activé' : 'désactivé'}`, 'info');
    }
    
    // Actions de simulation
    async simulateRFID() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/sim/rfid`, {
                method: 'POST'
            });
            
            if (response.ok) {
                this.log('Tag RFID simulé', 'success');
            }
            
        } catch (error) {
            this.log(`Erreur simulation RFID: ${error.message}`, 'error');
        }
    }
    
    async openLock() {
        try {
            const response = await fetch(`${this.config.apiBaseUrl}/lock/open`, {
                method: 'POST'
            });
            
            if (response.ok) {
                this.log('Serrure ouverte', 'success');
            }
            
        } catch (error) {
            this.log(`Erreur ouverture serrure: ${error.message}`, 'error');
        }
    }
    
    // Utilitaires
    log(message, type = 'info') {
        const timestamp = new Date().toLocaleTimeString();
        
        // Log vers la console en priorité
        console.log(`[${type.toUpperCase()}] ${message}`);
        
        // Si le container de log n'existe pas, ne pas tenter d'ajouter à l'UI
        if (!this.elements || !this.elements.logContainer) {
            return;
        }
        
        const logEntry = document.createElement('div');
        logEntry.className = `log-entry log-${type}`;
        logEntry.textContent = `[${timestamp}] ${message}`;
        
        this.elements.logContainer.appendChild(logEntry);
        this.elements.logContainer.scrollTop = this.elements.logContainer.scrollHeight;
        
        // Limiter le nombre d'entrées
        while (this.elements.logContainer.children.length > 50) {
            this.elements.logContainer.removeChild(this.elements.logContainer.firstChild);
        }
    }
    
    showWinAnimation(text) {
        const animation = document.createElement('div');
        animation.className = 'win-animation';
        animation.textContent = text;
        
        document.body.appendChild(animation);
        
        setTimeout(() => {
            document.body.removeChild(animation);
        }, 2000);
    }
}

// Fonctions globales pour les événements HTML
let app;

window.onload = () => {
    app = new SlotMachineApp();
};

function startSpin() {
    if (app) app.startSpin();
}

function setLocks() {
    if (app) app.setLocks();
}

function clearLocks() {
    if (app) app.clearLocks();
}

function toggleLock(index) {
    if (app) app.toggleLock(index);
}

function simulateRFID() {
    if (app) app.simulateRFID();
}

function openLock() {
    if (app) app.openLock();
}
