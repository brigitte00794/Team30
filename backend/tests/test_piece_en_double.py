"""Le modèle peut rendre deux fois la même pièce et oublier le résultat : le bon reste juste (vu en ligne le 19/12)."""
from backend.app import comprendre, llm
from backend.app.comprendre import CitationLue, Lecture, PieceLue

TEXTE = ("Je sors de chez Maison Événements Gare 58. Sur l'armoire réfrigérée Glacéo, j'ai changé le compresseur, "
         "référence COMP-GLA-100. C'est reparti, 35 minutes sur place.")


def lire(monkeypatch, **champs):
    monkeypatch.setattr(llm, "appeler", lambda *_: Lecture(**champs))
    return comprendre.comprendre(TEXTE)


def test_meme_piece_dite_deux_fois_comptee_une_fois(monkeypatch):
    lecture = lire(monkeypatch, pieces=[PieceLue(mention="j'ai changé le compresseur"), PieceLue(mention="COMP-GLA-100")])
    assert [(p.mention, p.quantite) for p in lecture.pieces] == [("COMP-GLA-100", 1)]


def test_resultat_oublie_repris_du_texte(monkeypatch):
    lecture = lire(monkeypatch, pieces=[PieceLue(mention="COMP-GLA-100")])
    assert lecture.resultat == "resolu"
    assert CitationLue(champ="resultat", extrait="C'est reparti") in lecture.citations
