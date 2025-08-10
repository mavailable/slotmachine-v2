# Machine à Sous 5 Rouleaux - Raspberry Pi 4

Un système complet de machine à sous à 5 rouleaux pour Raspberry Pi 4, combinant hardware GPIO et interface web moderne.

## 🎯 Fonctionnalités

- **Machine à sous 5 rouleaux** avec symboles configurables
- **Système de verrous** (max 3 rouleaux après défaite)
- **Interface web responsive** (HTML/CSS/JavaScript)
- **API REST + WebSocket** temps réel
- **Support RFID** pour gestion des crédits
- **LEDs et ruban LED** avec animations
- **Serrure électromagnétique** déclenchée en cas de victoire
- **Mode simulation** pour développement sans hardware
- **Monitoring système** avec outils de diagnostic
- **Tests unitaires** complets avec couverture de code
- **Déploiement Docker** optionnel

## 🔧 Matériel Requis

### Raspberry Pi 4
- **OS:** Raspberry Pi OS (Bookworm recommandé)
- **Python:** 3.11+
- **SPI activé** via `raspi-config`

### Composants Électroniques
- **6 boutons** (GPIO 5, 6, 22, 23, 17, 16)
- **6 LEDs** (GPIO 27, 21, 4, 19, 20, 12) 
- **Ruban LED WS2815** (GPIO 18)
- **RFID MFRC522** (SPI: SCLK 11, MOSI 10, MISO 9, CS 8, RST 25)
- **Serrure électromagnétique** + MOSFET (GPIO 13)
- **Capteur de serrure** (GPIO 26)
- **Alimentation 12V** pour WS2815 + masse commune

### Dépendances Python
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
websockets==12.0
pydantic==2.5.0
PyYAML==6.0.1
RPi.GPIO==0.7.1
rpi_ws281x==5.0.0
mfrc522==0.0.7
spidev==3.6
```

## 🚀 Installation Rapide

### 1. Installation Automatique
```bash
curl -sSL https://raw.githubusercontent.com/user/slotmachine/main/scripts/install.sh | bash
```

### 2. Installation Manuelle
```bash
# Cloner le repository
git clone https://github.com/user/slotmachine.git
cd slotmachine

# Installation complète
make install

# Test en mode simulation
make simulate

# Validation complète de l'installation
make validate
```

### 3. Configuration
```bash
# Adapter la configuration selon votre environnement
nano config/config.yml

# Ou utiliser les variables d'environnement
cp .env.example .env
nano .env
```

## 🎮 Utilisation

### Modes de Lancement

```bash
# API seulement
make api

# Interface web seulement  
make webapp

# Moteur de jeu seulement
make game

# API + Interface (recommandé)
make both

# Mode simulation (développement)
make simulate

# Monitoring du système
make monitor

# Monitoring continu
make monitor-continuous

# Validation installation
make validate
```

### Service Système
```bash
# Installer en tant que service
make service-install

# Gérer le service
sudo systemctl start slotmachine
sudo systemctl stop slotmachine
sudo systemctl status slotmachine

# Voir les logs
make logs
```

## 🌐 Configuration IP/Ports

### API Backend
- **Host:** `0.0.0.0` (configurable)
- **Port:** `8000` (configurable)
- **WebSocket:** `/ws`

### Interface Web
- **Host:** `0.0.0.0` (configurable)  
- **Port:** `3000` (configurable)
- **API Target:** Configurable dans `config.yml`

### Configuration Multi-IP
```yaml
# config/config.yml
api:
  host: "0.0.0.0"
  port: 8000

webapp:
  host: "0.0.0.0" 
  port: 3000
  api_base_url: "http://192.168.1.50:8000"  # IP de l'API
  ws_base_url: "ws://192.168.1.50:8000/ws"
```

### Variables d'Environnement
```bash
# Surcharge la configuration YAML
export API_HOST="192.168.1.100"
export API_PORT="8001"
export WEBAPP_API_BASE_URL="http://192.168.1.100:8001"
export WEBAPP_WS_BASE_URL="ws://192.168.1.100:8001/ws"
```

## 🎰 Logique de Jeu

### États (FSM)
1. **WAIT_TAG** → Attente tag RFID
2. **WAIT_START** → Attente bouton START
3. **SELECT_LOCKS** → Sélection verrous (optionnel)
4. **ROLLING** → Animation rouleaux
5. **EVAL** → Évaluation résultat
6. **WIN/LOSE** → Affichage résultat

### Crédits et Gains
- **Chargement:** Via tag RFID (format `CREDITS:1000`)
- **Coût/spin:** 50 crédits (configurable)
- **Table des gains:** Configurable dans `config.yml`
- **Verrous:** Max 3 rouleaux, activables après défaite

### Animations LED
- **États différents:** Couleurs selon l'état du jeu
- **Victoire:** Animation arc-en-ciel + ouverture serrure
- **Défaite:** Couleur rouge
- **Rotation:** Animation de poursuite

## 🔌 API REST

### Endpoints Principaux
```http
GET  /status                 # État complet
POST /game/start            # Démarrer spin
POST /game/locks/set        # Définir verrous
POST /game/locks/clear      # Effacer verrous
POST /lock/open             # Ouvrir serrure
POST /lock/close            # Fermer serrure
GET  /hardware/status       # État hardware
GET  /info/system          # Infos système
```

### WebSocket Événements
```javascript
// Connexion WebSocket
const ws = new WebSocket('ws://192.168.1.50:8000/ws');

// Messages reçus
{
  "t": "state",           // Changement d'état
  "t": "rfid",           // Tag RFID détecté  
  "t": "button",         // Bouton pressé
  "t": "spin_frame",     // Frame animation
  "t": "spin_result",    // Résultat final
  "t": "lock"            // État serrure
}
```

## 🧪 Mode Simulation

Permet le développement et test sans hardware physique.

```bash
# Activer la simulation
export SIMULATE=1
make simulate

# Ou directement
python3 simulate.py

# Test unitaire du moteur
make test-engine
```

### Fonctionnalités Simulation
- **Boutons virtuels** dans l'interface web
- **RFID simulé** avec bouton
- **LEDs simulées** (logs uniquement)
- **Serrure simulée**
- **Même logique** que le hardware réel

## 📊 Monitoring et Diagnostic

### Script de Monitoring
```bash
# Vérification ponctuelle du système
make monitor

# Monitoring continu (toutes les 30s)
make monitor-continuous

# Monitoring avec URL personnalisée
python3 monitor.py --api-url http://192.168.1.50:8000

# Monitoring avec intervalle personnalisé
python3 monitor.py --continuous --interval 60
```

### Validation d'Installation
```bash
# Valider l'installation complète
make validate

# Ou directement
python3 validate.py
```

### Diagnostic des Problèmes
```bash
# Vérifier les dépendances
make check-deps

# Vérifier le hardware
make check-hardware

# Voir les informations système
make info
```

## 📁 Structure du Projet

```
slotmachine/
├── hal/                    # Hardware Abstraction Layer
│   ├── gpio_pins.py       # Mapping GPIO
│   ├── inputs.py          # Gestion boutons
│   ├── leds_io.py         # Gestion LEDs
│   ├── ledstrip_ws281x.py # Ruban LED
│   ├── rfid_mfrc522.py    # Lecteur RFID
│   └── lock_io.py         # Serrure
├── game/                   # Moteur de jeu
│   ├── state.py           # FSM et états
│   ├── reels.py           # Rouleaux et symboles
│   ├── paytable.py        # Table des gains
│   └── engine.py          # Moteur principal
├── api/                    # API FastAPI
│   ├── server.py          # Serveur principal
│   └── schemas.py         # Modèles Pydantic
├── ui/web/                 # Interface web
│   ├── index.html         # Interface principale
│   └── app.js             # JavaScript
├── config/                 # Configuration
│   ├── settings.py        # Gestion config
│   └── config.yml         # Config principale
├── scripts/                # Scripts d'installation
│   ├── install.sh         # Installation automatique
│   └── service-install.sh # Service systemd
├── tests/                  # Tests unitaires
├── main.py                # Point d'entrée principal
├── simulate.py            # Mode simulation
├── monitor.py             # Script de monitoring
├── validate.py            # Validation d'installation
├── requirements.txt       # Dépendances Python
├── requirements-dev.txt   # Dépendances développement
├── Dockerfile            # Configuration Docker
├── docker-compose.yml    # Docker Compose
├── Makefile              # Commandes make
└── README.md             # Cette documentation
```

## 🐳 Déploiement Docker

### Docker Simple
```bash
# Construction de l'image
make docker-build

# Lancement du conteneur
make docker-run

# Ou manuellement
docker build -t slotmachine:latest .
docker run -p 8000:8000 -p 3000:3000 slotmachine:latest
```

### Docker Compose
```bash
# Lancement en production
docker-compose up -d

# Lancement en développement
docker-compose --profile dev up

# Arrêt
docker-compose down
```

**Note:** Docker ne peut pas accéder au GPIO. Le mode simulation est automatiquement activé.

## ⚙️ Configuration Avancée

### Personnalisation des Symboles
```yaml
# config/config.yml
game:
  symbols:
    - symbol: "🍒"
      weight: 20    # Probabilité relative
      value: 1      # Valeur pour tri
    - symbol: "💎"
      weight: 2
      value: 50
```

### Table des Gains Personnalisée
```yaml
game:
  paytable:
    "🍒🍒🍒🍒🍒": 500    # 5 cerises
    "💎💎💎💎💎": 25000   # 5 diamants
    "🍒🍒🍒": 20          # 3 cerises
```

### Animation LED Strip
```yaml
ledstrip:
  num_leds: 60
  brightness: 128
  colors:
    idle: [0, 0, 50]        # RGB bleu faible
    rolling: [50, 25, 0]    # Orange
    win: [0, 50, 0]         # Vert
```

## 🔧 Dépannage

### Problèmes Courants

**GPIO non accessible:**
```bash
# Ajouter l'utilisateur au groupe gpio
sudo usermod -a -G gpio pi

# Vérifier les permissions
ls -l /dev/gpiomem
```

**SPI non activé:**
```bash
# Activer SPI
sudo raspi-config
# Interface Options → SPI → Enable

# Vérifier
lsmod | grep spi
```

**LED Strip ne fonctionne pas:**
```bash
# Exécuter en root/sudo pour DMA
sudo python3 main.py api

# Ou configurer les permissions DMA
sudo chown root:root /dev/mem
sudo chmod g+rw /dev/mem
```

**Connexion WebSocket échoue:**
- Vérifier les URLs dans `config.yml`
- Contrôler le firewall
- Tester avec `curl` ou navigateur

### Logs et Debug
```bash
# Logs service systemd
sudo journalctl -u slotmachine -f

# Logs fichier
tail -f /tmp/slotmachine.log

# Mode debug
python3 main.py api --debug
```

## 🛡️ Sécurité

### Token d'Authentification
```yaml
# config/config.yml
api:
  token: "votre_token_secret"
```

```javascript
// Utilisation côté client
fetch('/game/start', {
  headers: {
    'Authorization': 'Bearer votre_token_secret'
  }
});
```

### CORS
L'API autorise uniquement les requêtes depuis l'IP de la webapp configurée.

## 📞 Support

### Issues GitHub
Reportez les bugs et demandes de fonctionnalités sur GitHub.

### Configuration Minimale Test
```bash
# Test rapide sans hardware
SIMULATE=1 python3 simulate.py

# Vérifier l'API
curl http://localhost:8000/status

# Interface web
open http://localhost:3000
```

## 📜 Licence

MIT License - Voir fichier `LICENSE`

## 🎉 Remerciements

- Basé sur le mapping GPIO du repo `mavailable/escape-game-machine`
- Utilise les librairies `rpi_ws281x`, `mfrc522`, `FastAPI`
- Interface inspirée des machines à sous modernes
