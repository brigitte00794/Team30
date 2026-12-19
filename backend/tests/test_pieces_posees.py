"""Pièce changée ou pièce manquante, dans la même phrase : le cas de la démo (pompe Glacéo, joint à commander)."""
import json
from types import SimpleNamespace

import pytest

from backend.app import comprendre, config, llm


class FauxClient:
    """Imite client.chat.completions.create et rend une réponse prévue (comme dans test_llm.py)."""

    def __init__(self, reponse: str):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=lambda **_: SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=reponse))],
            usage=SimpleNamespace(prompt_tokens=100, completion_tokens=20))))

RESTO = ("Je sors de chez Resto'Campus à Vaulx-en-Velin. J'ai changé la pompe sur la Glacéo, une heure vingt "
         "sur place, il me manquait le joint, je repasse jeudi.")


@pytest.fixture
def modele(monkeypatch):
    monkeypatch.setenv("MODEL_API_KEY", "cle-de-test")
    config.reglages.cache_clear()
    llm.remettre_a_zero()

    def brancher(reponse: dict):
        monkeypatch.setattr(llm, "_client", lambda: FauxClient(json.dumps(reponse)))

    yield brancher
    config.reglages.cache_clear()
    llm.remettre_a_zero()


def etat(lecture) -> dict:
    return {p.mention.lower(): p.manquante for p in lecture.pieces}


def test_regles_pompe_posee_et_joint_manquant_dans_la_meme_phrase():
    assert etat(comprendre.lire_par_regles(RESTO)) == {"pompe": False, "joint": True}


def test_regles_besoin_de_piece_non_dispo_reste_manquante():
    lecture = comprendre.lire_par_regles("Besoin pompe POMPE-POL-100, non dispo. Client prévenu.")
    assert lecture.pieces and all(p.manquante for p in lecture.pieces)


def test_le_filet_rajoute_la_pompe_oubliee_par_le_modele(modele):
    # Ce que le modèle a rendu en ligne le 19/12 : la pompe seulement dans « travaux ».
    modele({"client_mention": "Resto'Campus à Vaulx-en-Velin", "travaux": "J'ai changé la pompe sur la Glacéo",
            "pieces": [{"mention": "joint", "quantite": 1, "manquante": True}],
            "duree_sur_site_min": 80, "resultat": "piece_a_commander", "retour_prevu": True,
            "citations": [{"champ": "travaux", "extrait": "J'ai changé la pompe sur la Glacéo"},
                          {"champ": "duree_sur_site_min", "extrait": "une heure vingt sur place"}]})
    lecture = comprendre.comprendre(RESTO)
    assert lecture.source == "modele"
    assert etat(lecture) == {"joint": True, "pompe": False}
    assert any(c.champ == "pieces" and c.extrait == "pompe" for c in lecture.citations)


def test_le_filet_ne_double_pas_une_piece_deja_lue(modele):
    modele({"pieces": [{"mention": "la pompe", "quantite": 1, "manquante": False},
                       {"mention": "le joint", "quantite": 1, "manquante": True}]})
    assert len(comprendre.comprendre(RESTO).pieces) == 2


def test_le_filet_n_ajoute_pas_une_piece_sans_verbe_d_action(modele):
    # « fluide » lu sur la plaque, « compresseur » juste nommé : rien à ajouter.
    texte = "Contrôle de la chambre froide, le compresseur chauffe un peu. Plaque : 2,1 kg de fluide R404A."
    modele({"machine_mention": "la chambre froide", "pieces": []})
    assert comprendre.comprendre(texte).pieces == []


def test_l_invite_dit_qu_une_piece_changee_va_dans_pieces():
    assert "j'ai changé la pompe" in comprendre.SYSTEME
