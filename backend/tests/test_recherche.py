"""Spec 03 — tâche 1.2 (partie recherche) : planning d'abord, puis agence, puis tous ; top 3 ; seuils → question."""
import json
import re
from datetime import date
from pathlib import Path

import pytest

from backend.app import donnees
from backend.app.comprendre import lire_par_regles
from backend.app.retrouver import chercher_client, chercher_machine, choisir, construire_index, depuis_planif

JOUR = date(2026, 12, 1)
BONS = [b for b in json.loads((Path(__file__).parent / "bons_exemples.json").read_text(encoding="utf-8"))
        if b["id"].startswith("D")]


@pytest.fixture(scope="module")
def base():
    con = donnees.charger()
    return con, construire_index(con)


def visite_du_bon(con, bon):
    planif_id = re.search(r"PLAN-\d{4}-\d{4}", bon["source"]).group(0)
    return donnees.visite(con, planif_id)


# --- P1 : avec planif_id, client et machine sont ceux de la visite --------------------------------

def test_p1_cinq_visites_du_1er_decembre(base):
    con, index = base
    planif_ids = [r[0] for r in con.execute(
        "SELECT planif_id FROM interventions_planifiees WHERE date_prevue = '2026-12-01' ORDER BY agence DESC, planif_id LIMIT 5"
    ).fetchall()]
    assert any(donnees.visite(con, p).client_ref.startswith("411LY") for p in planif_ids)   # Lyon compris
    for planif_id in planif_ids:
        visite = donnees.visite(con, planif_id)
        client, machine = depuis_planif(index, visite)
        assert (client.ref, client.score) == (visite.client_ref, 1.0)
        assert (machine.ref, machine.score) == (visite.equipement_id, 1.0)


# --- P2 : deux clients aux noms proches → une question, jamais un choix silencieux ----------------

@pytest.mark.parametrize("mention", ["Bar de la Mairie", "Pizzeria Fratelli", "Le Comptoir", "Le Saigon Bis"])
def test_p2_noms_proches_sans_planning_donnent_une_question(base, mention):
    _, index = base
    candidats = chercher_client(index, mention, None, [], "Gennevilliers")
    assert len(candidats) == 3
    assert choisir(candidats) is None


def test_nom_inconnu_ne_choisit_rien(base):
    _, index = base
    candidats = chercher_client(index, "Zzzz Qwerty", None, [], "Gennevilliers")
    assert choisir(candidats) is None and all(c.score < 0.85 for c in candidats)


# --- Le planning du technicien lève l'ambiguïté ---------------------------------------------------

@pytest.mark.parametrize("bon", BONS, ids=[b["id"] for b in BONS])
def test_planning_d_abord_avec_la_mention_du_modele(base, bon):
    con, index = base
    visite = visite_du_bon(con, bon)
    visites = donnees.visites(con, bon["technicien"], JOUR)
    client = choisir(chercher_client(index, bon["attendu"]["client_mention"], None, visites, visite_agence(index, visite)))
    assert client is not None and client.ref == visite.client_ref
    machine = choisir(chercher_machine(index, client.ref, bon["attendu"]["machine_mention"], visites))
    assert machine is not None and machine.ref == visite.equipement_id


@pytest.mark.parametrize("bon", BONS, ids=[b["id"] for b in BONS])
def test_planning_d_abord_en_mode_regles(base, bon):
    # Sans modèle : pas de nom de client extrait, on cherche les clients du jour dans tout le texte.
    con, index = base
    visite = visite_du_bon(con, bon)
    visites = donnees.visites(con, bon["technicien"], JOUR)
    lecture = lire_par_regles(bon["texte"])
    client = choisir(chercher_client(index, None, bon["texte"], visites, visite_agence(index, visite)))
    assert client is not None and client.ref == visite.client_ref
    machine = choisir(chercher_machine(index, client.ref, lecture.machine_mention, visites))
    assert machine is not None and machine.ref == visite.equipement_id


def visite_agence(index, visite):
    return index.clients[visite.client_ref].agence


def test_faute_de_frappe_avec_planning(base):
    con, index = base
    visites = donnees.visites(con, "E059", JOUR)
    assert choisir(chercher_client(index, "Pizeria Fratteli", None, visites, "Gennevilliers")).ref == "CLI-10644"


def test_l_agence_avant_tous_les_clients(base):
    # « Pâtisserie du Quartier II 20 » existe à Lyon (411LY2306) et à Paris (CLI-30066) : l'agence du technicien tranche.
    _, index = base
    assert choisir(chercher_client(index, "Pâtisserie du Quartier II 20", None, [], "Vénissieux")).ref == "411LY2306"
    assert choisir(chercher_client(index, "Pâtisserie du Quartier II 20", None, [], "Gennevilliers")).ref == "CLI-30066"


def test_noms_presque_identiques_dans_la_meme_agence_donnent_une_question(base):
    # « Pausa Café Lyon-5e » (411LY0100) et « Pausa Café Lyon-5e 4 » (411LY0108) : on demande.
    _, index = base
    assert choisir(chercher_client(index, "Pausa Café Lyon-5e", None, [], "Vénissieux")) is None


# --- Machines ---------------------------------------------------------------------------------------

def test_deux_machines_identiques_question_sauf_planning(base):
    con, index = base
    assert choisir(chercher_machine(index, "CLI-15806", "la machine à glaçons", [])) is None
    visites = donnees.visites(con, "E085", JOUR)        # PLAN-2026-0064 → EQ-171743
    assert choisir(chercher_machine(index, "CLI-15806", "la machine à glaçons", visites)).ref == "EQ-171743"


def test_la_localisation_departage(base):
    _, index = base
    assert choisir(chercher_machine(index, "CLI-10644", "la chambre froide de la cave", [])).ref == "EQ-110282"


def test_identifiant_de_machine_dit_ou_ecrit(base):
    _, index = base
    candidats = chercher_machine(index, "411LY1066", "EQ-261308", [])
    assert [(c.ref, c.score) for c in candidats] == [("EQ-261308", 1.0)]


def test_jargon_plonge(base):
    _, index = base
    # « la plonge » = le lave-vaisselle (CLI-19515 n'en a qu'un).
    machine = choisir(chercher_machine(index, "CLI-19515", "la plonge", []))
    assert machine is not None and machine.libelle.startswith("Lave-vaisselle")


def test_forme_des_candidats(base):
    _, index = base
    candidats = chercher_client(index, "Bar de la Mairie", None, [], "Vénissieux")
    assert len(candidats) <= 3 and all(0 <= c.score <= 1 for c in candidats)
    assert [c.score for c in candidats] == sorted((c.score for c in candidats), reverse=True)
    assert "BAR DE LA MAIRIE" in candidats[0].libelle


# --- Lecture de la machine par les règles (spec 02, au service de la recherche) ---------------------

@pytest.mark.parametrize("bon", BONS, ids=[b["id"] for b in BONS])
def test_les_regles_lisent_la_machine_dite(bon):
    assert lire_par_regles(bon["texte"]).machine_mention == bon["attendu"]["machine_mention"]


# --- Un nom contenu dans un autre, tous deux en entier dans le texte : le plus long l'emporte -------

@pytest.mark.parametrize("texte, attendu", [
    # Bons lyonnais réels (exemples de démo, spec 11) : « Maison Partage » et « gare » sont aussi des clients.
    ("Maison Partage II 67. EQ-276791. glaçons creux / petits sur la machine à glaçons.", "411LY1954"),
    ("L'Atelier Pierrot Gare 10. EQ-253159. Contrôle d'étanchéité : micro-fuite, resserré.", "411LY0640"),
])
def test_le_nom_le_plus_precis_l_emporte(base, texte, attendu):
    _, index = base
    candidats = chercher_client(index, None, texte, [], "Vénissieux")
    choix = choisir(candidats)
    assert choix is not None and choix.ref == attendu, candidats


def test_le_comptoir_seul_reste_une_question(base):
    # « Le Comptoir » dit seul : « Le Comptoir de Jeanne » n'est pas dans le texte, rien n'est écarté.
    _, index = base
    assert choisir(chercher_client(index, None, "Le Comptoir, la plonge fuit, 1 h.", [], "Vénissieux")) is None


def test_nom_seulement_approchant_plafonne(base):
    # « Pierrot Gare 4 » ressemble à « Pierrot Gare 10 » (0,93 en similarité partielle) mais n'est pas écrit
    # dans le texte : plafonné à 0,84, sous le seuil de 0,85 ; il ne peut jamais être choisi seul.
    _, index = base
    candidats = chercher_client(index, None, "L'Atelier Pierrot Gare 10. Contrôle d'étanchéité.", [], "Vénissieux")
    approchants = [c for c in candidats if c.ref != "411LY0640"]
    assert approchants and all(c.score <= 0.84 for c in approchants)


def test_identifiant_machine_dans_le_texte(base):
    # Bons lyonnais : « Matériel » donne souvent l'identifiant du parc ; la mention lue est « la machine a glaçons ».
    _, index = base
    texte = "Maison Partage II 67. EQ-276791. glaçons creux / petits sur la machine a glaçons."
    candidats = chercher_machine(index, "411LY1954", "la machine a glaçons", [], texte)
    assert [(c.ref, c.score) for c in candidats] == [("EQ-276791", 1.0)]
    # Un identifiant qui n'est pas dans le parc de ce client ne compte pas.
    autre = chercher_machine(index, "411LY1954", "la machine a glaçons", [], "EQ-110282 chez un autre client")
    assert all(c.ref != "EQ-110282" for c in autre)
