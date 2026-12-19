"""Spec 03 — tâche 1.3 (partie pièces) : référence, famille + marque, universelle, la plus utilisée (RES-2.3)."""
from datetime import date

import pytest

from backend.app import donnees
from backend.app.comprendre import PieceLue
from backend.app.retrouver import chercher_piece, choisir, construire_index

JOUR = date(2026, 12, 1)


@pytest.fixture(scope="module")
def base():
    con = donnees.charger()
    return con, construire_index(con)


def test_reference_dite_avec_ses_prix_en_centimes(base):
    _, index = base
    candidats = chercher_piece(index, PieceLue(mention="COMP-KAL-114"), index.machine("EQ-110282"), [])
    assert [(c.ref, c.score) for c in candidats] == [("COMP-KAL-114", 1.0)]
    piece = index.catalogue["COMP-KAL-114"]
    assert (piece.prix_achat_cents, piece.prix_vente_cents) == (36087, 71811)
    assert (piece.famille, piece.marque) == ("COMP", "Kalda")


def test_reference_inconnue(base):
    _, index = base
    assert chercher_piece(index, PieceLue(mention="COMP-KAL-999"), None, []) == []


def test_piece_attendue_de_la_visite_du_jour(base):
    # PLAN-2026-0064 (E085, EQ-171743 Polarys) : « Pièce ELECV-POL-107 reçue, retour planifié ».
    con, index = base
    visites = donnees.visites(con, "E085", JOUR)
    piece = choisir(chercher_piece(index, PieceLue(mention="électrovanne"), index.machine("EQ-171743"), visites))
    assert piece is not None and (piece.ref, piece.score) == ("ELECV-POL-107", 0.95)


def test_famille_et_marque_plusieurs_references_la_plus_utilisee_et_une_question(base):
    con, index = base
    machine = index.machine("EQ-110282")                       # chambre froide positive Kalda
    candidats = chercher_piece(index, PieceLue(mention="compresso"), machine, [])
    assert len(candidats) == 3 and all(c.ref.startswith("COMP-KAL-") for c in candidats)
    assert candidats[0].score == 0.7 and choisir(candidats) is None   # plusieurs références : on demande
    plus_utilisee = con.execute(
        """SELECT u.ref_piece FROM pieces_utilisees u
           JOIN (SELECT DISTINCT id, equipement_id FROM interventions) i ON i.id = u.intervention_id
           JOIN parc p ON p.equipement_id = i.equipement_id
           WHERE p.type = 'Chambre froide positive' AND u.ref_piece LIKE 'COMP-KAL-%'
           GROUP BY 1 ORDER BY count(*) DESC, 1 LIMIT 1"""
    ).fetchone()[0]
    assert candidats[0].ref == plus_utilisee


def test_famille_universelle(base):
    _, index = base
    candidats = chercher_piece(index, PieceLue(mention="le joint"), index.machine("EQ-110282"), [])
    assert candidats and all("-UNI-" in c.ref and c.ref.startswith("JOINT-") for c in candidats)


def test_machine_inconnue_toutes_marques(base):
    _, index = base
    candidats = chercher_piece(index, PieceLue(mention="compresseur"), None, [])
    assert candidats and all(c.ref.startswith("COMP-") for c in candidats) and candidats[0].score == 0.7


def test_mot_sans_famille(base):
    _, index = base
    assert chercher_piece(index, PieceLue(mention="raccord flare"), index.machine("EQ-110282"), []) == []


def test_catalogue_complet_en_centimes(base):
    _, index = base
    assert len(index.catalogue) == 571
    assert all(isinstance(p.prix_vente_cents, int) and isinstance(p.prix_achat_cents, int) for p in index.catalogue.values())
