"""Un nom de client écrit en entier ne se redemande pas, que le modèle réponde ou non."""
import pytest

from backend.app import donnees
from backend.app.comprendre import Lecture, completer_pieces
from backend.app.retrouver import chercher_client, choisir, construire_index


@pytest.fixture(scope="module")
def index():
    return construire_index(donnees.charger())


@pytest.mark.parametrize("agence", ["Gennevilliers", "Vénissieux"])
@pytest.mark.parametrize("mention", [None, "chez"])
@pytest.mark.parametrize("nom", ["Maison Événements Gare 58", "Maison des Lilas Centre 52", "Comptoir du Coin Gare 48"])
def test_nom_complet(index, nom, mention, agence):
    lue = None if mention is None else nom
    choix = choisir(chercher_client(index, lue, f"Je sors de chez {nom}. C'est reparti.", [], agence))
    assert choix and nom in choix.libelle


def test_reference_dite_gardee():
    lecture = Lecture(pieces=[{"mention": "le compresseur"}])
    texte = "J'ai changé le compresseur, référence COMP-GLA-100. C'est reparti."
    assert [p.mention for p in completer_pieces(lecture, texte).pieces] == ["COMP-GLA-100"]
