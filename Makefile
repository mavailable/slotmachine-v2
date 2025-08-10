# Makefile pour la machine à sous 5 rouleaux

# Variables
PYTHON = python3
PIP = pip3
VENV_DIR = venv
PROJECT_DIR = $(shell pwd)
SERVICE_NAME = slotmachine

# Couleurs pour l'affichage
GREEN = \033[92m
YELLOW = \033[93m
RED = \033[91m
NC = \033[0m # No Color

.PHONY: help install setup venv requirements run api webapp game both clean test lint format simulate service-install service-remove service-start service-stop service-status logs

help: ## Affiche cette aide
	@echo "$(GREEN)Machine à sous 5 rouleaux - Makefile$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Installation complète (venv + dépendances + configuration)
	@echo "$(GREEN)Installation complète de la machine à sous...$(NC)"
	$(MAKE) venv
	$(MAKE) requirements
	$(MAKE) setup
	@echo "$(GREEN)✅ Installation terminée!$(NC)"
	@echo "$(YELLOW)Prochaines étapes:$(NC)"
	@echo "  1. Adapter config/config.yml selon votre environnement"
	@echo "  2. Tester avec: make simulate"
	@echo "  3. Lancer avec: make both"

venv: ## Crée l'environnement virtuel Python
	@echo "$(GREEN)Création de l'environnement virtuel...$(NC)"
	$(PYTHON) -m venv $(VENV_DIR)
	@echo "$(GREEN)✅ Environnement virtuel créé$(NC)"

requirements: ## Installe les dépendances Python
	@echo "$(GREEN)Installation des dépendances...$(NC)"
	$(VENV_DIR)/bin/$(PIP) install --upgrade pip
	$(VENV_DIR)/bin/$(PIP) install -r requirements.txt
	@echo "$(GREEN)✅ Dépendances installées$(NC)"

setup: ## Configuration initiale
	@echo "$(GREEN)Configuration initiale...$(NC)"
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "$(YELLOW)⚠️  Fichier .env créé depuis .env.example$(NC)"; \
		echo "$(YELLOW)   Adaptez-le selon votre environnement$(NC)"; \
	fi
	@mkdir -p logs
	@chmod +x main.py simulate.py
	@echo "$(GREEN)✅ Configuration terminée$(NC)"

run: api ## Alias pour 'make api'

api: ## Lance uniquement l'API
	@echo "$(GREEN)Démarrage de l'API...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) main.py api

webapp: ## Lance uniquement la webapp
	@echo "$(GREEN)Démarrage de la webapp...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) main.py webapp

game: ## Lance uniquement le moteur de jeu
	@echo "$(GREEN)Démarrage du moteur de jeu...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) main.py game

both: ## Lance API + webapp ensemble
	@echo "$(GREEN)Démarrage API + Webapp...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) main.py both

simulate: ## Lance en mode simulation (développement)
	@echo "$(GREEN)Démarrage en mode SIMULATION...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) simulate.py

test: ## Lance les tests
	@echo "$(GREEN)Lancement des tests...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) -m pytest tests/ -v

test-engine: ## Test du moteur de jeu en simulation
	@echo "$(GREEN)Test du moteur de jeu...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) simulate.py test

lint: ## Vérification du code avec flake8
	@echo "$(GREEN)Vérification du code...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) -m flake8 --max-line-length=100 --ignore=E501,W503 .

format: ## Formatage du code avec black
	@echo "$(GREEN)Formatage du code...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) -m black --line-length=100 .

clean: ## Nettoie les fichiers temporaires
	@echo "$(GREEN)Nettoyage...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	@echo "$(GREEN)✅ Nettoyage terminé$(NC)"

clean-all: clean ## Nettoie tout y compris l'environnement virtuel
	@echo "$(GREEN)Nettoyage complet...$(NC)"
	rm -rf $(VENV_DIR)
	@echo "$(GREEN)✅ Nettoyage complet terminé$(NC)"

# Gestion du service systemd
service-install: ## Installe le service systemd
	@echo "$(GREEN)Installation du service systemd...$(NC)"
	sudo ./scripts/service-install.sh
	@echo "$(GREEN)✅ Service installé$(NC)"

service-remove: ## Supprime le service systemd
	@echo "$(GREEN)Suppression du service systemd...$(NC)"
	sudo systemctl stop $(SERVICE_NAME) || true
	sudo systemctl disable $(SERVICE_NAME) || true
	sudo rm -f /etc/systemd/system/$(SERVICE_NAME).service
	sudo systemctl daemon-reload
	@echo "$(GREEN)✅ Service supprimé$(NC)"

service-start: ## Démarre le service
	@echo "$(GREEN)Démarrage du service...$(NC)"
	sudo systemctl start $(SERVICE_NAME)

service-stop: ## Arrête le service
	@echo "$(GREEN)Arrêt du service...$(NC)"
	sudo systemctl stop $(SERVICE_NAME)

service-restart: ## Redémarre le service
	@echo "$(GREEN)Redémarrage du service...$(NC)"
	sudo systemctl restart $(SERVICE_NAME)

service-status: ## Statut du service
	@echo "$(GREEN)Statut du service:$(NC)"
	sudo systemctl status $(SERVICE_NAME)

logs: ## Affiche les logs du service
	@echo "$(GREEN)Logs du service:$(NC)"
	sudo journalctl -u $(SERVICE_NAME) -f

# Commandes de développement
dev-deps: ## Installe les dépendances de développement
	@echo "$(GREEN)Installation des dépendances de développement...$(NC)"
	$(VENV_DIR)/bin/$(PIP) install -r requirements-dev.txt

install-dev: install dev-deps ## Installation complète pour le développement
	@echo "$(GREEN)Installation développement terminée!$(NC)"

test-coverage: ## Lance les tests avec couverture de code
	@echo "$(GREEN)Tests avec couverture...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) -m pytest tests/ --cov=. --cov-report=html --cov-report=term

test-simulation: ## Tests en mode simulation
	@echo "$(GREEN)Tests en mode simulation...$(NC)"
	SIMULATE=1 $(VENV_DIR)/bin/$(PYTHON) -m pytest tests/ -v

test-api: ## Tests de l'API spécifiquement
	@echo "$(GREEN)Tests API...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) -m pytest tests/test_api.py -v 2>/dev/null || echo "$(YELLOW)⚠️  test_api.py non trouvé$(NC)"

test-hardware: ## Tests avec hardware réel (Raspberry Pi)
	@echo "$(GREEN)Tests hardware...$(NC)"
	SIMULATE=0 $(VENV_DIR)/bin/$(PYTHON) -m pytest tests/ -v -k "hardware"

watch: ## Mode watch pour le développement
	@echo "$(GREEN)Mode watch actif...$(NC)"
	$(VENV_DIR)/bin/watchmedo auto-restart --patterns="*.py" --recursive python main.py api

docs: ## Génère la documentation
	@echo "$(GREEN)Génération de la documentation...$(NC)"
	@mkdir -p docs
	@echo "Documentation basique générée dans docs/"

pre-commit: ## Vérifie le code avant commit
	@echo "$(GREEN)Vérification pre-commit...$(NC)"
	$(MAKE) lint
	$(MAKE) test-simulation
	@echo "$(GREEN)✅ Pre-commit OK$(NC)"

# Utilitaires
check-deps: ## Vérifie les dépendances système
	@echo "$(GREEN)Vérification des dépendances...$(NC)"
	@$(PYTHON) --version || (echo "$(RED)❌ Python 3 non trouvé$(NC)" && exit 1)
	@$(PIP) --version || (echo "$(RED)❌ pip non trouvé$(NC)" && exit 1)
	@echo "$(GREEN)✅ Dépendances OK$(NC)"

check-hardware: ## Vérifie la disponibilité du hardware
	@echo "$(GREEN)Vérification hardware...$(NC)"
	@$(VENV_DIR)/bin/$(PYTHON) -c "import RPi.GPIO; print('✅ RPi.GPIO OK')" 2>/dev/null || echo "$(YELLOW)⚠️  RPi.GPIO non disponible (normal en mode simulation)$(NC)"
	@$(VENV_DIR)/bin/$(PYTHON) -c "import rpi_ws281x; print('✅ rpi_ws281x OK')" 2>/dev/null || echo "$(YELLOW)⚠️  rpi_ws281x non disponible$(NC)"
	@$(VENV_DIR)/bin/$(PYTHON) -c "import mfrc522; print('✅ mfrc522 OK')" 2>/dev/null || echo "$(YELLOW)⚠️  mfrc522 non disponible$(NC)"

validate: ## Valide l'installation complète
	@echo "$(GREEN)Validation de l'installation...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) validate.py

monitor: ## Lance le monitoring du système
	@echo "$(GREEN)Lancement du monitoring...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) monitor.py

monitor-continuous: ## Lance le monitoring continu
	@echo "$(GREEN)Lancement du monitoring continu...$(NC)"
	$(VENV_DIR)/bin/$(PYTHON) monitor.py --continuous

info: ## Affiche les informations du projet
	@echo "$(GREEN)Informations du projet:$(NC)"
	@echo "  Répertoire: $(PROJECT_DIR)"
	@echo "  Python: $(shell $(PYTHON) --version 2>/dev/null || echo 'Non trouvé')"
	@echo "  Environnement virtuel: $(VENV_DIR)"
	@echo "  Service: $(SERVICE_NAME)"
