"""Réglages communs à tous les tests."""
import pytest

from backend.app import limites


@pytest.fixture(autouse=True)
def compteur_de_debit_a_zero():
    # Tous les tests viennent de la même adresse (« testclient ») : sans remise à zéro,
    # les modules qui envoient beaucoup de bons atteindraient la limite de 20 par minute (SOC-2.2).
    limites.limiteur.reset()
    yield
