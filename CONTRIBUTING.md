# Contribuer au Projet Machine à Sous

Merci de votre intérêt pour contribuer à ce projet ! Voici comment vous pouvez participer.

## 🚀 Commencer

### Prérequis
- Python 3.11+
- Raspberry Pi 4 (pour tests hardware)
- Git
- Connaissance de FastAPI, JavaScript vanilla, et GPIO

### Configuration de Développement
1. **Fork** le repository
2. **Clone** votre fork :
   ```bash
   git clone https://github.com/votre-username/slotmachine.git
   cd slotmachine
   ```
3. **Installer** les dépendances :
   ```bash
   make install-dev
   ```
4. **Configurer** l'environnement de développement :
   ```bash
   cp .env.example .env
   # Éditer .env avec vos paramètres
   ```

## 🛠️ Types de Contributions

### 🐛 Signaler des Bugs
- Utilisez les **GitHub Issues**
- Incluez les **logs d'erreur**
- Décrivez les **étapes de reproduction**
- Spécifiez votre **environnement** (OS, Python, hardware)

### 💡 Proposer des Fonctionnalités
- Créez une **issue** avec le label `enhancement`
- Décrivez le **cas d'usage**
- Proposez une **implémentation** si possible

### 🔧 Pull Requests
1. **Créez une branche** pour votre fonctionnalité :
   ```bash
   git checkout -b feature/ma-nouvelle-fonctionnalite
   ```
2. **Développez** en suivant les standards
3. **Testez** vos modifications :
   ```bash
   make test
   make test-simulation
   ```
4. **Commitez** avec des messages clairs :
   ```bash
   git commit -m "feat: ajouter support pour nouveau capteur"
   ```
5. **Push** et créez une **Pull Request**

## 📝 Standards de Code

### Python
- **PEP 8** compliance
- **Type hints** obligatoires
- **Docstrings** pour les fonctions publiques
- **Tests unitaires** pour les nouvelles fonctionnalités

### JavaScript
- **ES6+** syntax
- **Commentaires JSDoc** pour les fonctions
- **Responsive design** pour l'interface

### Configuration
- **YAML** pour la configuration
- **Variables d'environnement** pour les surcharges
- **Validation** avec Pydantic

## 🧪 Tests

### Tests Unitaires
```bash
# Tous les tests
make test

# Tests spécifiques
python -m pytest tests/test_engine.py -v

# Coverage
make test-coverage
```

### Tests Hardware
```bash
# Mode simulation (sans hardware)
make test-simulation

# Tests hardware réels (sur Raspberry Pi)
make test-hardware
```

### Tests d'Intégration
```bash
# API + WebSocket
make test-api

# Interface web
make test-web
```

## 📂 Structure et Architecture

### Modules Principaux
- **`hal/`** : Hardware Abstraction Layer
- **`game/`** : Logique de jeu et état
- **`api/`** : Serveur FastAPI
- **`ui/web/`** : Interface utilisateur
- **`config/`** : Gestion de configuration

### Ajout de Nouveaux Composants Hardware
1. **Créer** le module dans `hal/`
2. **Implémenter** l'interface asynchrone
3. **Ajouter** le support simulation
4. **Intégrer** dans `engine.py`
5. **Tester** avec et sans hardware

### Ajout de Nouvelles Fonctionnalités API
1. **Définir** les schémas Pydantic
2. **Implémenter** les endpoints
3. **Ajouter** les événements WebSocket si nécessaire
4. **Documenter** l'API
5. **Tester** avec l'interface web

## 🎨 Interface Utilisateur

### Design Guidelines
- **Responsive** : support mobile et desktop
- **Accessible** : WCAG 2.1 compliance
- **Modern** : CSS Grid/Flexbox, animations fluides
- **Thème sombre** par défaut avec option claire

### Ajout de Nouvelles Interfaces
1. **Wireframe** de l'interface
2. **HTML sémantique** avec accessibility
3. **CSS responsive** avec variables
4. **JavaScript vanilla** (pas de frameworks)
5. **Tests multi-navigateurs**

## 📚 Documentation

### Documentation Requise
- **README.md** : mise à jour si nécessaire
- **Code comments** : expliquer la logique complexe
- **API docs** : automatique via FastAPI
- **Hardware setup** : schémas de câblage

### Format Documentation
- **Markdown** pour les docs générales
- **Docstrings** Python avec format Google/Numpy
- **JSDoc** pour le JavaScript
- **OpenAPI** pour l'API (automatique)

## 🔄 Workflow de Développement

### Branches
- **`main`** : code stable, production
- **`develop`** : intégration des fonctionnalités
- **`feature/*`** : nouvelles fonctionnalités
- **`bugfix/*`** : corrections de bugs
- **`hotfix/*`** : corrections urgentes

### Releases
- **Semantic versioning** (x.y.z)
- **Changelog** mis à jour
- **Tags Git** pour les releases
- **Tests complets** avant release

## 🚨 Debugging et Dépannage

### Logs de Debug
```bash
# Activer les logs détaillés
export LOG_LEVEL=DEBUG
python main.py api

# Logs temps réel
tail -f /tmp/slotmachine.log
```

### Mode Simulation
```bash
# Développement sans hardware
export SIMULATE=1
python simulate.py
```

### Outils de Debug
- **pytest** avec `-v` et `-s`
- **FastAPI** docs automatiques sur `/docs`
- **WebSocket** test avec navigateur dev tools
- **GPIO** simulation avec logs

## 🤝 Communauté

### Communication
- **GitHub Issues** : bugs et fonctionnalités
- **Discussions** : questions générales
- **Wiki** : documentation communautaire

### Code of Conduct
- **Respectueux** et inclusif
- **Constructif** dans les critiques
- **Collaboration** avant compétition
- **Apprentissage** mutuel encouragé

## 📋 Checklist Pull Request

Avant de soumettre votre PR :

- [ ] Code conforme aux standards
- [ ] Tests ajoutés/mis à jour
- [ ] Documentation mise à jour
- [ ] Simulation testée
- [ ] Pas de warnings/erreurs
- [ ] Commit messages clairs
- [ ] Pas de conflits avec main
- [ ] Review de votre propre code

## 🏆 Reconnaissance

### Contributors
Tous les contributeurs sont listés dans le README et bénéficient de reconnaissance pour leurs apports.

### Types de Contributions Valorisées
- **Code** : nouvelles fonctionnalités, bugfixes
- **Documentation** : améliorations, traductions
- **Tests** : couverture, cas edge
- **Design** : UX/UI, illustrations
- **Hardware** : schémas, composants
- **Community** : aide aux utilisateurs, reviews

Merci de contribuer à faire de ce projet une référence pour les machines à sous sur Raspberry Pi ! 🎰
