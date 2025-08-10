#!/usr/bin/env python3
"""
Script de vérification et de validation de l'installation
"""
import os
import sys
import subprocess
import importlib
from pathlib import Path

class InstallationValidator:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.errors = []
        self.warnings = []
        
    def log_error(self, message):
        self.errors.append(message)
        print(f"❌ ERREUR: {message}")
    
    def log_warning(self, message):
        self.warnings.append(message)
        print(f"⚠️  ATTENTION: {message}")
    
    def log_success(self, message):
        print(f"✅ {message}")
    
    def check_python_version(self):
        """Vérifie la version Python"""
        print("\n🐍 Vérification Python...")
        version = sys.version_info
        if version.major == 3 and version.minor >= 11:
            self.log_success(f"Python {version.major}.{version.minor}.{version.micro}")
        elif version.major == 3 and version.minor >= 8:
            self.log_warning(f"Python {version.major}.{version.minor}.{version.micro} - version 3.11+ recommandée")
        else:
            self.log_error(f"Python {version.major}.{version.minor}.{version.micro} - version 3.11+ requise")
    
    def check_files_structure(self):
        """Vérifie la structure des fichiers"""
        print("\n📁 Vérification structure des fichiers...")
        
        required_files = [
            "main.py", "simulate.py", "requirements.txt", "Makefile",
            "config/config.yml", "config/settings.py",
            "hal/__init__.py", "hal/gpio_pins.py",
            "game/__init__.py", "game/engine.py",
            "api/__init__.py", "api/server.py",
            "ui/web/index.html", "ui/web/app.js"
        ]
        
        for file_path in required_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                self.log_success(f"Fichier présent: {file_path}")
            else:
                self.log_error(f"Fichier manquant: {file_path}")
    
    def check_dependencies(self):
        """Vérifie les dépendances Python"""
        print("\n📦 Vérification des dépendances...")
        
        # Lire requirements.txt
        req_file = self.project_root / "requirements.txt"
        if not req_file.exists():
            self.log_error("requirements.txt manquant")
            return
        
        with open(req_file) as f:
            requirements = [line.strip().split('==')[0] for line in f if line.strip() and not line.startswith('#')]
        
        for package in requirements:
            try:
                importlib.import_module(package.replace('-', '_'))
                self.log_success(f"Package disponible: {package}")
            except ImportError:
                self.log_warning(f"Package manquant: {package}")
    
    def check_permissions(self):
        """Vérifie les permissions des fichiers"""
        print("\n🔐 Vérification des permissions...")
        
        executable_files = ["main.py", "simulate.py", "monitor.py"]
        for file_name in executable_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                if os.access(file_path, os.X_OK):
                    self.log_success(f"Exécutable: {file_name}")
                else:
                    self.log_warning(f"Non exécutable: {file_name}")
            else:
                self.log_error(f"Fichier manquant: {file_name}")
    
    def check_configuration(self):
        """Vérifie la configuration"""
        print("\n⚙️  Vérification de la configuration...")
        
        # Vérifier config.yml
        config_file = self.project_root / "config" / "config.yml"
        if config_file.exists():
            self.log_success("config.yml présent")
            try:
                import yaml
                with open(config_file) as f:
                    config = yaml.safe_load(f)
                
                # Vérifier les sections importantes
                required_sections = ['api', 'webapp', 'game', 'hardware']
                for section in required_sections:
                    if section in config:
                        self.log_success(f"Section config présente: {section}")
                    else:
                        self.log_warning(f"Section config manquante: {section}")
            except Exception as e:
                self.log_error(f"Erreur lecture config.yml: {e}")
        else:
            self.log_error("config.yml manquant")
        
        # Vérifier .env
        env_file = self.project_root / ".env"
        if env_file.exists():
            self.log_success(".env présent")
        else:
            self.log_warning(".env manquant - utiliser .env.example comme base")
    
    def check_hardware_simulation(self):
        """Vérifie le mode simulation"""
        print("\n🔧 Vérification du mode simulation...")
        
        # Forcer le mode simulation pour les tests
        os.environ['SIMULATE'] = '1'
        
        try:
            sys.path.insert(0, str(self.project_root))
            from hal.inputs import InputManager
            
            self.log_success("Module HAL importable")
            
            # Test basique d'initialisation
            import asyncio
            async def test_hal():
                manager = InputManager()
                await manager.initialize()
                if manager.initialized:
                    self.log_success("HAL initialisable en mode simulation")
                else:
                    self.log_error("Échec d'initialisation HAL")
                await manager.cleanup()
            
            asyncio.run(test_hal())
            
        except Exception as e:
            self.log_error(f"Erreur module HAL: {e}")
    
    def check_api_imports(self):
        """Vérifie que l'API peut être importée"""
        print("\n🌐 Vérification de l'API...")
        
        try:
            sys.path.insert(0, str(self.project_root))
            from api.server import app
            self.log_success("Module API importable")
            
            # Vérifier FastAPI
            try:
                import fastapi
                self.log_success("FastAPI disponible")
            except ImportError:
                self.log_error("FastAPI non disponible")
                
        except Exception as e:
            self.log_error(f"Erreur module API: {e}")
    
    def run_all_checks(self):
        """Exécute toutes les vérifications"""
        print("🎰 VALIDATION DE L'INSTALLATION - MACHINE À SOUS")
        print("=" * 60)
        
        self.check_python_version()
        self.check_files_structure()
        self.check_dependencies()
        self.check_permissions()
        self.check_configuration()
        self.check_hardware_simulation()
        self.check_api_imports()
        
        # Résumé
        print("\n" + "=" * 60)
        print("📊 RÉSUMÉ DE LA VALIDATION")
        print("=" * 60)
        
        if not self.errors:
            print("🎉 SUCCÈS: Installation complète et fonctionnelle!")
            if self.warnings:
                print(f"⚠️  {len(self.warnings)} avertissement(s) à vérifier")
        else:
            print(f"❌ ÉCHEC: {len(self.errors)} erreur(s) critique(s)")
            print("Erreurs à corriger:")
            for error in self.errors:
                print(f"  - {error}")
        
        if self.warnings:
            print(f"\nAvertissements ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        # Instructions suivantes
        print("\n📋 ÉTAPES SUIVANTES:")
        if not self.errors:
            print("1. Adapter config/config.yml selon votre environnement")
            print("2. Tester en mode simulation: python3 simulate.py")
            print("3. Lancer l'API: python3 main.py api")
            print("4. Accéder à l'interface: http://localhost:3000")
            print("5. Installer en service: make service-install")
        else:
            print("1. Corriger les erreurs listées ci-dessus")
            print("2. Réexécuter cette validation")
            print("3. Installer les dépendances manquantes si nécessaire")
        
        return len(self.errors) == 0

def main():
    validator = InstallationValidator()
    success = validator.run_all_checks()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
