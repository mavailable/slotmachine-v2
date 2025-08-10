#!/bin/bash
# Script d'installation pour la machine à sous

set -e

echo "🎰 Installation de la machine à sous 5 rouleaux"
echo "================================================"

# Variables
PROJECT_DIR="/home/pi/slotmachine"
REPO_URL="https://github.com/user/slotmachine.git"  # À adapter
USER="pi"

# Fonction d'affichage coloré
print_green() { echo -e "\033[92m$1\033[0m"; }
print_yellow() { echo -e "\033[93m$1\033[0m"; }
print_red() { echo -e "\033[91m$1\033[0m"; }

# Vérifier que nous sommes sur Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null; then
    print_yellow "⚠️  Ce script est conçu pour Raspberry Pi"
    read -p "Continuer quand même ? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Vérifier les privilèges
if [[ $EUID -eq 0 ]]; then
    print_red "❌ Ne pas exécuter ce script en tant que root"
    print_yellow "   Utilisez: ./scripts/install.sh"
    exit 1
fi

print_green "📦 Mise à jour du système..."
sudo apt update

print_green "📚 Installation des dépendances système..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    git \
    build-essential \
    cmake \
    libffi-dev \
    libssl-dev \
    scons \
    swig

# Dépendances pour rpi_ws281x
print_green "🌈 Installation des dépendances LED strip..."
sudo apt install -y \
    libportaudio2 \
    libasound2-dev \
    gcc \
    g++

# Activer SPI si pas déjà fait
print_green "🔧 Configuration SPI..."
if ! grep -q "dtparam=spi=on" /boot/config.txt; then
    echo "dtparam=spi=on" | sudo tee -a /boot/config.txt
    print_yellow "⚠️  SPI activé - redémarrage requis après installation"
fi

# Créer le répertoire de destination
print_green "📁 Préparation du répertoire..."
if [[ -d "$PROJECT_DIR" ]]; then
    print_yellow "⚠️  Le répertoire $PROJECT_DIR existe déjà"
    read -p "Supprimer et réinstaller ? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf "$PROJECT_DIR"
    else
        print_red "❌ Installation annulée"
        exit 1
    fi
fi

# Copier les fichiers depuis le répertoire actuel
print_green "📋 Copie des fichiers..."
cp -r "$(dirname "$(dirname "$0")")" "$PROJECT_DIR"

# Changer le propriétaire
sudo chown -R $USER:$USER "$PROJECT_DIR"

# Se déplacer dans le répertoire
cd "$PROJECT_DIR"

print_green "🐍 Configuration de l'environnement Python..."
make install

print_green "⚙️  Configuration initiale..."
# Créer le fichier de configuration local
if [[ ! -f config/config.local.yml ]]; then
    cat > config/config.local.yml << EOF
# Configuration locale (surcharge config.yml)
api:
  host: "0.0.0.0"
  port: 8000

webapp:
  host: "0.0.0.0"
  port: 3000
  api_base_url: "http://$(hostname -I | awk '{print $1}'):8000"
  ws_base_url: "ws://$(hostname -I | awk '{print $1}'):8000/ws"

# Décommenter pour personnaliser
# gpio:
#   buttons: [5, 6, 22, 23, 17, 16]
#   leds: [27, 21, 4, 19, 20, 12]

# game:
#   initial_credits: 1000
#   spin_cost: 50
EOF
    print_green "✅ Configuration locale créée"
fi

# Tester l'installation
print_green "🧪 Test de l'installation..."
if make test-engine; then
    print_green "✅ Test du moteur réussi"
else
    print_yellow "⚠️  Test du moteur échoué (normal si hardware non connecté)"
fi

print_green "🎉 Installation terminée!"
echo ""
print_yellow "📋 Prochaines étapes:"
echo "  1. Vérifier/adapter la configuration:"
echo "     nano $PROJECT_DIR/config/config.yml"
echo ""
echo "  2. Tester en mode simulation:"
echo "     cd $PROJECT_DIR && make simulate"
echo ""
echo "  3. Installer le service système (optionnel):"
echo "     cd $PROJECT_DIR && make service-install"
echo ""
echo "  4. Lancer l'application:"
echo "     cd $PROJECT_DIR && make both"
echo ""
print_green "🔗 URLs d'accès:"
echo "  API: http://$(hostname -I | awk '{print $1}'):8000"
echo "  Interface: http://$(hostname -I | awk '{print $1}'):3000"
echo ""

# Vérifier si redémarrage nécessaire
if ! lsmod | grep -q spi_bcm2835; then
    print_yellow "⚠️  Redémarrage recommandé pour activer SPI:"
    print_yellow "     sudo reboot"
fi
