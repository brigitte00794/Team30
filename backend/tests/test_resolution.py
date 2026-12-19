"""Spec 03 — tâches 1.2, 1.3 et 1.4 : retrouver() remplit la Resolution de modeles.py, avec ses preuves.

C'est l'objet que lisent les décisions des specs 04 à 09.
"""
import json
import re
from datetime import date
from pathlib import Path

import pytest

from backend.app import donnees, validation
from backend.app.comprendre import lire_par_regles
from backend.app.modeles import Resolution
from backend.app.retrouver import construire_index, rechercher, retrouver, vers_resolution

JOUR = date(2026, 12, 1)
BONS = [b for b in json.loads((Path(__file__).parent / "bons_exemples.json").read_text(encoding="utf-8"))
        if b["id"].startswith("D")]


@pytest.fixture(scope="module")
def base():
    con = donnees.charger()
    return con, construire_index(con)


def resoudre(base, texte, technicien="E059", planif_id=None):
    con, index = base
    tech = donnees.technicien(con, technicien)
    visite = donnees.visite(con, planif_id) if planif_id else None
    jour = donnees.date_prevue(con, planif_id) if planif_id else JOUR
    return retrouver(con, index, lire_par_regles(texte), texte, tech, jour, visite)


def sources(res: Resolution) -> dict[str, set[str]]:
    """Clés citées par fichier source : {"parc_equipements.csv": {"EQ-…"}, …}."""
    par_source: dict[str, set[str]] = {}
    for p in res.preuves:
        par_source.setdefault(p.source, set()).add(p.cle)
    return par_source


# --- 1.2 : avec une visite, client et machine de la visite, confiance 1,0 (P1) --------------------

@pytest.mark.parametrize("bon", BONS, ids=[b["id"] for b in BONS])
def test_p1_resolution_depuis_la_visite(base, bon):
    con, _ = base
    planif_id = re.search(r"PLAN-\d{4}-\d{4}", bon["source"]).group(0)
    visite = donnees.visite(con, planif_id)
    res = resoudre(base, bon["texte"], bon["technicien"], planif_id)
    assert isinstance(res, Resolution)
    assert (res.client.ref, res.client.confiance) == (visite.client_ref, 1.0)
    assert (res.machine.id, res.machine.confiance) == (visite.equipement_id, 1.0)
    assert res.date == donnees.date_prevue(con, planif_id)
    assert res.priorite == visite.priorite
    assert res.type_intervention == visite.type
    assert planif_id in sources(res)["interventions_planifiees.csv"]


def test_client_incertain_reste_vide_avec_ses_candidats(base):
    # « Pausa Café » : deux clients réels presque identiques → pas de choix silencieux (P2).
    res = resoudre(base, "Pausa Café, vitrine en panne, 1 h.", "E059")
    assert res.client.ref is None
    assert res.client.confiance < 0.85
    assert len(res.candidats["client"]) >= 2
    assert all({"ref", "libelle", "score"} <= set(c) for c in res.candidats["client"])


# --- 1.3 : machine (fiche du parc), pièces (prix du catalogue) et contrat actif -------------------

def test_machine_pieces_et_contrat_de_la_pizzeria(base):
    con, index = base
    res = resoudre(base, "Pizzeria Fratelli, chambre froide ne descend plus, changé le compresseur COMP-KAL-114, "
                         "1h30 sur place, c'est reparti.")
    assert res.agence == "Gennevilliers" and res.date == JOUR and res.type_intervention == "depannage"
    assert res.client.ref == "CLI-10644" and res.client.nom
    machine = index.machine(res.machine.id)
    assert res.machine.id == "EQ-110282"
    assert (res.machine.marque, res.machine.fluide, res.machine.date_mise_en_service) == (
        machine.marque, machine.fluide, machine.date_mise_en_service)
    assert res.machine.numero_serie                                    # lu dans parc_equipements.csv

    piece = res.pieces[0]
    catalogue = index.catalogue["COMP-KAL-114"]
    assert (piece.ref, piece.confiance, piece.manquante) == ("COMP-KAL-114", 1.0, False)
    assert (piece.prix_achat_cents, piece.prix_vente_cents) == (catalogue.prix_achat_cents, catalogue.prix_vente_cents)
    assert isinstance(piece.prix_vente_cents, int) and piece.prix_vente_cents > 0
    assert piece.famille == "COMP"

    assert (res.contrat.id, res.contrat.formule, res.contrat.source) == ("CT-IDF-0155", "Confort", "machine")
    assert res.contrat.confiance == 1.0


def test_piece_manquante_marquee(base):
    res = resoudre(base, "Pizzeria Fratelli, chambre froide, il me manquait le joint de porte, je repasse demain. 1 h.")
    assert any(p.manquante for p in res.pieces)


def test_contrat_pas_plus_sur_que_le_client(base):
    res = resoudre(base, "Pausa Café, vitrine en panne, 1 h.", "E059")
    assert res.contrat.confiance < 0.85


# --- 1.4 : preuves (fichier, clé, valeur) jointes à chaque objet retrouvé -------------------------

def test_preuves_de_chaque_objet(base):
    res = resoudre(base, "Pizzeria Fratelli, chambre froide ne descend plus, changé le compresseur COMP-KAL-114, "
                         "1h30 sur place, c'est reparti.")
    par_source = sources(res)
    assert "CLI-10644" in par_source["clients_idf_sellsy.csv"]
    assert "EQ-110282" in par_source["parc_equipements.csv"]
    assert "COMP-KAL-114" in par_source["catalogue_pieces.csv"]
    assert "CT-IDF-0155" in par_source["contrats_maintenance.csv"]
    assert all(p.valeur.strip() for p in res.preuves)
    assert any("Confort" in p.valeur for p in res.preuves if p.cle == "CT-IDF-0155")


def test_preuve_client_lyonnais(base):
    con, _ = base
    bon = next(b for b in BONS if "PLAN-2026-0081" in b["source"])
    res = resoudre(base, bon["texte"], bon["technicien"], "PLAN-2026-0081")
    assert res.client.ref.startswith("411LY")
    assert res.client.ref in sources(res)["clients_lyon_ebp.csv"]


def test_vers_resolution_ne_refait_pas_la_recherche(base):
    con, index = base
    texte = "Pizzeria Fratelli, chambre froide, 1 h, c'est reparti."
    tech, lecture = donnees.technicien(con, "E059"), lire_par_regles(texte)
    recherche = rechercher(con, index, lecture, texte, tech, JOUR)
    assert vers_resolution(recherche, index, tech, JOUR) == retrouver(con, index, lecture, texte, tech, JOUR)


# --- Bout à bout : les vraies décisions (04 à 09) tournent sur un vrai bon -------------------------

def test_les_vraies_decisions_ne_plantent_pas(base, monkeypatch):
    con, index = base
    monkeypatch.setattr(validation, "registre", validation.Registre())
    for texte, planif in [
        ("Pizzeria Fratelli, chambre froide ne descend plus, changé le compresseur COMP-KAL-114, 1h30, c'est reparti.", None),
        ("Pizzeria Fratelli, chambre froide, il me manquait le joint de porte, je repasse demain. 1 h.", None),
    ] + [(b["texte"], re.search(r"PLAN-\d{4}-\d{4}", b["source"]).group(0)) for b in BONS]:
        tech = "E059" if planif is None else next(b["technicien"] for b in BONS if planif in b["source"])
        sortie = validation.traiter_bon(con, index, tech, texte, planif)
        titres = [d.titre for d in sortie["decisions"]]
        assert "Erreur de calcul, à vérifier" not in titres, (texte, [d.motif for d in sortie["decisions"]])
        factures = [d for d in sortie["decisions"] if d.type == "facture"]
        assert len(factures) == 1


def test_piece_manquante_pas_facturee(base, monkeypatch):
    con, index = base
    monkeypatch.setattr(validation, "registre", validation.Registre())
    sortie = validation.traiter_bon(con, index, "E059",
                                    "Pizzeria Fratelli, chambre froide, il me manquait le joint de porte, "
                                    "je repasse demain. 1 h.")
    facture = next(d for d in sortie["decisions"] if d.type == "facture")
    assert not any("joint" in ligne.libelle.lower() for ligne in facture.lignes)
    assert any(d.type == "piece_retour" for d in sortie["decisions"])
