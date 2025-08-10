"""
Tests pour la machine à sous.
"""
import pytest
import asyncio
import sys
import os

# Ajouter le répertoire parent au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Forcer le mode simulation pour les tests
os.environ['SIMULATE'] = '1'
