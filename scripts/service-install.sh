#!/bin/bash
# Script d'installation du service systemd

set -e

# Variables
SERVICE_NAME="slotmachine"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
USER="pi"
GROUP="pi"

# Fonction d'affichage coloré
print_green() { echo -e "\033[92m$1\033[0m"; }
print_yellow() { echo -e "\033[93m$1\033[0m"; }
print_red() { echo -e "\033[91m$1\033[0m"; }

echo "🎰 Installation du service systemd pour la machine à sous"
echo "========================================================"

# Vérifier les privilèges root
if [[ $EUID -ne 0 ]]; then
    print_red "❌ Ce script doit être exécuté en tant que root"
    print_yellow "   Utilisez: sudo ./scripts/service-install.sh"
    exit 1
fi

# Vérifier que le projet existe
if [[ ! -d "$PROJECT_DIR" ]]; then
    print_red "❌ Répertoire projet non trouvé: $PROJECT_DIR"
    exit 1
fi

if [[ ! -f "$PROJECT_DIR/main.py" ]]; then
    print_red "❌ Fichier main.py non trouvé dans $PROJECT_DIR"
    exit 1
fi

print_green "📁 Répertoire projet: $PROJECT_DIR"
print_green "👤 Utilisateur: $USER"

# Créer le fichier de service
print_green "📝 Création du fichier de service..."

cat > /etc/systemd/system/${SERVICE_NAME}.service << EOF
[Unit]
Description=Machine à sous 5 rouleaux
Documentation=https://github.com/user/slotmachine
After=network.target
Wants=network.target

[Service]
Type=simple
User=$USER
Group=$GROUP
WorkingDirectory=$PROJECT_DIR
Environment=PATH=$PROJECT_DIR/venv/bin:/usr/local/bin:/usr/bin:/bin
Environment=PYTHONPATH=$PROJECT_DIR
ExecStart=$PROJECT_DIR/venv/bin/python main.py both
ExecReload=/bin/kill -HUP \$MAINPID
KillMode=mixed
TimeoutStopSec=30
Restart=always
RestartSec=10

# Sécurité
PrivateTmp=true
ProtectHome=false
ProtectSystem=strict
ReadWritePaths=$PROJECT_DIR /tmp /var/log
NoNewPrivileges=false

# Hardware access pour GPIO
DeviceAllow=/dev/gpiomem rw
DeviceAllow=/dev/spidev0.0 rw
DeviceAllow=/dev/spidev0.1 rw
SupplementaryGroups=gpio spi

# Logging
StandardOutput=journal
StandardError=journal
SyslogIdentifier=$SERVICE_NAME

[Install]
WantedBy=multi-user.target
EOF

print_green "✅ Fichier de service créé"

# Recharger systemd
print_green "🔄 Rechargement de systemd..."
systemctl daemon-reload

# Activer le service
print_green "🚀 Activation du service..."
systemctl enable ${SERVICE_NAME}.service

print_green "🎉 Service installé avec succès!"
echo ""
print_yellow "📋 Commandes utiles:"
echo "  Démarrer:    sudo systemctl start $SERVICE_NAME"
echo "  Arrêter:     sudo systemctl stop $SERVICE_NAME"
echo "  Redémarrer:  sudo systemctl restart $SERVICE_NAME"
echo "  Statut:      sudo systemctl status $SERVICE_NAME"
echo "  Logs:        sudo journalctl -u $SERVICE_NAME -f"
echo "  Désactiver:  sudo systemctl disable $SERVICE_NAME"
echo ""

read -p "Démarrer le service maintenant ? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_green "🚀 Démarrage du service..."
    systemctl start ${SERVICE_NAME}.service
    
    sleep 2
    
    if systemctl is-active --quiet ${SERVICE_NAME}.service; then
        print_green "✅ Service démarré avec succès!"
        systemctl status ${SERVICE_NAME}.service --no-pager -l
    else
        print_red "❌ Échec du démarrage du service"
        print_yellow "Vérifiez les logs: sudo journalctl -u $SERVICE_NAME -n 20"
    fi
else
    print_yellow "ℹ️  Service installé mais non démarré"
    print_yellow "   Démarrez-le avec: sudo systemctl start $SERVICE_NAME"
fi

echo ""
print_green "🔗 Une fois démarré, l'application sera accessible sur:"
echo "  API: http://$(hostname -I | awk '{print $1}'):8000"
echo "  Interface: http://$(hostname -I | awk '{print $1}'):3000"
