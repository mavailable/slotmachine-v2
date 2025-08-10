# Machine à Sous 5 Rouleaux - Résumé du Projet

## 📋 Vue d'Ensemble

Ce projet implémente un système complet de machine à sous à 5 rouleaux pour Raspberry Pi 4, offrant une expérience de jeu interactive avec hardware GPIO et interface web moderne.

## 🏗️ Architecture du Système

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Interface Web │    │   API FastAPI   │    │ Moteur de Jeu   │
│   (HTML/JS)     │◄──►│   (REST+WS)     │◄──►│   (Engine)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                        ┌─────────────────┐    ┌─────────────────┐
                        │  Configuration  │    │  Hardware HAL   │
                        │  (YAML/Env)     │    │   (GPIO/RFID)   │
                        └─────────────────┘    └─────────────────┘
```

## 🎯 Fonctionnalités Principales

### 🎰 Jeu
- **5 rouleaux** avec symboles configurables (🍒, 💎, 🍋, 🔔, ⭐, 🍀)
- **Système de crédits** via RFID
- **Verrous sélectionnables** (max 3 après défaite)
- **Table des gains** personnalisable
- **Animations visuelles** avec LED strip

### 🔧 Hardware
- **6 boutons GPIO** (START, 5 verrous)
- **6 LEDs de statut** 
- **Ruban LED WS2815** (animations)
- **Lecteur RFID MFRC522**
- **Serrure électromagnétique**
- **Capteur de position serrure**

### 🌐 Interface
- **API REST** pour commandes
- **WebSocket** pour événements temps réel
- **Interface responsive** multi-écrans
- **Configuration IP/ports** flexible

### 🛠️ Développement
- **Mode simulation** complet
- **Tests unitaires** (pytest)
- **Monitoring système** 
- **Validation automatique**
- **Docker support**

## 🚀 Démarrage Rapide

```bash
# Installation complète
git clone <repo> && cd slotmachine
make install

# Validation
make validate

# Test en simulation
make simulate

# Lancement production
make both
```

## 📊 Métriques du Projet

- **Lignes de code**: ~3000+ lignes Python/JavaScript
- **Modules**: 15+ modules organisés
- **Tests**: 30+ tests unitaires
- **Documentation**: README complet + commentaires
- **Configuration**: 100% paramétrable

## 🎮 États du Jeu (FSM)

```
WAIT_TAG ──► WAIT_START ──► SELECT_LOCKS ──► ROLLING ──► EVAL ──► WIN/LOSE
    ▲            │              │              │          │         │
    │            │              └──────────────┘          │         │
    │            └───────────────────────────────────────┘         │
    └──────────────────────────────────────────────────────────────┘
```

## 🔒 Sécurité

- **Authentification** par token API
- **CORS** configuré pour webapp
- **Validation** des entrées (Pydantic)
- **Isolation** hardware via HAL
- **Mode simulation** sécurisé

## 🧪 Tests et Qualité

### Types de Tests
- **Unitaires**: Logique de jeu, FSM, calculs
- **Intégration**: API, WebSocket, HAL
- **Hardware**: GPIO, capteurs (mode réel)
- **Performance**: Temps de réponse, mémoire

### Outils Qualité
- **Black**: Formatage code
- **Flake8**: Linting
- **Pytest**: Framework de test
- **Coverage**: Couverture de code
- **Type hints**: Annotations complètes

## 📦 Déploiement

### Options de Déploiement
1. **Installation directe** (recommandé pour production)
2. **Service systemd** (démarrage automatique)
3. **Docker containers** (développement/test)
4. **Virtual environment** (développement local)

### Environnements Supportés
- **Raspberry Pi OS** (Bookworm recommandé)
- **Ubuntu/Debian** (mode simulation)
- **Docker** (toutes plateformes)

## 🔧 Configuration

### Fichiers de Configuration
- **`config/config.yml`**: Configuration principale
- **`.env`**: Variables d'environnement
- **`requirements.txt`**: Dépendances Python
- **`Makefile`**: Commandes d'automatisation

### Paramètres Clés
- **Symboles et probabilités** des rouleaux
- **Table des gains** personnalisable
- **Adresses IP/ports** API et webapp
- **Paramètres hardware** GPIO, LED, RFID
- **Animations et couleurs** LED strip

## 📈 Évolutivité

### Extensions Possibles
- **Multi-langues** (i18n)
- **Jackpot progressif**
- **Statistiques joueurs**
- **Sons et musique**
- **Jeux bonus**
- **Connectivité cloud**

### Architecture Modulaire
- **HAL extensible** pour nouveaux capteurs
- **API versionnée** pour compatibilité
- **Interface pluggable** pour thèmes
- **Configuration dynamique** sans redémarrage

## 🤝 Contribution

Le projet suit les standards modernes de développement Python avec documentation complète, tests exhaustifs et architecture modulaire permettant l'extension et la maintenance faciles.

### Ressources
- **Documentation**: README.md + CONTRIBUTING.md
- **Exemples**: Scripts de démonstration
- **Tests**: Suite complète avec mocks
- **CI/CD**: Prêt pour intégration continue

---

*Projet développé pour Raspberry Pi 4 avec architecture professionnelle et code production-ready.*
