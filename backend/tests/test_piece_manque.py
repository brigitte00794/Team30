"""« il me manque la pompe » (présent) : pièce à commander, jamais posée ni facturée."""
import pytest

from backend.app.comprendre import lire_par_regles


@pytest.mark.parametrize("phrase", ["il me manque la pompe", "il manque la pompe", "il me manquait la pompe"])
def test_piece_qui_manque(phrase):
    lecture = lire_par_regles(f"Le lave-vaisselle est en panne, {phrase}, je dois repasser, 45 minutes sur place.")
    assert lecture.resultat == "piece_a_commander"
    assert all(p.manquante for p in lecture.pieces)


def test_rien_ne_manque():
    assert lire_par_regles("J'ai changé la pompe, il ne manque rien, ça marche.").resultat == "resolu"
