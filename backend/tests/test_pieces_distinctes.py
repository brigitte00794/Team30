"""Une même pièce lue deux fois n'est facturée et réclamée qu'une fois (doublon vu en ligne sur un compresseur)."""
from types import SimpleNamespace as N

from backend.app.retrouver import pieces_distinctes


def _p(ref, manquante=False, mention="compresseur"):
    return N(choix=N(ref=ref) if ref else None, lue=N(manquante=manquante, mention=mention))


def test_meme_reference_posee_deux_fois_ne_compte_qu_une_fois():
    r = N(pieces=[_p("COMP-GLA-100"), _p("COMP-GLA-100", mention="COMP-GLA-100")])
    assert [p.choix.ref for p in pieces_distinctes(r)] == ["COMP-GLA-100"]


def test_pieces_differentes_et_posee_plus_manquante_sont_gardees():
    r = N(pieces=[_p("POMPE-GLA-107"), _p("JOINT-UNI-100", True), _p("POMPE-GLA-107", True), _p(None), _p(None)])
    assert len(pieces_distinctes(r)) == 5
